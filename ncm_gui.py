#!/usr/bin/env python3
"""
网易云音乐 NCM 格式转换为 MP3/FLAC 工具 - GUI版本
"""

import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import time

try:
    from ncmdump import NeteaseCloudMusicFile
except ImportError:
    messagebox.showerror("错误", "请先安装依赖: pip install ncmdump-py")
    sys.exit(1)


class NCMConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NCM转换器 - 网易云音乐转MP3/FLAC")
        self.root.geometry("700x750")
        self.root.resizable(True, True)
        
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.output_format = tk.StringVar(value="mp3")
        self.is_converting = False
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="NCM转换器", font=("微软雅黑", 18, "bold"))
        title_label.pack(pady=(0, 10))
        
        desc_label = ttk.Label(main_frame, text="将网易云音乐NCM格式转换为MP3/FLAC格式", foreground="gray")
        desc_label.pack(pady=(0, 20))
        
        input_frame = ttk.LabelFrame(main_frame, text="输入", padding="10")
        input_frame.pack(fill=tk.X, pady=5)
        
        ttk.Entry(input_frame, textvariable=self.input_path, width=50).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(input_frame, text="浏览文件", command=self.browse_input_file).pack(side=tk.LEFT)
        ttk.Button(input_frame, text="浏览文件夹", command=self.browse_input_folder).pack(side=tk.LEFT, padx=(5, 0))
        
        output_frame = ttk.LabelFrame(main_frame, text="输出", padding="10")
        output_frame.pack(fill=tk.X, pady=5)
        
        ttk.Entry(output_frame, textvariable=self.output_path, width=50).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(output_frame, text="选择文件夹", command=self.browse_output_folder).pack(side=tk.LEFT)
        
        format_frame = ttk.LabelFrame(main_frame, text="输出格式", padding="10")
        format_frame.pack(fill=tk.X, pady=5)
        
        ttk.Radiobutton(format_frame, text="MP3", variable=self.output_format, value="mp3").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(format_frame, text="FLAC (无损)", variable=self.output_format, value="flac").pack(side=tk.LEFT, padx=10)
        
        options_frame = ttk.LabelFrame(main_frame, text="选项", padding="10")
        options_frame.pack(fill=tk.X, pady=5)
        
        self.recursive_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="递归处理子文件夹", variable=self.recursive_var).pack(anchor=tk.W)
        
        self.delete_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="转换完成后删除源文件", variable=self.delete_var).pack(anchor=tk.W)
        
        self.convert_btn = tk.Button(main_frame, text="开始转换", command=self.start_convert, 
                                      bg="#4CAF50", fg="white", font=("微软雅黑", 12), 
                                      width=15, height=1, relief=tk.FLAT)
        self.convert_btn.pack(pady=20)
        
        log_frame = ttk.LabelFrame(main_frame, text="日志", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = tk.Text(log_frame, height=10, width=60, state=tk.DISABLED)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
        
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=(5, 0))
        
    def browse_input_file(self):
        filename = filedialog.askopenfilename(
            title="选择NCM文件",
            filetypes=[("NCM文件", "*.ncm"), ("所有文件", "*.*")]
        )
        if filename:
            self.input_path.set(filename)
            
    def browse_input_folder(self):
        folder = filedialog.askdirectory(title="选择NCM文件夹")
        if folder:
            self.input_path.set(folder)
            
    def browse_output_folder(self):
        folder = filedialog.askdirectory(title="选择输出文件夹")
        if folder:
            self.output_path.set(folder)
            
    def log(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        
    def convert_single_file(self, ncm_path, output_folder=None):
        try:
            ncmfile = NeteaseCloudMusicFile(str(ncm_path))
            ncmfile.decrypt()
            
            title = ncmfile.music_metadata.name
            artist = ', '.join(ncmfile.music_metadata.artists) if ncmfile.music_metadata.artists else 'Unknown'
            
            if output_folder and Path(output_folder).is_dir():
                output_path = Path(output_folder) / (ncm_path.stem + '.' + self.output_format.get())
            elif output_folder:
                output_path = Path(output_folder).with_suffix(f'.{self.output_format.get()}')
            else:
                output_path = ncm_path.with_suffix('').with_suffix(f'.{self.output_format.get()}')
            
            output_folder_obj = output_path.parent
            output_folder_obj.mkdir(parents=True, exist_ok=True)
            
            ncmfile.dump_music(str(output_path))
            
            self.log(f"✓ {title} - {artist}")
            self.log(f"  保存为: {output_path}")
            
            if self.delete_var.get():
                ncm_path.unlink()
                self.log(f"  已删除源文件")
                
            return True
            
        except Exception as e:
            self.log(f"✗ 转换失败: {ncm_path.name}")
            self.log(f"  原因: {str(e)}")
            return False
            
    def convert_folder_thread(self, folder_path):
        folder_path = Path(folder_path)
        output_folder = self.output_path.get().strip() or None
        
        if output_folder:
            output_folder = Path(output_folder)
            output_folder.mkdir(parents=True, exist_ok=True)
        else:
            output_folder = folder_path
        
        pattern = '**/*.ncm' if self.recursive_var.get() else '*.ncm'
        ncm_files = list(folder_path.glob(pattern))
        
        if not ncm_files:
            self.log("未找到NCM文件")
            self.finish_convert()
            return
            
        self.log(f"开始转换 {len(ncm_files)} 个文件...\n")
        
        success_count = 0
        for ncm_file in ncm_files:
            if self.convert_single_file(ncm_file, output_folder):
                success_count += 1
                
        self.log(f"\n转换完成: {success_count}/{len(ncm_files)} 个文件成功")
        self.finish_convert()
        
    def convert_file_thread(self, file_path):
        self.log(f"开始转换文件...\n")
        
        output_folder = self.output_path.get().strip() or None
        
        success = self.convert_single_file(Path(file_path), output_folder)
            
        self.log("\n转换完成!")
        self.finish_convert()
        
    def start_convert(self):
        input_val = self.input_path.get().strip()
        
        if not input_val:
            messagebox.showwarning("警告", "请选择输入文件或文件夹")
            return
            
        input_path = Path(input_val)
        
        if not input_path.exists():
            messagebox.showerror("错误", "输入路径不存在")
            return
            
        self.is_converting = True
        self.convert_btn.config(state=tk.DISABLED)
        self.progress.start()
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        
        if input_path.is_file():
            thread = threading.Thread(target=self.convert_file_thread, args=(input_path,))
        else:
            thread = threading.Thread(target=self.convert_folder_thread, args=(input_path,))
            
        thread.daemon = True
        thread.start()
        
    def finish_convert(self):
        self.is_converting = False
        self.progress.stop()
        self.convert_btn.config(state=tk.NORMAL)
        messagebox.showinfo("完成", "转换完成!")


def main():
    root = tk.Tk()
    
    try:
        style = ttk.Style()
        style.theme_use('clam')
    except:
        pass
    
    app = NCMConverterApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
