"""
LLM客户端实现
支持多Provider: OpenAI, Anthropic, 自定义base_url
"""

import json
import asyncio
from typing import List, Dict, Any, Optional, AsyncGenerator
from dataclasses import dataclass
import aiohttp


@dataclass
class Message:
    role: str
    content: str


@dataclass
class LLMResponse:
    content: str
    usage: Dict[str, int]
    model: str


class OpenAIClient:
    """OpenAI API 客户端"""
    
    def __init__(self, base_url: str, api_key: str, model: str):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.model = model
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    async def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        tools: Optional[List[Dict]] = None
    ) -> LLMResponse:
        """非流式对话"""
        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=self.headers, json=payload) as resp:
                data = await resp.json()
                
                if resp.status != 200:
                    error_msg = data.get('error', {}).get('message', 'Unknown error')
                    raise Exception(f"API错误: {error_msg}")
                
                choice = data['choices'][0]
                content = choice['message'].get('content', '')
                
                # 处理工具调用
                if 'tool_calls' in choice['message']:
                    tool_calls = choice['message']['tool_calls']
                    content = json.dumps({
                        "tool_calls": [
                            {
                                "name": tc['function']['name'],
                                "arguments": json.loads(tc['function']['arguments'])
                            }
                            for tc in tool_calls
                        ]
                    })
                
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
            "messages": [{"role": m.role, "content": m.content} for m in messages],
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


class AnthropicClient:
    """Anthropic Claude API 客户端"""
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.anthropic.com/v1"
        self.headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
    
    async def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> LLMResponse:
        """非流式对话"""
        url = f"{self.base_url}/messages"
        
        # Claude使用不同的消息格式
        system_msg = ""
        user_messages = []
        
        for m in messages:
            if m.role == "system":
                system_msg = m.content
            else:
                user_messages.append({"role": m.role, "content": m.content})
        
        payload = {
            "model": self.model,
            "messages": user_messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        if system_msg:
            payload["system"] = system_msg
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=self.headers, json=payload) as resp:
                data = await resp.json()
                
                if resp.status != 200:
                    error_msg = data.get('error', {}).get('message', 'Unknown error')
                    raise Exception(f"API错误: {error_msg}")
                
                content = data['content'][0]['text'] if data['content'] else ""
                
                return LLMResponse(
                    content=content,
                    usage={
                        "prompt_tokens": data.get('usage', {}).get('input_tokens', 0),
                        "completion_tokens": data.get('usage', {}).get('output_tokens', 0)
                    },
                    model=data.get('model', self.model)
                )


class LLMClient:
    """
    统一LLM客户端
    根据配置自动选择合适的Provider
    """
    
    def __init__(
        self,
        provider: str = "openai",
        base_url: str = "https://api.openai.com/v1",
        api_key: str = "",
        model: str = "gpt-4o-mini"
    ):
        self.provider = provider
        
        if provider == "openai":
            self.client = OpenAIClient(base_url, api_key, model)
        elif provider == "anthropic":
            self.client = AnthropicClient(api_key, model)
        else:
            # 自定义Provider（兼容OpenAI格式）
            self.client = OpenAIClient(base_url, api_key, model)
    
    async def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        tools: Optional[List[Dict]] = None
    ) -> LLMResponse:
        """对话"""
        return await self.client.chat(messages, temperature, max_tokens, tools)
    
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
            # 如果不支持流式，返回完整响应
            response = await self.chat(messages, temperature, max_tokens)
            yield response.content


# 便捷函数
def create_client_from_config(config: dict) -> LLMClient:
    """从配置创建客户端"""
    return LLMClient(
        provider=config.get('provider', 'openai'),
        base_url=config.get('base_url', 'https://api.openai.com/v1'),
        api_key=config.get('api_key', ''),
        model=config.get('model', 'gpt-4o-mini')
    )
