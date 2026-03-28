#!/usr/bin/env python3
"""
Mini Agent 启动入口
极简Agent框架 - 可直接运行版本
"""

import asyncio
import json
import sys
import os
from pathlib import Path

# 添加core到路径
sys.path.insert(0, str(Path(__file__).parent))

from core.agent import MiniAgent
from core.llm_client import LLMClient, Message, create_client_from_config


class MiniAgentCLI:
    """命令行交互界面"""
    
    def __init__(self, config_path: str = "agent.json"):
        self.config_path = config_path
        
        # 检查配置文件是否存在
        if not Path(config_path).exists():
            print(f"❌ 配置文件不存在: {config_path}")
            print("请先运行配置向导：python main.py --config")
            sys.exit(1)
        
        self.agent = MiniAgent(config_path)
        self.config = self._load_config(config_path)
        
        print("=" * 60)
        print("🤖 Mini Agent 已启动")
        print(f"   Model: {self.config.get('llm', {}).get('model')}")
        print(f"   Provider: {self.config.get('llm', {}).get('provider')}")
        print(f"   Skills: {', '.join(self.agent.get_skills_list()) or 'None'}")
        print("=" * 60)
        print("\n输入 'help' 查看命令，'quit' 退出\n")
    
    def _load_config(self, config_path: str) -> dict:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    async def run(self):
        """主循环"""
        while True:
            try:
                user_input = input("\n👤 You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 再见！")
                    break
                
                if user_input.lower() == 'help':
                    self._show_help()
                    continue
                
                if user_input.lower() == 'skills':
                    self._show_skills()
                    continue
                
                if user_input.lower() == 'memory':
                    self._show_memory()
                    continue
                
                if user_input.lower().startswith('skill '):
                    # 直接执行技能
                    await self._direct_skill_exec(user_input[6:])
                    continue
                
                # 处理消息
                await self._process_message(user_input)
                
            except KeyboardInterrupt:
                print("\n\n👋 再见！")
                break
            except Exception as e:
                print(f"\n❌ 错误: {e}")
    
    async def _direct_skill_exec(self, skill_input: str):
        """直接执行技能"""
        parts = skill_input.split(maxsplit=1)
        if not parts:
            print("用法: skill <技能名> [参数JSON]")
            return
        
        skill_name = parts[0]
        params = {}
        
        if len(parts) > 1:
            try:
                params = json.loads(parts[1])
            except:
                print("参数必须是有效的JSON格式")
                return
        
        result = self.agent.execute_skill(skill_name, **params)
        print(f"\n🔧 技能执行结果:")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    async def _process_message(self, user_input: str):
        """处理用户消息"""
        try:
            print("\n🤖 Agent: ", end="", flush=True)
            
            # 调用Agent
            response = await self.agent.chat(user_input)
            
            # 输出响应
            print(response)
            
        except Exception as e:
            print(f"\n❌ 处理消息错误: {e}")
    
    def _show_help(self):
        """显示帮助"""
        print("""
📖 可用命令:
  help              - 显示帮助
  skills            - 列出所有技能
  memory            - 查看当前记忆状态
  skill <名> [参数] - 直接执行技能（如：skill calculator {"expression": "1+1"}）
  quit              - 退出程序

💡 提示:
  - 直接输入问题与Agent对话
  - Agent会自动使用合适的技能和工具
  - 重要信息会自动保存到记忆系统
  - 可以使用中文或英文输入
""")
    
    def _show_skills(self):
        """显示技能列表"""
        skills = self.agent.skills.list_skills()
        if not skills:
            print("\n📭 没有加载任何技能")
            return
        
        print("\n🔧 已加载技能:")
        for skill in skills:
            status = "✅" if skill.execute else "📖"
            print(f"  {status} {skill.name}: {skill.description}")
        
        print('\n直接执行: skill <技能名> {"参数": "值"}')
    
    def _show_memory(self):
        """显示记忆状态"""
        print("\n🧠 记忆状态:")
        print(f"  对话记忆: {len(self.agent.memory.dialog_buffer)} 条")
        print(f"  会话记忆: {len(self.agent.memory.session_buffer)} 条")
        
        if self.agent.memory.dialog_buffer:
            print("\n  最近对话:")
            for msg in self.agent.memory.dialog_buffer[-3:]:
                content = msg['content'][:50] + "..." if len(msg['content']) > 50 else msg['content']
                print(f"    {msg['role']}: {content}")


