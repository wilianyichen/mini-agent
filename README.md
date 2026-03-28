# Mini Agent 🤖

一个极简的通用Agent框架，基于OpenClaw架构的精简版。

## ✨ 特性

- 🎨 **图形界面**: 现代化GUI，支持图片上传和分析
- 🖼️ **多模态支持**: 文本+图片输入，支持GPT-4V/Claude 3/Qwen-VL
- 🧠 **三层记忆系统**: 对话级 / 会话级 / 长期级
- 🔧 **内置工具集**: 文件操作、Shell执行、搜索等
- 📦 **技能系统**: 可执行技能（Python代码），不只是描述
- 🤖 **多Provider支持**: OpenAI、Anthropic、DeepSeek、Qwen等
- ⚡ **极简设计**: 核心代码清晰，易于理解和扩展
- 📦 **即开即用**: 支持打包为exe安装程序

## 📁 项目结构

```
mini-agent/
├── agent.json              # 主配置文件
├── main.py                 # 命令行入口
├── gui_main.py            # 🎨 图形界面入口
├── launch_gui.bat         # GUI启动脚本
├── setup.py               # 打包脚本
├── README.md              # 本文件
├── core/                  # 核心模块
│   ├── __init__.py
│   ├── agent.py           # Agent主类
│   ├── skill_system.py    # 技能管理系统
│   ├── multimodal_agent.py   # 🖼️ 多模态Agent
│   ├── multimodal_client.py  # 多模态LLM客户端
│   └── llm_client.py      # LLM客户端
├── skills/                # 可执行技能目录
│   ├── calculator/        # 计算器技能
│   │   ├── skill.json
│   │   └── skill.py       # 可执行Python代码
│   ├── weather/           # 天气查询技能
│   │   ├── skill.json
│   │   └── skill.py
│   └── example_skill/     # 技能开发示例
├── memory/                # 记忆存储
│   ├── session.md         # 会话级记忆
│   └── long_term/         # 长期记忆存储
├── workspace/             # 工作区文件
└── MiniAgent_Installer/   # 安装包
    ├── MiniAgent.exe      # 主程序
    ├── setup_config.exe   # 配置向导
    └── install.bat        # 安装脚本
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install aiohttp
```

### 2. 配置Agent

编辑 `agent.json`:

```json
{
  "llm": {
    "provider": "openai",
    "base_url": "https://api.openai.com/v1",
    "api_key": "your-api-key",
    "model": "gpt-4o-mini",
    "alias": "default"
  }
}
```

支持多种Provider:
- **OpenAI**: `provider: "openai"`
- **Anthropic**: `provider: "anthropic"`
- **自定义**: 任何兼容OpenAI格式的API

### 3. 运行

**命令行版本:**
```bash
python main.py
```

**图形界面版本（推荐）:**
```bash
# 方式1: 直接运行
python gui_main.py

# 方式2: 使用启动器
launch_gui.bat
```

**功能特点:**
- 🖱️ 拖拽图片到窗口上传
- 📋 支持Ctrl+V粘贴图片
- 💬 流式输出显示
- 🎯 技能可视化执行

## 📝 使用示例

### 命令行交互

```
==================================================
🤖 Mini Agent 已启动
   Model: gpt-4o-mini
   Provider: openai
   Skills: example-skill
==================================================

输入 'help' 查看命令，'quit' 退出

👤 You: 你好

🤖 Agent: 你好！我是Mini Agent，有什么可以帮你的吗？

👤 You: skills

🔧 已加载技能:
  • example-skill: 示例技能，展示如何编写Agent技能
```

### 工具使用

Agent会自动识别需要使用工具的场景:

```
👤 You: 读取文件 test.txt

🤖 Agent: 我来帮你读取这个文件。
<tool>read_file</tool>
<params>{"file_path": "test.txt"}</params>

🔧 执行工具: read_file
📤 结果: 文件内容...
```

## 🧩 技能系统

### 创建新技能

1. 创建技能目录:
```bash
mkdir skills/my_skill
```

