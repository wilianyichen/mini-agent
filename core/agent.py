"""
极简Agent核心实现
基于OpenClaw架构的精简版
"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
import asyncio

# 导入技能系统
from .skill_system import SkillManager, Skill
from .llm_client import LLMClient, Message, create_client_from_config


@dataclass
class LLMConfig:
    """LLM配置"""
    provider: str = "openai"
    base_url: str = "https://api.openai.com/v1"
    api_key: str = ""
    model: str = "gpt-4o-mini"
    alias: str = "default"


@dataclass
class MemoryConfig:
    """记忆系统配置"""
    dialog_enabled: bool = True
    dialog_max_messages: int = 20
    session_enabled: bool = True
    session_file: str = "memory/session_buffer.md"
    long_term_enabled: bool = True
    long_term_storage: str = "memory/long_term/"


class MemorySystem:
    """
    三层记忆系统
    1. 对话级：当前session的短期记忆
    2. 会话级：跨session的中期记忆
    3. 长期级：持久化的长期记忆
    """
    
    def __init__(self, config: MemoryConfig):
        self.config = config
        # 对话级记忆（当前session）
        self.dialog_buffer: List[Dict[str, Any]] = []
        # 会话级记忆（跨session）
        self.session_buffer: List[str] = []
        self._load_session_buffer()
    
    def _load_session_buffer(self):
        """加载会话级记忆"""
        if self.config.session_enabled and os.path.exists(self.config.session_file):
            try:
                with open(self.config.session_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # 解析会话记忆
                    self.session_buffer = self._parse_session_content(content)
            except Exception as e:
                print(f"加载会话记忆失败: {e}")
    
    def _parse_session_content(self, content: str) -> List[str]:
        """解析会话内容"""
        # 简单实现：按时间戳分割
        entries = re.split(r'\n\[\d{4}-\d{2}-\d{2}', content)
        return [e.strip() for e in entries if e.strip()]
    
    def add_dialog(self, role: str, content: str):
        """添加对话记忆"""
        self.dialog_buffer.append({
            "role": role,
            "content": content,
            "timestamp": self._get_timestamp()
        })
        # 保持最大数量
        if len(self.dialog_buffer) > self.config.dialog_max_messages:
            self.dialog_buffer = self.dialog_buffer[-self.config.dialog_max_messages:]
    
    def add_session(self, content: str):
        """添加会话记忆"""
        if not self.config.session_enabled:
            return
        
        timestamp = self._get_timestamp()
        entry = f"[{timestamp}]\n{content}\n\n"
        self.session_buffer.append(entry)
        
        # 持久化
        self._save_session_buffer()
    
    def _save_session_buffer(self):
        """保存会话记忆"""
        os.makedirs(os.path.dirname(self.config.session_file), exist_ok=True)
        with open(self.config.session_file, 'a', encoding='utf-8') as f:
            f.write(self.session_buffer[-1])  # 只追加最新的一条
    
    def search_long_term(self, query: str, top_k: int = 5) -> List[str]:
        """搜索长期记忆（简化版：关键词匹配）"""
        if not self.config.long_term_enabled:
            return []
        
        results = []
        storage_path = Path(self.config.long_term_storage)
        
        if not storage_path.exists():
            return results
        
        # 遍历所有记忆文件
        for file_path in storage_path.rglob("*.md"):
            try:
                content = file_path.read_text(encoding='utf-8')
                # 简单关键词匹配
                if any(keyword in content.lower() for keyword in query.lower().split()):
                    results.append(content)
            except Exception:
                continue
        
        return results[:top_k]
    
    def save_long_term(self, file_name: str, content: str):
        """保存长期记忆"""
        if not self.config.long_term_enabled:
            return
        
        file_path = Path(self.config.long_term_storage) / file_name
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def get_context(self, query: str = "") -> str:
        """获取记忆上下文"""
        context_parts = []
        
        # 长期记忆
        if query:
            long_term = self.search_long_term(query)
            if long_term:
                context_parts.append("## 长期记忆\n" + "\n".join(long_term[:2]))
        
        # 会话记忆
        if self.session_buffer:
            recent_sessions = self.session_buffer[-3:]  # 最近3条
            context_parts.append("## 近期会话\n" + "\n".join(recent_sessions))
        
        # 对话记忆
        if self.dialog_buffer:
            dialog_context = "\n".join([
                f"{msg['role']}: {msg['content'][:100]}..."
                for msg in self.dialog_buffer[-5:]
            ])
            context_parts.append("## 当前对话\n" + dialog_context)
        
        return "\n\n".join(context_parts)
    
    def _get_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class ToolExecutor:
    """
    工具执行器
    内置常用工具的实现
    """
    
    def __init__(self, workspace_dir: str):
        self.workspace_dir = Path(workspace_dir)
        self.tools: Dict[str, Callable] = {
            "read_file": self.read_file,
            "write_file": self.write_file,
            "edit_file": self.edit_file,
            "glob_search": self.glob_search,
            "grep_search": self.grep_search,
            "execute_shell": self.execute_shell,
            "get_current_time": self.get_current_time,
        }
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """列出所有可用工具"""
        tool_schemas = [
            {
                "name": "read_file",
                "description": "读取文件内容",
                "parameters": {
                    "file_path": "string - 文件路径",
                    "start_line": "int - 开始行号(可选)",
                    "end_line": "int - 结束行号(可选)"
                }
            },
            {
                "name": "write_file",
                "description": "写入文件",
                "parameters": {
                    "file_path": "string - 文件路径",
                    "content": "string - 内容"
                }
            },
            {
                "name": "edit_file",
                "description": "编辑文件（查找替换）",
                "parameters": {
                    "file_path": "string - 文件路径",
                    "old_text": "string - 原文本",
                    "new_text": "string - 新文本"
                }
            },
            {
                "name": "glob_search",
                "description": "Glob模式搜索文件",
                "parameters": {
                    "pattern": "string - 匹配模式",
                    "path": "string - 搜索路径(可选)"
                }
            },
            {
                "name": "grep_search",
                "description": "内容搜索",
                "parameters": {
                    "pattern": "string - 搜索模式",
                    "path": "string - 搜索路径(可选)",
                    "is_regex": "bool - 是否正则(可选)"
                }
            },
            {
                "name": "execute_shell",
                "description": "执行shell命令",
                "parameters": {
                    "command": "string - 命令",
                    "timeout": "int - 超时时间(秒)(可选)"
                }
            },
            {
                "name": "get_current_time",
                "description": "获取当前时间",
                "parameters": {}
            }
        ]
        
        return tool_schemas
    
    def execute(self, tool_name: str, params: Dict[str, Any]) -> Any:
        """执行工具"""
        if tool_name not in self.tools:
            return {"error": f"未知工具: {tool_name}"}
        
        try:
            return self.tools[tool_name](**params)
        except Exception as e:
            return {"error": str(e)}
    
    def read_file(self, file_path: str, start_line: int = None, end_line: int = None) -> str:
        """读取文件"""
        full_path = self.workspace_dir / file_path
        
        with open(full_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        if start_line and end_line:
            lines = lines[start_line-1:end_line]
        elif start_line:
            lines = lines[start_line-1:]
        elif end_line:
            lines = lines[:end_line]
        
        return ''.join(lines)
    
    def write_file(self, file_path: str, content: str) -> str:
        """写入文件"""
        full_path = self.workspace_dir / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return f"文件已写入: {file_path}"
    
    def edit_file(self, file_path: str, old_text: str, new_text: str) -> str:
        """编辑文件"""
        full_path = self.workspace_dir / file_path
        
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if old_text not in content:
            return {"error": "未找到原文本"}
        
        content = content.replace(old_text, new_text)
        
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return f"文件已编辑: {file_path}"
    
    def glob_search(self, pattern: str, path: str = None) -> List[str]:
        """Glob搜索"""
        search_path = self.workspace_dir
        if path:
            search_path = search_path / path
        
        matches = list(search_path.rglob(pattern))
        return [str(m.relative_to(self.workspace_dir)) for m in matches]
    
    def grep_search(self, pattern: str, path: str = None, is_regex: bool = False) -> List[str]:
        """内容搜索"""
        search_path = self.workspace_dir
        if path:
            search_path = search_path / path
        
        results = []
        
        for file_path in search_path.rglob("*"):
            if file_path.is_file():
                try:
                    content = file_path.read_text(encoding='utf-8', errors='ignore')
                    
                    if is_regex:
                        matches = re.findall(pattern, content)
                        if matches:
                            results.append(f"{file_path}: 找到 {len(matches)} 处匹配")
                    else:
                        if pattern in content:
                            # 找到匹配行
                            for i, line in enumerate(content.split('\n'), 1):
                                if pattern in line:
                                    results.append(f"{file_path}:{i}: {line.strip()}")
                                    break
                except Exception:
                    continue
        
        return results[:50]  # 限制结果数量
    
    def execute_shell(self, command: str, timeout: int = 60) -> Dict[str, Any]:
        """执行shell命令"""
        import subprocess
        
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=self.workspace_dir
        )
        
        return {
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
    
    def get_current_time(self) -> str:
        """获取当前时间"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class MiniAgent:
    """
    极简Agent主类
    整合LLM、记忆、技能、工具
    """
    
    def __init__(self, config_path: str = "agent.json"):
        self.config = self._load_config(config_path)
        
        # 初始化组件
        self.llm_config = LLMConfig(**self.config.get('llm', {}))
        self.memory = MemorySystem(MemoryConfig(
            dialog_enabled=self.config.get('memory', {}).get('dialog_level', {}).get('enabled', True),
            dialog_max_messages=self.config.get('memory', {}).get('dialog_level', {}).get('max_messages', 20),
            session_enabled=self.config.get('memory', {}).get('session_level', {}).get('enabled', True),
            session_file=self.config.get('memory', {}).get('session_level', {}).get('file', 'memory/session_buffer.md'),
            long_term_enabled=self.config.get('memory', {}).get('long_term', {}).get('enabled', True),
            long_term_storage=self.config.get('memory', {}).get('long_term', {}).get('storage', 'memory/long_term/')
        ))
        # 使用新的技能系统
        self.skills = SkillManager(self.config.get('skills', {}).get('skills_dir', './skills'))
        self.tools = ToolExecutor(self.config.get('workspace_dir', './workspace'))
        
        # 初始化LLM客户端
        self.llm = create_client_from_config(self.config.get('llm', {}))
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """加载配置"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    async def chat(self, user_input: str) -> str:
        """
        主对话接口
        1. 记录用户输入到对话记忆
        2. 构建完整提示（系统提示 + 记忆 + 技能 + 用户输入）
        3. 调用LLM
        4. 处理LLM响应（包括工具调用和技能调用）
        5. 返回结果
        """
        # 记录用户输入
        self.memory.add_dialog("user", user_input)
        
        # 构建提示
        messages = self._build_messages(user_input)
        
        # 调用LLM
        response = await self.llm.chat(messages)
        
        content = response.content
        
        # 处理技能调用
        skill_result = await self._process_skill_call(content)
        if skill_result:
            content = skill_result
        
        # 处理工具调用
        tool_result = await self._process_tool_call(content)
        if tool_result:
            content = tool_result
        
        # 记录助手响应
        self.memory.add_dialog("assistant", content)
        
        return content
    
    def _build_messages(self, user_input: str) -> list:
        """构建消息列表"""
        messages = []
        
        # 系统提示
        system_prompt = self.config.get('system_prompt', '')
        
        # 添加技能说明
        skills_prompt = self.skills.get_skill_prompt()
        if skills_prompt:
            system_prompt += "\n\n" + skills_prompt
        
        # 添加工具说明
        tools_desc = self._get_tools_description()
        system_prompt += "\n\n" + tools_desc
        
        messages.append(Message(role="system", content=system_prompt))
        
        # 添加上下文记忆
        context = self.memory.get_context(user_input)
        if context:
            messages.append(Message(role="system", content=f"[上下文]\n{context}"))
        
        # 添加历史对话（最近几条）
        for msg in self.memory.dialog_buffer[-5:]:
            messages.append(Message(role=msg['role'], content=msg['content']))
        
        # 添加当前输入
        messages.append(Message(role="user", content=user_input))
        
        return messages
    
    def _get_tools_description(self) -> str:
        """获取工具描述"""
        tools = self.tools.list_tools()
        lines = ["## 可用工具"]
        for tool in tools:
            params = tool.get('parameters', {})
            params_str = ', '.join([f"{k}: {v}" for k, v in params.items()]) if params else "无参数"
            lines.append(f"- {tool['name']}: {tool['description']} ({params_str})")
        return '\n'.join(lines)
    
    async def _process_skill_call(self, response: str) -> Optional[str]:
        """处理技能调用"""
        import re
        
        # 匹配 <skill>skill_name</skill> 格式
        skill_match = re.search(r'<skill>(.*?)</skill>', response, re.DOTALL)
        if not skill_match:
            return None
        
        skill_name = skill_match.group(1).strip()
        
        # 匹配参数
        params_match = re.search(r'<params>(.*?)</params>', response, re.DOTALL)
        params_str = params_match.group(1) if params_match else "{}"
        
        try:
            params = json.loads(params_str)
        except:
            params = {}
        
        print(f"\n🔧 执行技能: {skill_name}")
        
        # 执行技能
        result = self.skills.execute_skill(skill_name, **params)
        
        if "error" in result:
            return f"技能执行失败: {result['error']}"
        
        return f"{response}\n\n[技能执行结果]\n{json.dumps(result, ensure_ascii=False, indent=2)}"
    
    async def _process_tool_call(self, response: str) -> Optional[str]:
        """处理工具调用"""
        import re
        
        # 匹配 <tool>tool_name</tool> 格式
        tool_match = re.search(r'<tool>(.*?)</tool>', response, re.DOTALL)
        if not tool_match:
            return None
        
        tool_name = tool_match.group(1).strip()
        
        # 匹配参数
        params_match = re.search(r'<params>(.*?)</params>', response, re.DOTALL)
        params_str = params_match.group(1) if params_match else "{}"
        
        try:
            params = json.loads(params_str)
        except:
            params = {}
        
        print(f"\n🔧 执行工具: {tool_name}")
        
        # 执行工具
        result = self.tools.execute(tool_name, params)
        
        if isinstance(result, dict) and "error" in result:
            return f"工具执行失败: {result['error']}"
        
        return f"{response}\n\n[工具执行结果]\n{json.dumps(result, ensure_ascii=False, indent=2) if isinstance(result, (dict, list)) else result}"
    
    def execute_tool(self, tool_name: str, params: Dict[str, Any]) -> Any:
        """执行工具"""
        return self.tools.execute(tool_name, params)
    
    def execute_skill(self, skill_name: str, **kwargs) -> Any:
        """执行技能"""
        return self.skills.execute_skill(skill_name, **kwargs)
    
    def save_session(self, content: str):
        """保存重要信息到会话记忆"""
        self.memory.add_session(content)
    
    def save_long_term(self, file_name: str, content: str):
        """保存到长期记忆"""
        self.memory.save_long_term(file_name, content)
    
    def get_skills_list(self) -> List[str]:
        """获取技能列表"""
        return [s.name for s in self.skills.list_skills()]
    
    def create_skill(self, name: str, description: str = "") -> str:
        """创建新技能"""
        return self.skills.create_skill_template(name, description)
