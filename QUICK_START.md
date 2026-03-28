# 🚀 快速开始指南

5分钟上手 Mini Agent

## 1. 环境准备

```bash
# 进入项目目录
cd mini_agent_template

# 安装依赖（只需要aiohttp）
pip install -r requirements.txt

# 或者
pip install aiohttp
```

## 2. 配置API密钥

```bash
# 复制示例配置文件
cp agent.json.example agent.json

# 编辑配置
# Windows: notepad agent.json
# Mac/Linux: nano agent.json 或 vim agent.json
```

修改以下字段：

```json
{
  "llm": {
    "provider": "openai",
    "base_url": "https://api.openai.com/v1",
    "api_key": "sk-你的真实API密钥",
    "model": "gpt-4o-mini",
    "alias": "default"
  }
}
```

### 💡 使用其他API

**DeepSeek:**
```json
{
  "llm": {
    "provider": "openai",
    "base_url": "https://api.deepseek.com/v1",
    "api_key": "sk-xxx",
    "model": "deepseek-chat",
    "alias": "deepseek"
  }
}
```

**Claude:**
```json
{
  "llm": {
    "provider": "anthropic",
    "base_url": "https://api.anthropic.com",
    "api_key": "sk-ant-xxx",
    "model": "claude-3-sonnet-20240229",
    "alias": "claude"
  }
}
```

**本地模型 (Ollama):**
```json
{
  "llm": {
    "provider": "openai",
    "base_url": "http://localhost:11434/v1",
    "api_key": "ollama",
    "model": "llama2",
    "alias": "local"
  }
}
```

## 3. 运行Agent

```bash
python main.py
```

你会看到：

```
==================================================
🤖 Mini Agent 已启动
   Model: gpt-4o-mini
   Provider: openai
   Skills: example-skill
==================================================

输入 'help' 查看命令，'quit' 退出

👤 You: 
```

## 4. 基本交互

```
👤 You: 你好

🤖 Agent: 你好！有什么可以帮助你的？

👤 You: help

📖 可用命令:
  help      - 显示帮助
  skills    - 列出所有技能
  memory    - 查看当前记忆状态
  quit      - 退出程序

👤 You: skills

🔧 已加载技能:
  • example-skill: 示例技能，展示如何编写Agent技能
```

## 5. 创建你的第一个技能

```bash
# 创建技能目录
mkdir skills/weather

# 创建SKILL.md
cat > skills/weather/SKILL.md << 'EOF'
---
name: weather
description: 获取天气信息
---

# Weather Skill

## 用途

获取指定城市的天气信息。

## 使用方法

使用 curl 调用 wttr.in API:

```bash
curl -s "wttr.in/城市名?format=3"
```

## 示例

获取北京天气:
```bash
curl -s "wttr.in/Beijing?format=3"
```
EOF
```

重启Agent，输入 `skills` 查看新技能。

## 6. 测试文件操作

```
👤 You: 创建一个文件 test.txt，内容是"Hello Mini Agent"

🤖 Agent: 我来帮你创建文件。
<tool>write_file</tool>
<params>{"file_path": "test.txt", "content": "Hello Mini Agent"}</params>

🔧 执行工具: write_file
📤 结果: 文件已写入: test.txt

👤 You: 读取这个文件

🤖 Agent: <tool>read_file</tool>
<params>{"file_path": "test.txt"}</params>

🔧 执行工具: read_file
📤 结果: Hello Mini Agent
```

## 7. 进阶：添加自定义工具

编辑 `core/agent.py`，在 `ToolExecutor` 类中添加：

```python
def my_calculator(self, expression: str) -> str:
    """计算器工具"""
    try:
        result = eval(expression)  # 注意：生产环境要安全处理
        return f"结果: {result}"
    except Exception as e:
        return f"错误: {e}"
```

在 `__init__` 中注册：
```python
self.tools["my_calculator"] = self.my_calculator
```

现在可以在对话中使用：
```
👤 You: 计算 2 + 2

🤖 Agent: <tool>my_calculator</tool>
<params>{"expression": "2 + 2"}</params>
```

## 🎯 下一步

- 阅读完整 [README.md](README.md)
- 探索 [core/agent.py](core/agent.py) 了解核心实现
- 查看技能系统的详细说明
- 根据需求定制你的Agent

## ❓ 常见问题

**Q: 支持哪些模型？**  
A: 任何兼容OpenAI API格式的模型都支持。

**Q: 如何添加更多工具？**  
A: 在 `ToolExecutor` 类中添加方法即可。

**Q: 记忆系统是如何工作的？**  
A: 三层架构：当前对话 / session文件 / 长期存储。详见代码注释。

**Q: 可以部署到服务器吗？**  
A: 可以！核心代码纯Python，依赖只有aiohttp。

---

🎉 恭喜！你已经成功运行了Mini Agent！
