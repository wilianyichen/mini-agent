#!/usr/bin/env python3
"""
技能创建向导
帮助用户快速创建新技能
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path
import json
import re


class SkillCreatorDialog(tk.Toplevel):
    """技能创建对话框"""
    
    def __init__(self, parent=None):
        if parent is None:
            self.root = tk.Tk()
            self.root.withdraw()
        else:
            self.root = parent
            
        super().__init__(self.root)
        self.title("🔧 创建新技能")
        self.geometry("700x800")
        self.resizable(True, True)
        
        # 居中
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.winfo_width()) // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
        
        self.skill_data = None
        
        self._create_ui()
        
        self.transient(self.root)
        self.grab_set()
    
    def _create_ui(self):
        """创建UI"""
        # 标题
        ttk.Label(
            self,
            text="创建新技能",
            font=('微软雅黑', 16, 'bold')
        ).pack(pady=10)
        
        # 基本信息
        basic_frame = ttk.LabelFrame(self, text="基本信息", padding=10)
        basic_frame.pack(fill=tk.X, padx=20, pady=5)
        
        # 技能名称
        ttk.Label(basic_frame, text="技能名称 (*):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar()
        ttk.Entry(basic_frame, textvariable=self.name_var, width=40).grid(row=0, column=1, sticky=tk.W, padx=5)
        ttk.Label(basic_frame, text="(小写字母、数字、下划线)").grid(row=0, column=2, sticky=tk.W)
        
        # 显示名称
        ttk.Label(basic_frame, text="显示名称:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.display_name_var = tk.StringVar()
        ttk.Entry(basic_frame, textvariable=self.display_name_var, width=40).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        # 版本
        ttk.Label(basic_frame, text="版本:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.version_var = tk.StringVar(value="1.0.0")
        ttk.Entry(basic_frame, textvariable=self.version_var, width=40).grid(row=2, column=1, sticky=tk.W, padx=5)
        
        # 作者
        ttk.Label(basic_frame, text="作者:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.author_var = tk.StringVar()
        ttk.Entry(basic_frame, textvariable=self.author_var, width=40).grid(row=3, column=1, sticky=tk.W, padx=5)
        
        # 描述
        ttk.Label(basic_frame, text="描述:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.desc_var = tk.StringVar()
        ttk.Entry(basic_frame, textvariable=self.desc_var, width=40).grid(row=4, column=1, columnspan=2, sticky=tk.W, padx=5)
        
        # 参数配置
        params_frame = ttk.LabelFrame(self, text="参数配置", padding=10)
        params_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        # 参数列表
        self.params = []
        
        # 参数输入区
        input_frame = ttk.Frame(params_frame)
        input_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(input_frame, text="参数名:").pack(side=tk.LEFT)
        self.param_name_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.param_name_var, width=15).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(input_frame, text="类型:").pack(side=tk.LEFT)
        self.param_type_var = tk.StringVar(value="string")
        ttk.Combobox(input_frame, textvariable=self.param_type_var, values=["string", "number", "boolean", "array", "object"], width=10, state="readonly").pack(side=tk.LEFT, padx=5)
        
        ttk.Label(input_frame, text="描述:").pack(side=tk.LEFT)
        self.param_desc_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.param_desc_var, width=20).pack(side=tk.LEFT, padx=5)
        
        self.param_required_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(input_frame, text="必填", variable=self.param_required_var).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(input_frame, text="添加参数", command=self._add_param).pack(side=tk.LEFT, padx=10)
        
        # 参数列表显示
        self.param_listbox = tk.Listbox(params_frame, height=6)
        self.param_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        
        ttk.Button(params_frame, text="删除选中参数", command=self._remove_param).pack(anchor=tk.W)
        
        # 代码预览
        preview_frame = ttk.LabelFrame(self, text="代码预览", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        self.preview_text = scrolledtext.ScrolledText(preview_frame, wrap=tk.WORD)
        self.preview_text.pack(fill=tk.BOTH, expand=True)
        
        # 按钮
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Button(btn_frame, text="生成预览", command=self._generate_preview).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="创建技能", command=self._create_skill).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self.destroy).pack(side=tk.RIGHT, padx=5)
    
    def _add_param(self):
        """添加参数"""
        name = self.param_name_var.get().strip()
        if not name:
            messagebox.showerror("错误", "请输入参数名")
            return
        
        param = {
            "name": name,
            "type": self.param_type_var.get(),
            "description": self.param_desc_var.get(),
            "required": self.param_required_var.get()
        }
        self.params.append(param)
        self._update_param_list()
        
        # 清空输入
        self.param_name_var.set("")
        self.param_desc_var.set("")
    
    def _remove_param(self):
        """删除参数"""
        selection = self.param_listbox.curselection()
        if selection:
            idx = selection[0]
            del self.params[idx]
            self._update_param_list()
    
    def _update_param_list(self):
        """更新参数列表显示"""
        self.param_listbox.delete(0, tk.END)
        for p in self.params:
            req = "必填" if p['required'] else "可选"
            self.param_listbox.insert(tk.END, f"{p['name']} ({p['type']}) - {p['description']} [{req}]")
    
    def _generate_preview(self):
        """生成代码预览"""
        name = self.name_var.get() or "example_skill"
        display_name = self.display_name_var.get() or name
        desc = self.desc_var.get() or f"{display_name}技能"
        
        # 生成skill.json
        skill_json = {
            "name": name,
            "version": self.version_var.get(),
            "description": desc,
            "author": self.author_var.get(),
            "entry": "skill.py",
            "functions": [
                {
                    "name": "execute",
                    "description": f"执行{display_name}",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            ]
        }
        
        for p in self.params:
            skill_json["functions"][0]["parameters"]["properties"][p["name"]] = {
                "type": p["type"],
                "description": p["description"]
            }
            if p["required"]:
                skill_json["functions"][0]["parameters"]["required"].append(p["name"])
        
        # 生成skill.py
        params_code = ", ".join([f"{p['name']}: {self._get_type_hint(p['type'])}" for p in self.params])
        if params_code:
            params_code += ", **kwargs"
        else:
            params_code = "**kwargs"
        
        preview = f"""=== skill.json ===
{json.dumps(skill_json, indent=2, ensure_ascii=False)}

