"""
多模态LLM客户端
支持文本+图片输入
"""

import json
import base64
from typing import List, Dict, Any, Optional, AsyncGenerator
from dataclasses import dataclass
import aiohttp


@dataclass
class Message:
    role: str
    content: Any  # 可以是字符串或列表（多模态）


@dataclass
class LLMResponse:
    content: str
    usage: Dict[str, int]
    model: str


class OpenAIMultimodalClient:
    """支持多模态的OpenAI客户端 (GPT-4V)"""
    
    def __init__(self, base_url: str, api_key: str, model: str):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.model = model
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def prepare_messages(self, messages: List[Message]) -> List[Dict]:
        """准备消息，支持多模态"""
        prepared = []
        for msg in messages:
            if isinstance(msg.content, str):
                # 纯文本消息
                prepared.append({
                    "role": msg.role,
                    "content": msg.content
                })
            elif isinstance(msg.content, list):
                # 多模态消息（文本+图片）
                content_parts = []
                for part in msg.content:
                    if part.get("type") == "text":
                        content_parts.append({
                            "type": "text",
                            "text": part["text"]
                        })
                    elif part.get("type") == "image_url":
                        content_parts.append({
                            "type": "image_url",
                            "image_url": part["image_url"]
                        })
                
                prepared.append({
                    "role": msg.role,
                    "content": content_parts
                })
        return prepared
    
    async def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> LLMResponse:
        """非流式对话"""
        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": self.model,
            "messages": self.prepare_messages(messages),
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=self.headers, json=payload) as resp:
                data = await resp.json()
                
                if resp.status != 200:
                    error_msg = data.get('error', {}).get('message', 'Unknown error')
                    raise Exception(f"API错误: {error_msg}")
                
                choice = data['choices'][0]
                content = choice['message'].get('content', '')
                
                return LLMResponse(
                    content=content,
                    usage=data.get('usage', {}),
                    model=data.get('model', self.model)
                )
    
    async def chat_stream(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> AsyncGenerator[str, None]:
        """流式对话"""
        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": self.model,
            "messages": self.prepare_messages(messages),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=self.headers, json=payload) as resp:
                async for line in resp.content:
                    line = line.decode('utf-8').strip()
                    
                    if line.startswith('data: '):
                        data_str = line[6:]
                        
                        if data_str == '[DONE]':
                            break
                        
                        try:
                            data = json.loads(data_str)
                            delta = data['choices'][0].get('delta', {})
                            content = delta.get('content', '')
                            
                            if content:
                                yield content
                        except json.JSONDecodeError:
                            continue


class QwenMultimodalClient:
    """通义千问多模态客户端"""
    
    def __init__(self, api_key: str, model: str = "qwen-vl-plus"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://dashscope.aliyuncs.com/api/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def prepare_messages(self, messages: List[Message]) -> List[Dict]:
        """准备千问格式的消息"""
        prepared = []
        for msg in messages:
            if isinstance(msg.content, str):
                prepared.append({
                    "role": msg.role,
                    "content": [{"text": msg.content}]
                })
            elif isinstance(msg.content, list):
                content_list = []
                for part in msg.content:
                    if part.get("type") == "text":
                        content_list.append({"text": part["text"]})
                    elif part.get("type") == "image_url":
                        # 千问格式支持base64图片
                        image_url = part["image_url"]["url"]
                        if image_url.startswith("data:"):
                            # 提取base64数据
                            import re
                            match = re.match(r'data:image/\w+;base64,(.+)', image_url)
                            if match:
                                content_list.append({"image": match.group(1)})
                        else:
                            content_list.append({"image": image_url})
                
                prepared.append({
                    "role": msg.role,
                    "content": content_list
                })
        return prepared
    
    async def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> LLMResponse:
        """对话"""
        url = f"{self.base_url}/services/aigc/multimodal-generation/generation"
        
        payload = {
            "model": self.model,
            "input": {
                "messages": self.prepare_messages(messages)
            },
            "parameters": {
                "temperature": temperature,
                "max_tokens": max_tokens
            }
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=self.headers, json=payload) as resp:
                data = await resp.json()
                
                if resp.status != 200:
                    raise Exception(f"API错误: {data}")
                
                output = data.get('output', {})
                choices = output.get('choices', [{}])
                content = choices[0].get('message', {}).get('content', [{}])[0].get('text', '')
                
                return LLMResponse(
                    content=content,
                    usage=data.get('usage', {}),
                    model=self.model
                )


class MultimodalLLMClient:
    """统一多模态LLM客户端"""
    
    def __init__(
        self,
        provider: str = "openai",
        base_url: str = "https://api.openai.com/v1",
        api_key: str = "",
        model: str = "gpt-4-vision-preview"
    ):
        self.provider = provider
        
        if provider == "openai":
            self.client = OpenAIMultimodalClient(base_url, api_key, model)
        elif provider == "qwen":
            self.client = QwenMultimodalClient(api_key, model)
        else:
            # 默认使用OpenAI格式
            self.client = OpenAIMultimodalClient(base_url, api_key, model)
    
    async def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> LLMResponse:
        """对话"""
        return await self.client.chat(messages, temperature, max_tokens)
    
    async def chat_stream(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> AsyncGenerator[str, None]:
        """流式对话"""
        if hasattr(self.client, 'chat_stream'):
            async for chunk in self.client.chat_stream(messages, temperature, max_tokens):
                yield chunk
        else:
            response = await self.chat(messages, temperature, max_tokens)
            yield response.content


def create_multimodal_client_from_config(config: dict):
    """从配置创建多模态客户端"""
    # 检测是否是视觉模型
    model = config.get('model', '')
    vision_models = [
        'gpt-4-vision', 'gpt-4o', 'claude-3', 
        'qwen-vl', 'llava', 'gemini-pro-vision'
    ]
    
    is_vision = any(v in model.lower() for v in vision_models)
    
    if is_vision:
        return MultimodalLLMClient(
            provider=config.get('provider', 'openai'),
            base_url=config.get('base_url', 'https://api.openai.com/v1'),
            api_key=config.get('api_key', ''),
            model=model
        )
    else:
        # 使用普通客户端
        from .llm_client import LLMClient
        return LLMClient(
            provider=config.get('provider', 'openai'),
            base_url=config.get('base_url', 'https://api.openai.com/v1'),
            api_key=config.get('api_key', ''),
            model=model
        )
