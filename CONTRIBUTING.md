# 贡献指南

感谢您对 Mini Agent 项目的关注！我们欢迎各种形式的贡献。

## 如何贡献

### 报告 Bug

如果您发现了 bug，请通过 [GitHub Issues](https://github.com/yourusername/mini-agent/issues) 报告，并包含以下信息：

- 问题的清晰描述
- 复现步骤
- 期望行为与实际行为
- 系统环境信息
- 相关错误日志或截图

### 提交功能请求

如果您有新功能的想法，请：

1. 先检查是否已有类似的 issue
2. 创建新 issue，描述您的想法和使用场景
3. 等待维护者反馈

### 提交代码

1. Fork 本仓库
2. 创建您的功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交您的更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开一个 Pull Request

### 代码规范

- 遵循 PEP 8 风格指南
- 添加适当的注释和文档字符串
- 为新功能编写测试
- 确保所有测试通过

### 技能贡献

如果您开发了新的技能，欢迎提交！技能应包含：

- `skill.json` - 技能元数据
- `skill.py` - 技能实现
- `README.md` - 使用说明（可选）

## 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/yourusername/mini-agent.git
cd mini-agent

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 运行测试
pytest tests/
```

## 社区

- [GitHub Discussions](https://github.com/yourusername/mini-agent/discussions) - 讨论和交流
- [Discord](https://discord.gg/xxxxxx) - 实时聊天

## 许可证

通过贡献代码，您同意您的贡献将在 MIT 许可证下发布。
