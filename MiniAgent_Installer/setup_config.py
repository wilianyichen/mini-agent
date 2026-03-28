
#!/usr/bin/env python3
import json
import sys
from pathlib import Path

def main():
    print("=" * 60)
    print("🤖 Mini Agent 配置向导")
    print("=" * 60)
    
    config = {
        "id": "mini-agent",
        "name": "Mini Agent",
        "description": "我的极简Agent",
        "workspace_dir": "./workspace",
        "llm": {},
        "memory": {
            "dialog_level": {"enabled": True, "max_messages": 20},
            "session_level": {"enabled": True, "file": "memory/session_buffer.md"},
            "long_term": {"enabled": True, "storage": "memory/long_term/"}
        },
        "skills": {
            "auto_load": True,
            "skills_dir": "./skills",
            "enabled_skills": ["*"]
        },
        "system_prompt": "你是一个极简Agent助手。"
    }
    
    print("\n选择LLM Provider:")
    print("1. OpenAI")
    print("2. DeepSeek")
    print("3. 硅基流动")
    print("4. 自定义")
    
    choice = input("\n选择 (1-4): ").strip()
    
    providers = {
        "1": ("openai", "https://api.openai.com/v1", "gpt-4o-mini"),
        "2": ("openai", "https://api.deepseek.com/v1", "deepseek-chat"),
        "3": ("openai", "https://api.siliconflow.cn/v1", "Qwen/Qwen2.5-7B-Instruct"),
    }
    
    if choice in providers:
        p = providers[choice]
        config["llm"] = {
            "provider": p[0],
            "base_url": p[1],
            "api_key": input("API Key: ").strip(),
            "model": input(f"模型 (默认: {p[2]}): ").strip() or p[2],
            "alias": "default"
        }
    else:
        config["llm"] = {
            "provider": "openai",
            "base_url": input("API Base URL: ").strip(),
            "api_key": input("API Key: ").strip(),
            "model": input("模型名称: ").strip(),
            "alias": "custom"
        }
    
    with open("agent.json", 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print("\n✅ 配置已保存！")
    print("现在可以运行 MiniAgent.exe")
    input("\n按回车键退出...")

if __name__ == "__main__":
    main()
