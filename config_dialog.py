#!/usr/bin/env python3
"""
初始配置对话框
首次启动时引导用户配置API和选择技能
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
from pathlib import Path


class InitialConfigDialog(tk.Toplevel):
    """初始配置对话框"""
    
    # 预设的模型配置模板
    MODEL_TEMPLATES = {
        "OpenAI": {
            "provider": "openai",
            "base_url": "https://api.openai.com/v1",
            "model": "gpt-4o-mini",
            "api_key": ""
        },
        "DeepSeek": {
            "provider": "openai",
            "base_url": "https://api.deepseek.com/v1",
            "model": "deepseek-chat",
            "api_key": ""
        },
        "Anthropic Claude": {
            "provider": "anthropic",
            "base_url": "https://api.anthropic.com",
            "model": "claude-3-sonnet-20240229",
            "api_key": ""
        },
        "SiliconFlow": {
            "provider": "openai",
            "base_url": "https://api.siliconflow.cn/v1",
            "model": "Qwen/Qwen2.5-7B-Instruct",
            "api_key": ""
        },
        "自定义": {
            "provider": "openai",
            "base_url": "",
            "model": "",
            "api_key": ""
        }
    }
    
    # 预设技能列表
    AVAILABLE_SKILLS = [
        {"name": "calculator", "desc": "计算器 - 数学表达式计算", "default": True},
        {"name": "weather", "desc": "天气查询 - 获取城市天气", "default": True},
        {"name": "file_manager", "desc": "文件管理 - 文件读写操作", "default": True},
        {"name": "shell", "desc": "Shell执行 - 运行系统命令", "default": False},
        {"name": "web_search", "desc": "网页搜索 - 搜索引擎查询", "default": False},
    ]
    
    def __init__(self, parent=None):
        if parent is None:
            self.root = tk.Tk()
            self.root.withdraw()  # 隐藏主窗口
        else:
            self.root = parent
            
        super().__init__(self.root)
        self.title("🚀 Mini Agent 初始配置")
        self.geometry("600x700")
        self.resizable(False, False)
        
        # 居中显示
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.winfo_width()) // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
        
        self.config_data = None
        self.selected_skills = []
        
        self._create_ui()
        
        # 模态对话框
        self.transient(self.root)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
        
    def _create_ui(self):
        """创建UI"""
        # 标题
        ttk.Label(
            self,
            text="欢迎使用 Mini Agent",
            font=('微软雅黑', 16, 'bold')
        ).pack(pady=10)
        
        ttk.Label(
            self,
            text="请完成以下配置以开始使用",
            font=('微软雅黑', 10),
            foreground='gray'
        ).pack()
        
        # 创建Notebook
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 模型配置页
        self._create_model_page()
        
        # 技能选择页
        self._create_skills_page()
        
        # 高级配置页
        self._create_advanced_page()
        
        # 底部按钮
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Button(
            btn_frame,
            text="保存配置",
            command=self._save_config,
            style='Accent.TButton'
        ).pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="取消",
            command=self._on_cancel
        ).pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="加载示例配置",
            command=self._load_example
        ).pack(side=tk.LEFT, padx=5)
    
    def _create_model_page(self):
        """创建模型配置页"""
        page = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(page, text="🤖 模型配置")
        
        # 模板选择
        ttk.Label(page, text="选择模型提供商:", font=('微软雅黑', 10, 'bold')).pack(anchor=tk.W, pady=(0, 5))
        
        self.template_var = tk.StringVar(value="OpenAI")
        template_combo = ttk.Combobox(
            page,
            textvariable=self.template_var,
            values=list(self.MODEL_TEMPLATES.keys()),
            state="readonly",
            width=40
        )
        template_combo.pack(fill=tk.X, pady=5)
        template_combo.bind('<<ComboboxSelected>>', self._on_template_change)
        
        ttk.Separator(page, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # API配置表单
        form_frame = ttk.LabelFrame(page, text="API配置", padding=10)
        form_frame.pack(fill=tk.X, pady=5)
        
        # Provider
        ttk.Label(form_frame, text="Provider:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.provider_var = tk.StringVar(value="openai")
        ttk.Entry(form_frame, textvariable=self.provider_var, width=40).grid(row=0, column=1, sticky=tk.W, padx=5)
        ttk.Label(form_frame, text="(openai/anthropic)").grid(row=0, column=2, sticky=tk.W)
        
        # Base URL
        ttk.Label(form_frame, text="Base URL:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.base_url_var = tk.StringVar(value="https://api.openai.com/v1")
        ttk.Entry(form_frame, textvariable=self.base_url_var, width=40).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        # API Key
        ttk.Label(form_frame, text="API Key:*").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.api_key_var = tk.StringVar()
        api_key_entry = ttk.Entry(form_frame, textvariable=self.api_key_var, width=40, show='*')
        api_key_entry.grid(row=2, column=1, sticky=tk.W, padx=5)
        
        # 显示/隐藏API Key
        self.show_key_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            form_frame,
            text="显示",
            variable=self.show_key_var,
            command=lambda: api_key_entry.config(show='' if self.show_key_var.get() else '*')
        ).grid(row=2, column=2, sticky=tk.W)
        
        # Model
        ttk.Label(form_frame, text="Model:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.model_var = tk.StringVar(value="gpt-4o-mini")
        ttk.Entry(form_frame, textvariable=self.model_var, width=40).grid(row=3, column=1, sticky=tk.W, padx=5)
        
        # 提示
        ttk.Label(
            page,
            text="💡 提示: 你可以在之后通过菜单栏的'配置'选项修改这些设置",
            font=('微软雅黑', 9),
            foreground='gray'
        ).pack(side=tk.BOTTOM, pady=10)
    
    def _create_skills_page(self):
        """创建技能选择页"""
        page = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(page, text="🔧 技能选择")
        
        ttk.Label(
            page,
            text="选择要启用的技能 (双击查看详情):",
            font=('微软雅黑', 10, 'bold')
        ).pack(anchor=tk.W, pady=(0, 10))
        
        # 技能列表
        skills_frame = ttk.Frame(page)
        skills_frame.pack(fill=tk.BOTH, expand=True)
        
        self.skill_vars = {}
        for i, skill in enumerate(self.AVAILABLE_SKILLS):
            var = tk.BooleanVar(value=skill['default'])
            self.skill_vars[skill['name']] = var
            
            cb = ttk.Checkbutton(
                skills_frame,
                text=f"{skill['name']}: {skill['desc']}",
                variable=var
            )
            cb.pack(anchor=tk.W, pady=3)
        
        # 自定义技能路径
        ttk.Separator(page, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        path_frame = ttk.LabelFrame(page, text="技能目录", padding=10)
        path_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(path_frame, text="技能存放路径:").pack(anchor=tk.W)
        self.skills_dir_var = tk.StringVar(value="./skills")
        ttk.Entry(path_frame, textvariable=self.skills_dir_var, width=50).pack(fill=tk.X, pady=5)
        
        ttk.Label(
            path_frame,
            text="💡 技能文件夹结构: skills/<skill_name>/skill.json + skill.py",
            font=('微软雅黑', 9),
            foreground='gray'
        ).pack(anchor=tk.W)
    
    def _create_advanced_page(self):
        """创建高级配置页"""
        page = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(page, text="⚙️ 高级配置")
        
        # 记忆配置
        memory_frame = ttk.LabelFrame(page, text="记忆系统", padding=10)
        memory_frame.pack(fill=tk.X, pady=5)
        
        self.dialog_memory_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            memory_frame,
            text="启用对话级记忆 (最近20条消息)",
            variable=self.dialog_memory_var
        ).pack(anchor=tk.W)
        
        self.session_memory_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            memory_frame,
            text="启用会话级记忆 (保存到文件)",
            variable=self.session_memory_var
        ).pack(anchor=tk.W)
        
        self.long_term_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            memory_frame,
            text="启用长期记忆 (重要信息持久化)",
            variable=self.long_term_var
        ).pack(anchor=tk.W)
        
        # 工作区配置
        ttk.Separator(page, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        workspace_frame = ttk.LabelFrame(page, text="工作区", padding=10)
        workspace_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(workspace_frame, text="工作区路径:").pack(anchor=tk.W)
        self.workspace_var = tk.StringVar(value="./workspace")
        ttk.Entry(workspace_frame, textvariable=self.workspace_var, width=50).pack(fill=tk.X, pady=5)
        
        # 系统提示词
        ttk.Separator(page, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        prompt_frame = ttk.LabelFrame(page, text="系统提示词", padding=10)
        prompt_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.system_prompt = scrolledtext.ScrolledText(prompt_frame, height=6, wrap=tk.WORD)
        self.system_prompt.pack(fill=tk.BOTH, expand=True)
        self.system_prompt.insert('1.0', '你是一个有用的AI助手。你可以使用各种工具来帮助用户完成任务。')
    
    def _on_template_change(self, event=None):
        """模板选择改变"""
        template_name = self.template_var.get()
        template = self.MODEL_TEMPLATES.get(template_name, {})
        
        self.provider_var.set(template.get('provider', 'openai'))
        self.base_url_var.set(template.get('base_url', ''))
        self.model_var.set(template.get('model', ''))
        # 不清除API Key，让用户自己输入
    
    def _load_example(self):
        """加载示例配置"""
        self.template_var.set("DeepSeek")
        self._on_template_change()
        self.api_key_var.set("sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
        messagebox.showinfo("提示", "已加载示例配置。请记得将API Key替换为你自己的密钥！")
    
    def _save_config(self):
        """保存配置"""
        # 验证
        if not self.api_key_var.get().strip():
            messagebox.showerror("错误", "请输入API Key！")
            self.notebook.select(0)
            return
        
        # 构建配置
        config = {
            "id": "mini-agent",
            "name": "Mini Agent",
            "description": "我的极简Agent",
            "workspace_dir": self.workspace_var.get(),
            "llm": {
                "provider": self.provider_var.get(),
                "base_url": self.base_url_var.get(),
                "api_key": self.api_key_var.get(),
                "model": self.model_var.get(),
                "alias": "default"
            },
            "memory": {
                "dialog_level": {
                    "enabled": self.dialog_memory_var.get(),
                    "max_messages": 20
                },
                "session_level": {
                    "enabled": self.session_memory_var.get(),
                    "file": "memory/session_buffer.md"
                },
                "long_term": {
                    "enabled": self.long_term_var.get(),
                    "storage": "memory/long_term/"
                }
            },
            "skills": {
                "auto_load": True,
                "skills_dir": self.skills_dir_var.get(),
                "enabled_skills": [name for name, var in self.skill_vars.items() if var.get()]
            },
            "system_prompt": self.system_prompt.get('1.0', tk.END).strip()
        }
        
        # 保存到文件
        try:
            with open('agent.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self.config_data = config
            messagebox.showinfo("成功", "配置已保存！正在启动 Mini Agent...")
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {e}")
    
    def _on_cancel(self):
        """取消配置"""
        if messagebox.askyesno("确认", "不配置将无法使用Mini Agent。是否退出？"):
            self.config_data = None
            self.destroy()
            if isinstance(self.root, tk.Tk):
                self.root.quit()
    
    def get_config(self):
        """获取配置数据"""
        self.wait_window()
        return self.config_data


def check_and_show_config():
    """检查配置并显示初始配置对话框"""
    config_path = Path('agent.json')
    
    if not config_path.exists():
        dialog = InitialConfigDialog()
        return dialog.get_config()
    
    # 配置文件存在，加载它
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"加载配置失败: {e}")
        dialog = InitialConfigDialog()
        return dialog.get_config()


if __name__ == '__main__':
    # 测试
    config = check_and_show_config()
    if config:
        print("配置完成:")
        print(json.dumps(config, indent=2, ensure_ascii=False))
