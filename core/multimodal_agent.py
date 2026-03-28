"""
多模态Agent - 支持文本+图片
"""

import json
import base64
from pathlib import Path
from typing import List, Dict, Any, Optional, AsyncGenerator
from dataclasses import dataclass, field

try:
    from .skill_system import SkillManager
    from .multimodal_client import MultimodalLLMClient, Message
    from .agent import MemorySystem, MemoryConfig, ToolExecutor
except ImportError:
    # 直接运行时的导入
    from skill_system import SkillManager
    from multimodal_client import MultimodalLLMClient, Message
    from agent import MemorySystem, MemoryConfig, ToolExecutor


@dataclass
class MultimodalMessage:
    """多模态消息"""
    role: str
    text: str = ""
    images: List[Dict[str, str]] = field(default_factory=list)


class MultimodalAgent:
    """支持图片的多模态Agent"""
    
    def __init__(self, config_path: str = "agent.json"):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        # 工作目录
        self.workspace = self.config.get('workspace', '.')
        Path(self.workspace).mkdir(parents=True, exist_ok=True)
        
        # 初始化组件
        self.llm = self._init_llm()
        self.skills = SkillManager(self.config.get('skills_dir', './skills'))
        self.tools = ToolExecutor(self.workspace)
        self.memory = self._init_memory()
        
        # 系统提示词（增强多模态能力）
        self.system_prompt = """你是一个支持多模态的智能助手，可以处理文本和图片输入。

能力:
1. 分析图片内容，回答关于图片的问题
2. 结合文本和图片进行推理
3. 使用技能工具完成任务
4. 支持文件操作和代码执行

当用户发送图片时:
- 仔细观察图片内容
- 描述你看到的细节
- 回答用户关于图片的具体问题
- 如果需要，可以结合图片进行计算或分析

使用技能时，直接调用，不需要询问用户确认。
"""
    
    def _init_llm(self):
        """初始化LLM客户端"""
        llm_config = self.config.get('llm', {})
        return MultimodalLLMClient(
            provider=llm_config.get('provider', 'openai'),
            base_url=llm_config.get('base_url', 'https://api.openai.com/v1'),
            api_key=llm_config.get('api_key', ''),
            model=llm_config.get('model', 'gpt-4-vision-preview')
        )
    
    def _init_memory(self) -> MemorySystem:
        """初始化记忆系统"""
        memory_config = MemoryConfig(
            dialog_enabled=True,
            dialog_max_messages=self.config.get('memory', {}).get('dialog_max_messages', 10),
            session_enabled=True,
            session_file=self.config.get('memory', {}).get('session_file', './memory/session.md'),
            long_term_enabled=self.config.get('memory', {}).get('long_term_enabled', True),
            long_term_storage=self.config.get('memory', {}).get('long_term_storage', './memory/long_term/')
        )
        return MemorySystem(memory_config)
    
    def encode_image(self, image_path: str) -> Dict[str, str]:
        """编码图片为base64"""
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        ext = Path(image_path).suffix.lower()
        mime_type = {
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.gif': 'image/gif',
            '.webp': 'image/webp',
            '.bmp': 'image/bmp'
        }.get(ext, 'image/jpeg')
        
        return {
            'data': image_data,
            'mime_type': mime_type,
            'filename': Path(image_path).name
        }
    
    def build_messages(self, text: str = "", images: List[str] = None) -> List[Message]:
        """构建消息列表（支持多模态）"""
        messages = []
        
        # 系统消息
        messages.append(Message(role='system', content=self.system_prompt))
        
        # 添加历史对话
        for msg in self.memory.dialog_buffer:
            if isinstance(msg.get('content'), dict) and msg['content'].get('images'):
                # 多模态历史消息
                content = [{"type": "text", "text": msg['content'].get('text', '')}]
                for img in msg['content'].get('images', []):
                    content.append({
                        "type": "image_url",
                        "image_url": {"url": f"data:{img['mime_type']};base64,{img['data']}"}
                    })
                messages.append(Message(role=msg['role'], content=content))
            else:
                # 纯文本历史消息
                messages.append(Message(
                    role=msg['role'],
                    content=msg.get('content', '') if isinstance(msg.get('content'), str) else str(msg.get('content', ''))
                ))
        
        # 添加当前消息
        if images:
            content = []
            if text:
                content.append({"type": "text", "text": text})
            
            for img_path in images:
                img_data = self.encode_image(img_path)
                content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:{img_data['mime_type']};base64,{img_data['data']}"}
                })
            
            messages.append(Message(role='user', content=content))
            
            # 保存到记忆
            self.memory.add_dialog('user', {
                'text': text,
                'images': [self.encode_image(p) for p in images]
            })
        else:
            messages.append(Message(role='user', content=text))
            self.memory.add_dialog('user', text)
        
        return messages
    
    async def chat(
        self,
        message: str = "",
        images: List[str] = None,
        stream: bool = True
    ) -> AsyncGenerator[str, None]:
        """
        对话（支持图片）
        
        Args:
            message: 文本消息
            images: 图片路径列表
            stream: 是否流式输出
        """
        images = images or []
        
        # 构建消息
        messages = self.build_messages(message, images)
        
        # 检查是否是技能调用
        if message.strip().startswith('skill '):
            parts = message.strip().split(maxsplit=2)
            if len(parts) >= 2:
                skill_name = parts[1]
                try:
                    params = json.loads(parts[2]) if len(parts) > 2 else {}
                except:
                    params = {}
                
                result = self.execute_skill(skill_name, **params)
                response = f"技能 [{skill_name}] 执行结果:\n```json\n{json.dumps(result, ensure_ascii=False, indent=2)}\n```"
                
                self.memory.add_dialog('assistant', response)
                yield response
                return
        
        # 调用LLM
        if stream:
            full_response = ""
            async for chunk in self.llm.chat_stream(messages):
                full_response += chunk
                yield chunk
            
            self.memory.add_dialog('assistant', full_response)
        else:
            response = await self.llm.chat(messages)
            self.memory.add_dialog('assistant', response.content)
            yield response.content
    
    def execute_skill(self, name: str, **params) -> Dict[str, Any]:
        """执行技能"""
        return self.skills.execute_skill(name, **params)
    
    def analyze_image(self, image_path: str, question: str = "") -> str:
        """
        分析图片
        
        Args:
            image_path: 图片路径
            question: 关于图片的问题
        """
        if not question:
            question = "请详细描述这张图片的内容。"
        
        messages = self.build_messages(question, [image_path])
        
        import asyncio
        response = asyncio.run(self.llm.chat(messages))
        
        return response.content
    
    def compare_images(self, image_paths: List[str], question: str = "") -> str:
        """
        比较多张图片
        
        Args:
            image_paths: 图片路径列表
            question: 比较的问题
        """
        if not question:
            question = "请比较这几张图片，描述它们的异同。"
        
        messages = self.build_messages(question, image_paths)
        
        import asyncio
        response = asyncio.run(self.llm.chat(messages))
        
        return response.content


# 兼容旧接口
MiniAgent = MultimodalAgent
