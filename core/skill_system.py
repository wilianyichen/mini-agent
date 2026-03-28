"""
技能系统 - 支持可执行技能
每个技能是一个Python模块，包含执行逻辑和元数据
"""

import os
import sys
import json
import importlib.util
from pathlib import Path
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass


@dataclass
class Skill:
    """技能对象"""
    name: str
    description: str
    version: str
    author: str
    path: str
    execute: Optional[Callable] = None
    metadata: Dict = None
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "author": self.author,
            "path": self.path,
            "metadata": self.metadata or {}
        }


class SkillManager:
    """
    技能管理器
    每个技能是一个文件夹，包含：
    - skill.json: 元数据
    - skill.py: 执行代码（可选）
    - README.md: 文档（可选）
    """
    
    def __init__(self, skills_dir: str):
        self.skills_dir = Path(skills_dir)
        self.skills: Dict[str, Skill] = {}
        self._load_all_skills()
    
    def _load_all_skills(self):
        """加载所有技能"""
        if not self.skills_dir.exists():
            return
        
        for skill_dir in self.skills_dir.iterdir():
            if skill_dir.is_dir():
                try:
                    skill = self._load_skill(skill_dir)
                    if skill:
                        self.skills[skill.name] = skill
                        print(f"✅ 加载技能: {skill.name} v{skill.version}")
                except Exception as e:
                    print(f"❌ 加载技能失败 {skill_dir.name}: {e}")
    
    def _load_skill(self, skill_dir: Path) -> Optional[Skill]:
        """加载单个技能"""
        config_file = skill_dir / "skill.json"
        code_file = skill_dir / "skill.py"
        
        if not config_file.exists():
            return None
        
        # 读取配置
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # 加载执行代码
        execute_func = None
        if code_file.exists():
            execute_func = self._load_skill_code(skill_dir.name, code_file)
        
        return Skill(
            name=config.get("name", skill_dir.name),
            description=config.get("description", ""),
            version=config.get("version", "1.0.0"),
            author=config.get("author", "unknown"),
            path=str(skill_dir),
            execute=execute_func,
            metadata=config.get("metadata", {})
        )
    
    def _load_skill_code(self, skill_name: str, code_file: Path) -> Optional[Callable]:
        """动态加载技能代码"""
        try:
            # 创建模块规格
            spec = importlib.util.spec_from_file_location(
                f"skills.{skill_name}", 
                code_file
            )
            module = importlib.util.module_from_spec(spec)
            
            # 添加到sys.modules避免重复导入
            sys.modules[f"skills.{skill_name}"] = module
            
            # 执行模块
            spec.loader.exec_module(module)
            
            # 获取execute函数
            if hasattr(module, 'execute'):
                return module.execute
            elif hasattr(module, 'run'):
                return module.run
            else:
                print(f"⚠️ 技能 {skill_name} 没有execute或run函数")
                return None
                
        except Exception as e:
            print(f"❌ 加载技能代码失败 {skill_name}: {e}")
            return None
    
    def get_skill(self, name: str) -> Optional[Skill]:
        """获取技能"""
        return self.skills.get(name)
    
    def list_skills(self) -> List[Skill]:
        """列出所有技能"""
        return list(self.skills.values())
    
    def execute_skill(self, name: str, **kwargs) -> Any:
        """
        执行技能
        """
        skill = self.get_skill(name)
        if not skill:
            return {"error": f"技能不存在: {name}"}
        
        if not skill.execute:
            return {"error": f"技能 {name} 没有可执行代码"}
        
        try:
            result = skill.execute(**kwargs)
            return {"success": True, "result": result}
        except Exception as e:
            return {"error": f"执行失败: {str(e)}"}
    
    def get_skill_prompt(self) -> str:
        """生成技能系统提示"""
        if not self.skills:
            return ""
        
        lines = ["## 可用技能\n"]
        
        for skill in self.skills.values():
            lines.append(f"\n### {skill.name}")
            lines.append(f"描述: {skill.description}")
            lines.append(f"版本: {skill.version}")
            if skill.execute:
                lines.append("状态: ✅ 可执行")
            else:
                lines.append("状态: 📖 仅文档")
        
        lines.append("\n## 使用技能")
        lines.append("要执行技能，请输出:")
        lines.append("```")
        lines.append("<skill>技能名</skill>")
        lines.append("<params>{\"参数\": \"值\"}</params>")
        lines.append("```")
        
        return "\n".join(lines)
    
    def reload_skill(self, name: str):
        """重新加载技能"""
        skill_dir = self.skills_dir / name
        if skill_dir.exists():
            skill = self._load_skill(skill_dir)
            if skill:
                self.skills[name] = skill
                return True
        return False
    
    def create_skill_template(self, name: str, description: str = "") -> str:
        """创建技能模板"""
        skill_dir = self.skills_dir / name
        skill_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建 skill.json
        config = {
            "name": name,
            "description": description or f"{name}技能",
            "version": "1.0.0",
            "author": "user",
            "metadata": {
                "tags": [],
                "dependencies": []
            }
        }
        
        with open(skill_dir / "skill.json", 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        # 创建 skill.py
        code = '''"""
技能实现文件
定义execute函数来执行技能逻辑
"""

def execute(param1: str = "", param2: str = ""):
    """
    执行技能
    
    参数:
        param1: 参数1
        param2: 参数2
    
    返回:
        执行结果
    """
    # 在这里实现技能逻辑
    result = f"执行结果: param1={param1}, param2={param2}"
    
    return {
        "message": result,
        "status": "success"
    }
'''
        
        with open(skill_dir / "skill.py", 'w', encoding='utf-8') as f:
            f.write(code)
        
        # 创建 README.md
        readme = f"""# {name}

{description}

## 使用方法

```python
# 直接调用
result = execute(param1="值1", param2="值2")

# 或通过Agent调用
<skill>{name}</skill>
<params>{{"param1": "值1", "param2": "值2"}}</params>
```

## 参数说明

- `param1`: 参数1说明
- `param2`: 参数2说明

## 示例

```python
result = execute(param1="Hello", param2="World")
# 返回: {{"message": "执行结果: param1=Hello, param2=World", "status": "success"}}
```
"""
        
        with open(skill_dir / "README.md", 'w', encoding='utf-8') as f:
            f.write(readme)
        
        return str(skill_dir)
