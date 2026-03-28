#!/usr/bin/env python3
"""
Mini Agent GUI 版本
基于Tkinter的图形界面
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog, simpledialog
import asyncio
import threading
import json
import sys
from pathlib import Path
from datetime import datetime

# 添加core到路径
sys.path.insert(0, str(Path(__file__).parent))

from core.agent import MiniAgent


class MiniAgentGUI:
    """Mini Agent 图形界面"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Mini Agent")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # 设置主题
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Agent实例
        self.agent = None
        self.config = None
        
        # 创建UI
        self._create_menu()
        self._create_main_layout()
        
        # 检查配置
        self._check_config()
    
    def _create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="新建对话", command=self._new_chat)
        file_menu.add_command(label="导出对话", command=self._export_chat)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        # 配置菜单
        config_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="配置", menu=config_menu)
        config_menu.add_command(label="模型设置", command=self._show_config)
        config_menu.add_command(label="重新加载技能", command=self._reload_skills)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="使用说明", command=self._show_help)
        help_menu.add_command(label="关于", command=self._show_about)
    
    def _create_main_layout(self):
        """创建主布局"""
        # 主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧边栏
        self._create_sidebar(main_frame)
        
        # 右侧聊天区域
        self._create_chat_area(main_frame)
    
    def _create_sidebar(self, parent):
        """创建侧边栏"""
        sidebar = ttk.Frame(parent, width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        sidebar.pack_propagate(False)
        
        # 状态显示
        self.status_label = ttk.Label(
            sidebar, 
            text="未连接", 
            font=('Microsoft YaHei', 10, 'bold')
        )
        self.status_label.pack(pady=10)
        
        # 技能列表
        ttk.Label(sidebar, text="技能列表", font=('Microsoft YaHei', 11, 'bold')).pack(anchor=tk.W, pady=(10, 5))
        
        self.skill_listbox = tk.Listbox(
            sidebar, 
            height=10,
            font=('Microsoft YaHei', 10)
        )
        self.skill_listbox.pack(fill=tk.X, pady=5)
        self.skill_listbox.bind('<Double-Button-1>', self._on_skill_double_click)
        
        # 技能操作按钮
        skill_btn_frame = ttk.Frame(sidebar)
        skill_btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(
            skill_btn_frame, 
            text="执行", 
            command=self._execute_selected_skill
        ).pack(side=tk.LEFT, expand=True, padx=2)
        
        ttk.Button(
            skill_btn_frame, 
            text="刷新", 
            command=self._reload_skills
        ).pack(side=tk.LEFT, expand=True, padx=2)
        
        # 记忆按钮
        ttk.Separator(sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Button(
            sidebar, 
            text="查看记忆", 
            command=self._show_memory
        ).pack(fill=tk.X, pady=5)
        
        ttk.Button(
            sidebar, 
            text="保存会话", 
            command=self._save_session
        ).pack(fill=tk.X, pady=5)
        
        # 快速工具
        ttk.Separator(sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        ttk.Label(sidebar, text="快速工具", font=('Microsoft YaHei', 11, 'bold')).pack(anchor=tk.W)
        
        ttk.Button(
            sidebar, 
            text="打开工作区", 
            command=self._open_workspace
        ).pack(fill=tk.X, pady=2)
        
        ttk.Button(
            sidebar, 
            text="查询天气", 
            command=lambda: self._quick_skill('weather', {'city': 'Beijing'})
        ).pack(fill=tk.X, pady=2)
        
        ttk.Button(
            sidebar, 
            text="计算器", 
            command=lambda: self._quick_skill('calculator', {'expression': ''})
        ).pack(fill=tk.X, pady=2)
    
    def _create_chat_area(self, parent):
        """创建聊天区域"""
        chat_frame = ttk.Frame(parent)
        chat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 聊天记录显示区
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=('Microsoft YaHei', 11),
            padx=10,
            pady=10,
            state=tk.DISABLED
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 配置标签样式
        self.chat_display.tag_config('user', foreground='#3498db', font=('Microsoft YaHei', 11, 'bold'))
        self.chat_display.tag_config('agent', foreground='#2c3e50', font=('Microsoft YaHei', 11))
        self.chat_display.tag_config('skill', foreground='#27ae60', font=('Microsoft YaHei', 10))
        self.chat_display.tag_config('tool', foreground='#e67e22', font=('Microsoft YaHei', 10))
        self.chat_display.tag_config('system', foreground='#7f8c8d', font=('Microsoft YaHei', 10, 'italic'))
        self.chat_display.tag_config('timestamp', foreground='#bdc3c7', font=('Microsoft YaHei', 9))
        
        # 输入区域
        input_frame = ttk.Frame(chat_frame)
        input_frame.pack(fill=tk.X)
        
        self.input_box = ttk.Entry(
            input_frame,
            font=('Microsoft YaHei', 11)
        )
        self.input_box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.input_box.bind('<Return>', lambda e: self._send_message())
        
        ttk.Button(
            input_frame,
            text="发送",
            command=self._send_message
        ).pack(side=tk.RIGHT)
        
        # 快捷输入按钮
        quick_frame = ttk.Frame(chat_frame)
        quick_frame.pack(fill=tk.X, pady=(5, 0))
        
        quick_buttons = [
            ("清空", self._clear_chat),
            ("示例", self._load_example),
            ("帮助", self._show_help_in_chat)
        ]
        
        for text, command in quick_buttons:
            ttk.Button(quick_frame, text=text, command=command).pack(side=tk.LEFT, padx=2)
    
    def _check_config(self):
        """检查配置文件"""
        if not Path('agent.json').exists():
            self._append_message('system', '欢迎使用 Mini Agent！请先配置API密钥。')
            self._show_config()
        else:
            try:
                self._init_agent()
            except Exception as e:
                self._append_message('system', f'初始化失败: {e}请检查配置。')
    
    def _init_agent(self):
        """初始化Agent"""
        self.agent = MiniAgent('agent.json')
        self.config = self.agent.config
        
        # 更新状态
        model = self.config.get('llm', {}).get('model', 'unknown')
        self.status_label.config(text=f"已连接: {model}")
        
        # 加载技能列表
        self._reload_skills()
        
        # 显示欢迎信息
        self._append_message('system', f'Mini Agent 已就绪模型: {model}输入 help 查看帮助')
    
    def _reload_skills(self):
        """重新加载技能"""
        if not self.agent:
            return
        
        self.skill_listbox.delete(0, tk.END)
        
        for skill in self.agent.skills.list_skills():
            status = "OK" if skill.execute else "DOC"
            self.skill_listbox.insert(tk.END, f"[{status}] {skill.name}")
        
        self._append_message('system', f'已加载 {self.skill_listbox.size()} 个技能')
    
    def _send_message(self):
        """发送消息"""
        message = self.input_box.get().strip()
        if not message:
            return
        
        self.input_box.delete(0, tk.END)
        
        # 显示用户消息
        self._append_message('user', message)
        
        # 异步处理
        thread = threading.Thread(target=self._process_message, args=(message,))
        thread.daemon = True
        thread.start()
    
    def _process_message(self, message):
        """处理消息（在后台线程）"""
        try:
            if not self.agent:
                self.root.after(0, lambda: self._append_message('system', 'Agent未初始化'))
                return
            
            # 运行异步聊天
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            response = loop.run_until_complete(self.agent.chat(message))
            loop.close()
            
            # 在主线程更新UI
            self.root.after(0, lambda: self._append_message('agent', response))
            
        except Exception as e:
            self.root.after(0, lambda: self._append_message('system', f'错误: {e}'))
    
    def _append_message(self, role, message):
        """添加消息到聊天区"""
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        if role == 'user':
            self.chat_display.insert(tk.END, f'\n[{timestamp}] ', 'timestamp')
            self.chat_display.insert(tk.END, '你: ', 'user')
            self.chat_display.insert(tk.END, f'{message}\n', 'user')
        elif role == 'agent':
            self.chat_display.insert(tk.END, f'\n[{timestamp}] ', 'timestamp')
            self.chat_display.insert(tk.END, 'Agent: ', 'agent')
            self.chat_display.insert(tk.END, f'{message}\n', 'agent')
        elif role == 'skill':
            self.chat_display.insert(tk.END, f'[技能执行]\n', 'skill')
            self.chat_display.insert(tk.END, f'{message}\n', 'skill')
        elif role == 'tool':
            self.chat_display.insert(tk.END, f'[工具执行]\n', 'tool')
            self.chat_display.insert(tk.END, f'{message}\n', 'tool')
        else:
            self.chat_display.insert(tk.END, f'\n[{timestamp}] ', 'timestamp')
            self.chat_display.insert(tk.END, f'{message}\n', 'system')
        
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def _on_skill_double_click(self, event):
        """双击技能执行"""
        self._execute_selected_skill()
    
    def _execute_selected_skill(self):
        """执行选中的技能"""
        selection = self.skill_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请先选择一个技能")
            return
        
        skill_text = self.skill_listbox.get(selection[0])
        skill_name = skill_text.split('] ')[1]
        
        # 弹出参数输入对话框
        param_dialog = tk.Toplevel(self.root)
        param_dialog.title(f"执行技能: {skill_name}")
        param_dialog.geometry("400x300")
        
        ttk.Label(param_dialog, text="参数 (JSON格式):").pack(pady=5)
        
        param_text = scrolledtext.ScrolledText(param_dialog, height=10)
        param_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        param_text.insert(tk.END, '{}')
        
        def do_execute():
            try:
                params = json.loads(param_text.get('1.0', tk.END))
                result = self.agent.execute_skill(skill_name, **params)
                
                self._append_message('skill', f'{skill_name}:\n{json.dumps(result, ensure_ascii=False, indent=2)}')
                param_dialog.destroy()
            except json.JSONDecodeError:
                messagebox.showerror("错误", "参数必须是有效的JSON格式")
            except Exception as e:
                messagebox.showerror("错误", str(e))
        
        ttk.Button(param_dialog, text="执行", command=do_execute).pack(pady=10)
    
    def _quick_skill(self, skill_name, default_params):
        """快速执行技能"""
        if not self.agent:
            messagebox.showwarning("提示", "Agent未初始化")
            return
        
        # 对于需要输入的技能，弹出对话框
        if skill_name == 'calculator' and not default_params.get('expression'):
            expr = simpledialog.askstring("计算器", "输入表达式:", initialvalue="1 + 1")
            if expr:
                default_params['expression'] = expr
            else:
                return
        
        if skill_name == 'weather' and not default_params.get('city'):
            city = simpledialog.askstring("天气查询", "输入城市:", initialvalue="Beijing")
            if city:
                default_params['city'] = city
            else:
                return
        
        try:
            result = self.agent.execute_skill(skill_name, **default_params)
            self._append_message('skill', f'{skill_name}:\n{json.dumps(result, ensure_ascii=False, indent=2)}')
        except Exception as e:
            messagebox.showerror("错误", str(e))
    
    def _show_config(self):
        """显示配置对话框"""
        config_window = tk.Toplevel(self.root)
        config_window.title("模型配置")
        config_window.geometry("500x400")
        
        # 配置表单
        ttk.Label(config_window, text="API Base URL:").pack(pady=5)
        url_entry = ttk.Entry(config_window, width=50)
        url_entry.pack()
        url_entry.insert(0, self.config.get('llm', {}).get('base_url', '') if self.config else 'https://api.openai.com/v1')
        
        ttk.Label(config_window, text="API Key:").pack(pady=5)
        key_entry = ttk.Entry(config_window, width=50, show='*')
        key_entry.pack()
        
        ttk.Label(config_window, text="模型:").pack(pady=5)
        model_entry = ttk.Entry(config_window, width=50)
        model_entry.pack()
        model_entry.insert(0, self.config.get('llm', {}).get('model', 'gpt-4o-mini') if self.config else 'gpt-4o-mini')
        
        def save_config():
            config = {
                "id": "mini-agent",
                "name": "Mini Agent",
                "description": "极简Agent",
                "workspace_dir": "./workspace",
                "llm": {
                    "provider": "openai",
                    "base_url": url_entry.get(),
                    "api_key": key_entry.get(),
                    "model": model_entry.get(),
                    "alias": "default"
                },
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
            
            with open('agent.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            messagebox.showinfo("成功", "配置已保存")
            config_window.destroy()
            
            # 重新初始化
            self._init_agent()
        
        ttk.Button(config_window, text="保存", command=save_config).pack(pady=20)
    
    def _show_memory(self):
        """显示记忆窗口"""
        if not self.agent:
            messagebox.showwarning("提示", "Agent未初始化")
            return
        
        memory_window = tk.Toplevel(self.root)
        memory_window.title("记忆查看")
        memory_window.geometry("600x500")
        
        notebook = ttk.Notebook(memory_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 对话记忆
        dialog_frame = ttk.Frame(notebook)
        notebook.add(dialog_frame, text='对话记忆')
        
        dialog_text = scrolledtext.ScrolledText(dialog_frame, wrap=tk.WORD)
        dialog_text.pack(fill=tk.BOTH, expand=True)
        
        for msg in self.agent.memory.dialog_buffer:
            dialog_text.insert(tk.END, f"[{msg['timestamp']}] {msg['role']}:\n{msg['content']}\n\n")
        
        # 会话记忆
        session_frame = ttk.Frame(notebook)
        notebook.add(session_frame, text='会话记忆')
        
        session_text = scrolledtext.ScrolledText(session_frame, wrap=tk.WORD)
        session_text.pack(fill=tk.BOTH, expand=True)
        
        for entry in self.agent.memory.session_buffer:
            session_text.insert(tk.END, f"{entry}\n")
    
    def _save_session(self):
        """保存会话"""
        if not self.agent:
            return
        
        self.agent.save_session("用户手动保存会话")
        self._append_message('system', '会话已保存')
    
    def _open_workspace(self):
        """打开工作区"""
        import subprocess
        subprocess.run(['explorer', 'D:\\project\\mini-agent\\workspace'])
    
    def _new_chat(self):
        """新建对话"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete('1.0', tk.END)
        self.chat_display.config(state=tk.DISABLED)
        
        if self.agent:
            self.agent.memory.dialog_buffer.clear()
        
        self._append_message('system', '新对话已开始')
    
    def _export_chat(self):
        """导出对话"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.chat_display.get('1.0', tk.END))
            messagebox.showinfo("成功", f"对话已保存到: {filename}")
    
    def _clear_chat(self):
        """清空聊天"""
        self._new_chat()
    
    def _load_example(self):
        """加载示例"""
        examples = [
            "北京天气怎么样？",
            "计算 123 * 456",
            "帮我创建一个新文件 test.txt",
            "当前时间是多少？"
        ]
        
        example_window = tk.Toplevel(self.root)
        example_window.title("示例")
        example_window.geometry("400x300")
        
        for i, example in enumerate(examples):
            ttk.Button(
                example_window,
                text=example,
                command=lambda e=example: [self.input_box.insert(0, e), example_window.destroy()]
            ).pack(fill=tk.X, padx=10, pady=5)
    
    def _show_help_in_chat(self):
        """在聊天区显示帮助"""
        help_text = """
可用命令:
- 直接输入问题与Agent对话
- 使用侧边栏技能按钮快速执行
- 双击技能列表中的技能执行

快捷操作:
- 新建对话: Ctrl+N
- 导出对话: Ctrl+S
- 发送消息: Enter
"""
        self._append_message('system', help_text)
    
    def _show_help(self):
        """显示帮助窗口"""
        messagebox.showinfo("帮助", """
Mini Agent - 极简AI助手

使用方法:
1. 在底部输入框输入问题，按Enter发送
2. 从左侧选择技能双击执行
3. 使用快捷按钮快速操作

支持技能:
- calculator: 计算器
- weather: 天气查询
- 更多技能可自定义添加

快捷键:
- Enter: 发送消息
- Ctrl+N: 新建对话
- Ctrl+S: 导出对话
        """)
    
    def _show_about(self):
        """显示关于窗口"""
        messagebox.showinfo("关于", """
Mini Agent v1.0.0

基于OpenClaw架构的极简Agent框架

特性:
- 三层记忆系统
- 可执行技能系统
- 多Provider支持
- 极简设计

开源项目，自由使用
        """)


def main():
    """主函数"""
    root = tk.Tk()
    app = MiniAgentGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
