# Mini Agent 架构详解

## 🏗️ 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                     用户交互层                           │
│                   (main.py - CLI)                       │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│                      Agent核心                           │
│                  (core/agent.py)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │   LLM    │  │  Memory  │  │  Skills  │  │  Tools  │ │
│  │  Client  │  │  System  │  │  Manager │  │ Executor│ │
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘ │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│                      存储层                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │  Config  │  │  Session │  │  Long    │              │
│  │ (JSON)   │  │  Buffer  │  │  Term    │              │
│  │          │  │  (MD)    │  │  (Files) │              │
│  └──────────┘  └──────────┘  └──────────┘              │
└─────────────────────────────────────────────────────────┘
```

## 📦 模块详解

### 1. LLM Client (core/llm_client.py)

**职责**: 统一封装多Provider的API调用

**设计**:
```python
# 基类接口
class BaseLLMClient:
    async def chat(messages, **kwargs) -> LLMResponse
    async def chat_stream(messages, **kwargs) -> AsyncGenerator[str]

# 具体实现
class OpenAIClient(BaseLLMClient): ...
class AnthropicClient(BaseLLMClient): ...

# 工厂函数
def create_client_from_config(config) -> LLMClient
```

**扩展方式**:
- 继承BaseLLMClient
- 实现chat和chat_stream方法
- 在create_client_from_config中添加分支

### 2. Memory System (core/agent.py - MemorySystem)

**职责**: 管理三层记忆

**三层架构**:

```
┌──────────────────────────────────────┐
│           对话级记忆                  │
│  ┌─────┐┌─────┐┌─────┐┌─────┐       │
│  │Msg 1││Msg 2││Msg 3││ ... │       │
│  └─────┘└─────┘└─────┘└─────┘       │
│        内存中，重启清空               │
└────────────────┬─────────────────────┘
                 │
                 ▼ 重要信息
┌──────────────────────────────────────┐
│           会话级记忆                  │
│   memory/session_buffer.md            │
│   [时间戳]                           │
│   内容...                            │
│   [时间戳]                           │
│   内容...                            │
│        持久化，跨session保留          │
└────────────────┬─────────────────────┘
                 │
                 ▼ 归档
┌──────────────────────────────────────┐
│           长期记忆                    │
│   memory/long_term/                  │
│   ├── python_notes.md                │
│   ├── project_ideas.md               │
│   └── ...                            │
│        结构化存储，支持搜索           │
└──────────────────────────────────────┘
```

**关键方法**:
- `add_dialog(role, content)`: 添加对话
- `add_session(content)`: 添加会话记忆
- `save_long_term(filename, content)`: 保存长期记忆
- `search_long_term(query)`: 搜索长期记忆
- `get_context(query)`: 获取完整上下文

### 3. Skill Manager (core/agent.py - SkillManager)

**职责**: 加载和管理技能

**技能结构**:
```
skills/
└── skill_name/
    └── SKILL.md          # 技能定义文件
```

**SKILL.md格式**:
```markdown
---
name: skill-name
description: 技能描述
version: 1.0.0
author: author-name
---

# 技能标题

## 用途

说明技能的作用

## 使用方法

1. 步骤一
2. 步骤二

## 示例代码

```python
def example():
    pass
```
```

**工作原理**:
1. 扫描 `skills/` 目录
2. 解析每个 `SKILL.md` 的Frontmatter
3. 提取metadata和文档内容
4. 生成系统提示注入

**与CoPaw的对比**:

| 特性 | CoPaw | Mini Agent |
|------|-------|-----------|
| 技能定义 | SKILL.md | SKILL.md |
| 技能加载 | 运行时动态加载 | 启动时扫描加载 |
| 技能执行 | 通过工具调用 | LLM自主决策 |
| 复杂度 | 高（有SDK） | 极低（纯文本） |

### 4. Tool Executor (core/agent.py - ToolExecutor)

**职责**: 执行内置工具

**工具注册**:
```python
self.tools = {
    "read_file": self.read_file,
    "write_file": self.write_file,
    "edit_file": self.edit_file,
    "glob_search": self.glob_search,
    "grep_search": self.grep_search,
    "execute_shell": self.execute_shell,
    "get_current_time": self.get_current_time,
}
```

**工具调用协议**:

Agent输出:
```xml
<tool>tool_name</tool>
<params>{"param1": "value1", "param2": "value2"}</params>
```

系统解析 → 执行 → 返回结果

### 5. Agent主类 (core/agent.py - MiniAgent)

**职责**: 整合所有组件，提供统一接口

**核心方法**:
- `chat(user_input)`: 主对话接口
- `_build_prompt(user_input)`: 构建完整提示
- `_call_llm(prompt)`: 调用LLM
- `execute_tool(name, params)`: 执行工具

**对话流程**:

```
用户输入
    │
    ▼
记录到对话记忆 ◄─────────────────────────┐
    │                                    │
    ▼                                    │
构建Prompt                             │
├─ 系统提示                            │
├─ 技能说明                            │
├─ 工具说明                            │
├─ 记忆上下文                          │
└─ 用户输入                            │
    │                                    │
    ▼                                    │
调用LLM                                │
    │                                    │
    ▼                                    │
记录响应到对话记忆 ──────────────────────┘
    │
    ▼
检查工具调用 ──► 执行工具 ──► 返回结果
    │
    ▼
输出给用户
```

## 🔌 扩展点

### 1. 添加新Provider

```python
# core/llm_client.py

class MyProviderClient:
    async def chat(self, messages, **kwargs):
        # 实现API调用
        pass

# 在 LLMClient.__init__ 中添加:
if provider == "my_provider":
    self.client = MyProviderClient(...)
```

### 2. 添加新工具

```python
# core/agent.py - ToolExecutor

def my_tool(self, param: str) -> str:
    """工具描述"""
    # 实现逻辑
    return result

# 在 __init__ 中注册:
self.tools["my_tool"] = self.my_tool
```

### 3. 自定义记忆存储

```python
# 替换 MemorySystem 的实现

class VectorMemorySystem:
    """基于向量数据库的记忆系统"""
    
    def search_long_term(self, query: str) -> List[str]:
        # 使用向量搜索
        pass
```

### 4. 添加新Channel

```python
# 创建新的交互界面

class WebInterface:
    """Web界面"""
    
    async def handle_request(self, request):
        agent = MiniAgent()
        response = await agent.chat(request.message)
        return response
```

## 🎯 设计原则

1. **极简**: 核心代码<1000行，易于理解
2. **可扩展**: 清晰的接口，方便添加功能
3. **无依赖**: 仅需aiohttp
4. **声明式**: SKILL.md描述能力，无需代码
5. **分层**: 记忆、技能、工具各自独立

## 📊 与完整OpenClaw对比

| 方面 | OpenClaw | Mini Agent |
|------|----------|-----------|
| 代码量 | ~43MB | ~15KB |
| 依赖数 | 50+ | 1 |
| 启动时间 | 数秒 | 毫秒 |
| 学习曲线 | 陡峭 | 平缓 |
| 适用场景 | 生产部署 | 学习/原型 |
| 扩展方式 | Plugin SDK | 编辑代码 |

## 🚀 性能考虑

**优化点**:
1. 对话记忆限制数量，避免上下文过长
2. 长期记忆使用简单搜索，可替换为向量检索
3. 技能在启动时加载，避免运行时IO
4. 流式输出，提升用户体验

**可优化方向**:
1. 添加异步技能执行
2. 实现真正的语义搜索
3. 添加工具调用缓存
4. 支持并行工具执行