2. 创建 `SKILL.md`:

```markdown
---
name: my-skill
description: 我的技能描述
version: 1.0.0
author: your-name
---

# My Skill

## 用途

描述技能的作用...

## 使用方法

1. 步骤一
2. 步骤二

## 示例

```python
def example():
    pass
```
```

3. 重启Agent，技能会自动加载

### 技能加载机制

- Agent启动时自动扫描 `skills/` 目录
- 读取每个子目录中的 `SKILL.md`
- 解析Frontmatter获取metadata
- 将技能信息注入系统提示

## 🧠 记忆系统

### 三层架构

1. **对话级记忆**
   - 存储当前session的最近N条对话
   - 用于保持上下文连贯性
   - 重启后清空

2. **会话级记忆**
   - 存储在 `memory/session_buffer.md`
   - 跨session持久化
   - 记录重要事件和决策

3. **长期记忆**
   - 存储在 `memory/long_term/` 目录
   - 按主题组织文件
   - 支持语义检索

### 使用记忆

```python
# 保存到会话记忆
agent.save_session("用户学习了Python基础")

# 保存到长期记忆
agent.save_long_term("python_learning.md", "# Python学习笔记\n...")

# 检索记忆
context = agent.memory.get_context("Python")
```

## 🔧 内置工具

| 工具名 | 描述 | 参数 |
|--------|------|------|
| `read_file` | 读取文件 | `file_path`, `start_line`, `end_line` |
| `write_file` | 写入文件 | `file_path`, `content` |
| `edit_file` | 编辑文件 | `file_path`, `old_text`, `new_text` |
| `glob_search` | Glob搜索 | `pattern`, `path` |
| `grep_search` | 内容搜索 | `pattern`, `path`, `is_regex` |
| `execute_shell` | 执行命令 | `command`, `timeout` |
| `get_current_time` | 获取时间 | 无 |

## ⚙️ 配置详解

### agent.json

```json
{
  "id": "mini-agent",
  "name": "Mini Agent",
  "description": "我的Agent",
  "workspace_dir": "./workspace",
  
  "llm": {
    "provider": "openai",
    "base_url": "https://api.openai.com/v1",
    "api_key": "sk-xxx",
    "model": "gpt-4o-mini",
    "alias": "default"
  },
  
  "memory": {
    "dialog_level": {
      "enabled": true,
      "max_messages": 20
    },
    "session_level": {
      "enabled": true,
      "file": "memory/session_buffer.md"
    },
    "long_term": {
      "enabled": true,
      "storage": "memory/long_term/"
    }
  },
  
  "skills": {
    "auto_load": true,
    "skills_dir": "./skills",
    "enabled_skills": ["*"]
  },
  
  "system_prompt": "自定义系统提示..."
}
```

## 🔌 扩展开发

### 添加自定义工具

```python
# core/agent.py

class ToolExecutor:
    def __init__(self, workspace_dir: str):
        # ... 现有工具
        self.tools["my_tool"] = self.my_tool
    
    def my_tool(self, param1: str, param2: int) -> str:
        """自定义工具"""
        return f"结果: {param1}, {param2}"
```

### 添加新Provider

```python
# core/llm_client.py

class NewProviderClient:
    def __init__(self, api_key: str, model: str):
        # 初始化
        pass
    
    async def chat(self, messages, **kwargs):
        # 实现API调用
        pass
```

## 📄 与OpenClaw的关系

本框架是对OpenClaw架构的**极简实现**：

| 特性 | OpenClaw | Mini Agent |
|------|----------|------------|
| 代码量 | ~43MB | ~10KB |
| 依赖 | 大量 | 仅aiohttp |
| 平台 | 多平台原生 | Python跨平台 |
| 扩展 | Plugin SDK | 简单SKILL.md |
| 复杂度 | 高 | 极低 |

适合场景:
- 学习Agent架构
- 快速原型开发
- 定制化需求
- 嵌入其他项目

## 📜 License

MIT License

---

🦞 基于 OpenClaw 架构简化而来
