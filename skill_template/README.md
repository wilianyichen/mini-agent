# 技能开发模板

欢迎使用 Mini Agent 技能开发模板！

## 快速开始

### 1. 使用技能创建向导

```bash
python create_skill.py
```

或在GUI中选择 `工具` -> `创建新技能`

### 2. 手动创建技能

#### 步骤1: 创建技能目录

```bash
mkdir skills/my_skill
cd skills/my_skill
```

#### 步骤2: 创建 skill.json

```json
{
  "name": "my_skill",
  "version": "1.0.0",
  "description": "我的技能描述",
  "author": "Your Name",
  "entry": "skill.py",
  "functions": [
    {
      "name": "execute",
      "description": "执行技能",
      "parameters": {
        "type": "object",
        "properties": {
          "input": {
            "type": "string",
            "description": "输入参数"
          }
        },
        "required": ["input"]
      }
    }
  ]
}
```

#### 步骤3: 创建 skill.py

```python
#!/usr/bin/env python3
"""My Skill"""

from typing import Dict, Any


async def execute(input: str, **kwargs) -> Dict[str, Any]:
    """执行技能"""
    try:
        # 你的逻辑
        result = f"处理了: {input}"
        
        return {
            "success": True,
            "result": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
```

#### 步骤4: 测试技能

```bash
# 在Python中测试
from core.skill_system import SkillManager

skills = SkillManager('./skills')
skills.load_skill('my_skill')
result = skills.execute('my_skill', input='测试')
print(result)
```

## 技能文件结构

```
skills/my_skill/
├── skill.json          # 技能元数据
├── skill.py            # 技能实现
├── requirements.txt    # 依赖 (可选)
├── README.md           # 说明文档 (可选)
└── utils.py            # 辅助模块 (可选)
```

## 最佳实践

1. **错误处理**: 始终使用 try-except 捕获异常
2. **类型注解**: 使用 typing 模块添加类型提示
3. **异步支持**: 使用 async/await 语法
4. **文档**: 为函数添加 docstring
5. **配置**: 将可配置项放在 skill.json 中

## 示例技能

### 简单示例

```python
async def execute(name: str, **kwargs) -> Dict[str, Any]:
    """问候技能"""
    return {
        "success": True,
        "result": f"Hello, {name}!",
        "message": "问候成功"
    }
```

### 复杂示例

```python
import aiohttp
from typing import Dict, Any

async def execute(url: str, method: str = "GET", **kwargs) -> Dict[str, Any]:
    """HTTP请求技能"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.request(method, url) as response:
                data = await response.text()
                return {
                    "success": True,
                    "status": response.status,
                    "data": data[:1000]  # 限制长度
                }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
```

## 调试技巧

1. 使用 `print()` 输出调试信息
2. 在 GUI 中查看技能执行日志
3. 使用 `python -m pytest tests/` 运行测试

## 发布技能

1. Fork 主仓库
2. 在 `skills/` 目录下添加你的技能
3. 提交 Pull Request
4. 等待审核

## 更多信息

- [完整文档](../README.md)
- [API参考](../docs/API.md)
- [社区讨论](../../discussions)