def setup_config():
    """配置向导"""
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
            "dialog_level": {
                "enabled": True,
                "max_messages": 20
            },
            "session_level": {
                "enabled": True,
                "file": "memory/session_buffer.md"
            },
            "long_term": {
                "enabled": True,
                "storage": "memory/long_term/"
            }
        },
        "skills": {
            "auto_load": True,
            "skills_dir": "./skills",
            "enabled_skills": ["*"]
        },
        "system_prompt": "你是一个极简Agent助手。\n1. 使用工具完成任务\n2. 自动加载并使用合适的技能\n3. 维护三层记忆系统\n4. 回复简洁明了"
    }
    
    # 选择Provider
    print("\n选择LLM Provider:")
    print("1. OpenAI (api.openai.com)")
    print("2. DeepSeek (api.deepseek.com)")
    print("3. 硅基流动 (api.siliconflow.cn)")
    print("4. 自定义API")
    print("5. 使用示例配置（需手动编辑）")
    
    choice = input("\n选择 (1-5): ").strip()
    
    if choice == "1":
        config["llm"] = {
            "provider": "openai",
            "base_url": "https://api.openai.com/v1",
            "api_key": input("API Key: ").strip(),
            "model": input("模型 (默认: gpt-4o-mini): ").strip() or "gpt-4o-mini",
            "alias": "openai"
        }
    elif choice == "2":
        config["llm"] = {
            "provider": "openai",
            "base_url": "https://api.deepseek.com/v1",
            "api_key": input("API Key: ").strip(),
            "model": input("模型 (默认: deepseek-chat): ").strip() or "deepseek-chat",
            "alias": "deepseek"
        }
    elif choice == "3":
        config["llm"] = {
            "provider": "openai",
            "base_url": "https://api.siliconflow.cn/v1",
            "api_key": input("API Key: ").strip(),
            "model": input("模型 (默认: Qwen/Qwen2.5-7B-Instruct): ").strip() or "Qwen/Qwen2.5-7B-Instruct",
            "alias": "siliconflow"
        }
    elif choice == "4":
        config["llm"] = {
            "provider": "openai",
            "base_url": input("API Base URL: ").strip(),
            "api_key": input("API Key: ").strip(),
            "model": input("模型名称: ").strip(),
            "alias": "custom"
        }
    else:
        # 复制示例配置
        print("\n将创建示例配置，请手动编辑 agent.json 添加API密钥")
        config["llm"] = {
            "provider": "openai",
            "base_url": "https://api.openai.com/v1",
            "api_key": "your-api-key-here",
            "model": "gpt-4o-mini",
            "alias": "default"
        }
    
    # 保存配置
    with open("agent.json", 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print("\n✅ 配置已保存到 agent.json")
    print("现在可以运行: python main.py")


def quick_test():
    """快速测试"""
    print("=" * 60)
    print("🧪 Mini Agent 快速测试")
    print("=" * 60)
    
    # 测试技能系统
    print("\n1. 测试技能系统...")
    from core.skill_system import SkillManager
    sm = SkillManager("./skills")
    skills = sm.list_skills()
    print(f"   已加载 {len(skills)} 个技能:")
    for s in skills:
        print(f"     - {s.name}: {s.description}")
    
    # 测试计算器
    print("\n2. 测试计算器技能...")
    calc = sm.get_skill("calculator")
    if calc and calc.execute:
        result = calc.execute(expression="2 + 2 * 3")
        print(f"   2 + 2 * 3 = {result}")
    
    # 测试天气
    print("\n3. 测试天气技能...")
    weather = sm.get_skill("weather")
    if weather and weather.execute:
        print(f"   天气技能可用: {weather.description}")
    
    print("\n✅ 测试完成！")


async def main():
    """主函数"""
    # 处理命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] == "--config":
            setup_config()
            return
        elif sys.argv[1] == "--test":
            quick_test()
            return
        elif sys.argv[1] == "--help":
            print("""
Mini Agent - 极简通用Agent框架

用法:
  python main.py           启动交互式界面
  python main.py --config  运行配置向导
  python main.py --test    运行快速测试
  python main.py --help    显示帮助

配置文件:
  agent.json - 主配置文件（可通过 --config 创建）

技能开发:
  在 skills/ 目录下创建新文件夹
  包含 skill.json (元数据) 和 skill.py (执行代码)
  重启后自动加载

更多信息:
  查看 README.md 和文档
""")
            return
    
    # 检查配置文件
    if not Path("agent.json").exists():
        print("❌ 配置文件不存在: agent.json")
        print("\n首次使用请运行配置向导:")
        print("  python main.py --config")
        return
    
    # 启动CLI
    cli = MiniAgentCLI("agent.json")
    await cli.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"\n❌ 程序错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
