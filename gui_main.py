#!/usr/bin/env python3
"""
Mini Agent 图形界面版本
支持图片传入和多模态对话
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import asyncio
import threading
import json
import base64
import io
from pathlib import Path
from PIL import Image, ImageTk
import sys
import os

# 确保路径正确
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).parent

sys.path.insert(0, str(BASE_DIR))

try:
    from core.multimodal_agent import MultimodalAgent, MultimodalMessage
except ImportError as e:
    print(f"错误: 无法导入MultimodalAgent: {e}")
    print(f"请确保core目录存在且包含multimodal_agent.py")
    sys.exit(1)


class ImagePreviewDialog(tk.Toplevel):
    """图片预览对话框"""
    def __init__(self, parent, image_path):
        super().__init__(parent)
        self.title("图片预览")
        self.geometry("600x500")
        
        try:
            img = Image.open(image_path)
            max_size = (550, 400)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            label = tk.Label(self, image=photo)
            label.image = photo
            label.pack(pady=10)
            
            info_text = f"文件: {Path(image_path).name}\n"
            info_text += f"尺寸: {img.size[0]}x{img.size[1]}\n"
            info_text += f"大小: {Path(image_path).stat().st_size / 1024:.1f} KB"
            
            info_label = tk.Label(self, text=info_text, justify=tk.LEFT, wraplength=550)
            info_label.pack(pady=5)
        except Exception as e:
            tk.Label(self, text=f"无法加载图片: {e}", fg="red").pack(pady=20)
        
        ttk.Button(self, text="关闭", command=self.destroy).pack(pady=10)


class MiniAgentGUI:
    """Mini Agent 图形界面"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🤖 Mini Agent - 智能助手（多模态版）")
        self.root.geometry("1400x900")
        self.root.minsize(1000, 700)
        
        self.config_path = BASE_DIR / "agent.json"
        self.agent = None
        self.current_images = []
        self.is_generating = False
        
        self.setup_styles()
        self.create_widgets()
        self.init_agent()
    
    def setup_styles(self):
        """设置界面样式"""
        style = ttk.Style()
        style.configure('TButton', padding=6, font=('微软雅黑', 10))
        style.configure('TLabel', font=('微软雅黑', 10))
    
    def create_widgets(self):
        """创建界面组件"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=3)
        main_frame.rowconfigure(2, weight=1)
        
        # 顶部信息栏
        info_frame = ttk.Frame(main_frame)
        info_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        info_frame.columnconfigure(0, weight=1)
        
        self.status_label = ttk.Label(info_frame, text="🟡 正在初始化...", font=('微软雅黑', 10))
        self.status_label.grid(row=0, column=0, sticky=tk.W)
        
        btn_frame = ttk.Frame(info_frame)
        btn_frame.grid(row=0, column=1, sticky=tk.E)
        
        ttk.Button(btn_frame, text="⚙️ 配置", command=self.open_config).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="🔄 重启", command=self.restart_agent).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="📝 新对话", command=self.new_chat).pack(side=tk.LEFT, padx=2)
        
        # 对话显示区域
        chat_frame = ttk.LabelFrame(main_frame, text="对话历史", padding="5")
        chat_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        chat_frame.columnconfigure(0, weight=1)
        chat_frame.rowconfigure(0, weight=1)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame, wrap=tk.WORD, font=('微软雅黑', 11),
            padx=10, pady=10, state=tk.DISABLED
        )
        self.chat_display.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.chat_display.tag_configure('user', foreground='#1976D2', font=('微软雅黑', 11, 'bold'))
        self.chat_display.tag_configure('assistant', foreground='#388E3C', font=('微软雅黑', 11, 'bold'))
        self.chat_display.tag_configure('system', foreground='#757575', font=('微软雅黑', 10, 'italic'))
        self.chat_display.tag_configure('timestamp', foreground='#9E9E9E', font=('微软雅黑', 9))
        
        # 输入区域
        input_frame = ttk.LabelFrame(main_frame, text="输入消息（支持图片上传）", padding="5")
        input_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        input_frame.columnconfigure(0, weight=1)
        input_frame.rowconfigure(0, weight=1)
        
        self.input_box = tk.Text(input_frame, height=5, font=('微软雅黑', 11), wrap=tk.WORD)
        self.input_box.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        self.input_box.bind('<Return>', self.on_enter_pressed)
        self.input_box.bind('<Shift-Return>', self.on_shift_enter)
        
        btn_frame = ttk.Frame(input_frame)
        btn_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(btn_frame, text="📎 添加图片", command=self.add_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🖼️ 清空图片", command=self.clear_images).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 粘贴", command=self.paste_image).pack(side=tk.LEFT, padx=5)
        
        self.image_frame = ttk.LabelFrame(btn_frame, text="已选图片")
        self.image_frame.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        
        ttk.Button(btn_frame, text="📤 发送", command=self.send_message).pack(side=tk.RIGHT, padx=5)
        self.stop_btn = ttk.Button(btn_frame, text="🛑 停止", command=self.stop_generation, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.RIGHT, padx=5)
        
        # 技能面板
        skill_frame = ttk.LabelFrame(main_frame, text="可用技能", padding="5")
        skill_frame.grid(row=0, column=1, rowspan=3, sticky=(tk.N, tk.S, tk.E), padx=(10, 0))
        skill_frame.configure(width=280)
        
        self.skill_listbox = tk.Listbox(skill_frame, font=('微软雅黑', 10), width=35)
        self.skill_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        self.skill_listbox.bind('<<ListboxSelect>>', self.on_skill_select)
        
        self.skill_desc = tk.Text(skill_frame, height=10, font=('微软雅黑', 9), 
                                   wrap=tk.WORD, state=tk.DISABLED, bg='#f5f5f5')
        self.skill_desc.pack(fill=tk.X, pady=5)
        
        ttk.Button(skill_frame, text="▶️ 执行技能", command=self.execute_selected_skill).pack(fill=tk.X, pady=5)
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100, mode='indeterminate')
        self.progress_bar.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
    
    def init_agent(self):
        """初始化Agent"""
        try:
            if not self.config_path.exists():
                self.show_error(f"配置文件不存在: {self.config_path}")
                return
            
            self.agent = MultimodalAgent(str(self.config_path))
            model = self.agent.config.get('llm', {}).get('model', 'unknown')
            provider = self.agent.config.get('llm', {}).get('provider', 'unknown')
            
            self.status_label.config(text=f"🟢 {provider}/{model}")
            self.update_skill_list()
            
            self.append_message("system", "✅ Mini Agent 多模态版已启动！支持文本对话和图片分析。")
            
        except Exception as e:
            self.status_label.config(text=f"🔴 错误")
            self.show_error(f"初始化失败: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def update_skill_list(self):
        """更新技能列表"""
        self.skill_listbox.delete(0, tk.END)
        if self.agent:
            try:
                for skill in self.agent.skills.list_skills():
                    self.skill_listbox.insert(tk.END, f"✅ {skill.name}")
            except:
                pass
    
    def on_skill_select(self, event):
        """选择技能"""
        selection = self.skill_listbox.curselection()
        if selection and self.agent:
            skill_name = self.skill_listbox.get(selection[0]).split()[1]
            try:
                skill = self.agent.skills.get_skill(skill_name)
                if skill:
                    self.skill_desc.config(state=tk.NORMAL)
                    self.skill_desc.delete(1.0, tk.END)
                    self.skill_desc.insert(tk.END, f"📌 {skill.name} v{skill.version}\n")
                    self.skill_desc.insert(tk.END, f"👤 {skill.author}\n\n")
                    self.skill_desc.insert(tk.END, f"📝 {skill.description}\n")
                    self.skill_desc.config(state=tk.DISABLED)
            except:
                pass
    
    def execute_selected_skill(self):
        """执行技能"""
        selection = self.skill_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请先选择技能")
            return
        
        skill_name = self.skill_listbox.get(selection[0]).split()[1]
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"执行: {skill_name}")
        dialog.geometry("400x300")
        
        ttk.Label(dialog, text="参数 (JSON):").pack(pady=5)
        text = tk.Text(dialog, height=10, font=('Consolas', 10))
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        text.insert(1.0, "{}\n")
        
        def exec_skill():
            try:
                params = json.loads(text.get(1.0, tk.END).strip())
                result = self.agent.execute_skill(skill_name, **params)
                self.append_message("system", f"🔧 [{skill_name}]\n{json.dumps(result, indent=2, ensure_ascii=False)}")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("错误", str(e))
        
        ttk.Button(dialog, text="执行", command=exec_skill).pack(pady=10)
    
    def add_image(self):
        """添加图片"""
        paths = filedialog.askopenfilenames(
            title="选择图片",
            filetypes=[('图片', '*.png *.jpg *.jpeg *.gif *.webp'), ('全部', '*.*')]
        )
        for path in paths:
            self.add_image_path(path)
    
    def add_image_path(self, path):
        """添加图片路径"""
        if path and Path(path).exists() and path not in self.current_images:
            self.current_images.append(path)
            self.update_image_preview()
            self.append_message("system", f"🖼️ {Path(path).name}")
    
    def paste_image(self):
        """粘贴图片"""
        try:
            from PIL import ImageGrab
            img = ImageGrab.grabclipboard()
            if img:
                temp_dir = BASE_DIR / "temp"
                temp_dir.mkdir(exist_ok=True)
                temp_path = temp_dir / f"paste_{id(img)}.png"
                img.save(temp_path)
                self.add_image_path(str(temp_path))
            else:
                messagebox.showinfo("提示", "剪贴板无图片")
        except Exception as e:
            messagebox.showerror("错误", f"粘贴失败: {e}")
    
    def update_image_preview(self):
        """更新预览"""
        for widget in self.image_frame.winfo_children():
            widget.destroy()
        
        for i, path in enumerate(self.current_images[:4]):
            try:
                img = Image.open(path)
                img.thumbnail((50, 50))
                photo = ImageTk.PhotoImage(img)
                
                lbl = tk.Label(self.image_frame, image=photo, cursor="hand2")
                lbl.image = photo
                lbl.pack(side=tk.LEFT, padx=2)
                lbl.bind('<Button-1>', lambda e, p=path: self.preview_image(p))
            except:
                pass
    
    def preview_image(self, path):
        """预览"""
        ImagePreviewDialog(self.root, path)
    
    def clear_images(self):
        """清空"""
        self.current_images.clear()
        self.update_image_preview()
    
    def send_message(self):
        """发送消息"""
        if not self.agent or self.is_generating:
            return
        
        msg = self.input_box.get(1.0, tk.END).strip()
        if not msg and not self.current_images:
            return
        
        self.append_message("user", msg if msg else "[图片]")
        self.input_box.delete(1.0, tk.END)
        
        self.is_generating = True
        self.stop_btn.config(state=tk.NORMAL)
        self.progress_bar.start(10)
        self.status_label.config(text="🟡 思考中...")
        
        thread = threading.Thread(target=self.process_async, args=(msg,))
        thread.daemon = True
        thread.start()
    
    def process_async(self, msg):
        """异步处理"""
        try:
            images = self.current_images.copy()
            self.root.after(0, self.clear_images)
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            chunks = []
            async def collect():
                async for chunk in self.agent.chat(msg, images=images):
                    chunks.append(chunk)
                    self.root.after(0, lambda c=chunk: self.append_chunk(c))
            
            loop.run_until_complete(collect())
            loop.close()
            
            self.root.after(0, self.finish_response)
            
        except Exception as e:
            self.root.after(0, lambda: self.show_error(str(e)))
        finally:
            self.root.after(0, self.reset_state)
    
    def append_chunk(self, chunk):
        """追加块"""
        self.chat_display.config(state=tk.NORMAL)
        if not hasattr(self, '_resp_started'):
            from datetime import datetime
            self.chat_display.insert(tk.END, f"\n[{datetime.now().strftime('%H:%M:%S')}] ", 'timestamp')
            self.chat_display.insert(tk.END, "Agent:\n", 'assistant')
            self._resp_started = True
        self.chat_display.insert(tk.END, chunk)
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def finish_response(self):
        """完成"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, "\n\n")
        self.chat_display.config(state=tk.DISABLED)
        if hasattr(self, '_resp_started'):
            delattr(self, '_resp_started')
    
    def reset_state(self):
        """重置状态"""
        self.is_generating = False
        self.stop_btn.config(state=tk.DISABLED)
        self.progress_bar.stop()
        model = self.agent.config.get('llm', {}).get('model', 'unknown') if self.agent else 'unknown'
        self.status_label.config(text=f"🟢 {model}")
    
    def append_message(self, role, text):
        """追加消息"""
        self.chat_display.config(state=tk.NORMAL)
        from datetime import datetime
        ts = datetime.now().strftime("%H:%M:%S")
        
        if role == 'user':
            self.chat_display.insert(tk.END, f"\n[{ts}] ", 'timestamp')
            self.chat_display.insert(tk.END, "你:\n", 'user')
            self.chat_display.insert(tk.END, f"{text}\n")
        elif role == 'assistant':
            pass  # 由append_chunk处理
        else:
            self.chat_display.insert(tk.END, f"[{ts}] ", 'timestamp')
            self.chat_display.insert(tk.END, f"{text}\n\n", 'system')
        
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def on_enter_pressed(self, event):
        if not event.state & 0x1:
            self.send_message()
            return 'break'
    
    def on_shift_enter(self, event):
        pass
    
    def stop_generation(self):
        self.is_generating = False
        self.reset_state()
    
    def new_chat(self):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete(1.0, tk.END)
        self.chat_display.config(state=tk.DISABLED)
        if self.agent:
            self.agent.memory.dialog_buffer.clear()
        self.clear_images()
        self.append_message("system", "📝 新对话")
    
    def open_config(self):
        import subprocess
        if self.config_path.exists():
            subprocess.run(['notepad', str(self.config_path)])
    
    def restart_agent(self):
        self.init_agent()
    
    def show_error(self, msg):
        self.append_message("system", f"❌ {msg}")
        messagebox.showerror("错误", msg)


def main():
    try:
        from PIL import Image
        import aiohttp
    except ImportError as e:
        print(f"缺少依赖: {e}")
        print("运行: pip install Pillow aiohttp")
        input("按回车退出...")
        return
    
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    
    MiniAgentGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