=== skill.py ===
#!/usr/bin/env python3
\"\"\"
{display_name} Skill
\"\"\"

from typing import Dict, Any


async def execute({params_code}) -> Dict[str, Any]:
    \"\"\"
    执行{display_name}
    \"\"\"
    try:
        # TODO: 实现你的技能逻辑
        result = "执行成功"
        
        return {{
            "success": True,
            "result": result
        }}
    except Exception as e:
        return {{
            "success": False,
            "error": str(e)
        }}
"""
        
        self.preview_text.delete('1.0', tk.END)
        self.preview_text.insert('1.0', preview)
    
    def _get_type_hint(self, type_name: str) -> str:
        """获取类型提示"""
        mapping = {
            "string": "str",
            "number": "float",
            "boolean": "bool",
            "array": "list",
            "object": "dict"
        }
        return mapping.get(type_name, "Any")
    
    def _create_skill(self):
        """创建技能文件"""
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("错误", "请输入技能名称")
            return
        
        # 验证名称格式
        if not re.match(r'^[a-z][a-z0-9_]*$', name):
            messagebox.showerror("错误", "技能名称只能包含小写字母、数字、下划线，且必须以字母开头")
            return
        
        # 检查是否已存在
        skill_dir = Path("skills") / name
        if skill_dir.exists():
            if not messagebox.askyesno("确认", f"技能 '{name}' 已存在，是否覆盖？"):
                return
        
        # 创建目录
        skill_dir.mkdir(parents=True, exist_ok=True)
        
        # 生成文件
        self._generate_preview()
        
        # 保存skill.json
        skill_json_text = self.preview_text.get('1.0', tk.END).split("=== skill.py ===")[0].replace("=== skill.json ===", "").strip()
        with open(skill_dir / "skill.json", 'w', encoding='utf-8') as f:
            f.write(skill_json_text)
        
        # 保存skill.py
        skill_py_text = self.preview_text.get('1.0', tk.END).split("=== skill.py ===")[1].strip()
        with open(skill_dir / "skill.py", 'w', encoding='utf-8') as f:
            f.write(skill_py_text)
        
        messagebox.showinfo("成功", f"技能 '{name}' 创建成功！\\n路径: {skill_dir}")
        self.skill_data = {"name": name, "path": str(skill_dir)}
        self.destroy()
    
    def get_skill_data(self):
        """获取创建的技能数据"""
        self.wait_window()
        return self.skill_data


if __name__ == '__main__':
    dialog = SkillCreatorDialog()
    result = dialog.get_skill_data()
    if result:
        print(f"创建了技能: {result}")
