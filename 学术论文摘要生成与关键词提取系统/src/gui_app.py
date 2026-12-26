"""
增强版图形用户界面（GUI）
支持 PDF 上传、BERT 生成式摘要、结果对比和导出
基于 tkinter 实现
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
from main import AcademicPaperProcessor
from pdf_extractor import PDFTextExtractor, TextFileLoader
from generative_summarizer import BertSummarizer, T5Summarizer
from export_comparison import ResultExporter, ResultComparator
from history_manager import HistoryManager
import threading
import os
import re


class AcademicPaperProcessorGUI:
    """学术论文处理系统 GUI"""
    
    def __init__(self, root):
        """初始化 GUI"""
        self.root = root
        self.root.title("学术论文摘要生成与关键词提取系统 - 增强版")
        self.root.geometry("1400x900")
        
        # 设置窗口图标（可选）
        try:
            self.root.iconbitmap(default='icon.ico')
        except:
            pass
        
        # 配置样式
        self.configure_styles()
        
        self.processor = AcademicPaperProcessor()
        self.pdf_extractor = PDFTextExtractor()
        self.bert_summarizer = None  # 延迟加载
        self.t5_summarizer = None
        self.current_results = None
        self.reference_summary = ""
        self.reference_keywords = []
        self.image_refs = []  # 保存图像引用以便清理
        self.figures = []  # 保存 matplotlib figure 引用
        
        # 历史记录管理器
        self.history_manager = HistoryManager()
        
        self.create_widgets()
        
        # 注册窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def configure_styles(self):
        """配置现代化样式"""
        style = ttk.Style()
        
        # 尝试使用现代主题
        try:
            style.theme_use('vista')  # Windows Vista/7/10
        except:
            try:
                style.theme_use('clam')  # 跨平台备用
            except:
                pass
        
        # 配置自定义颜色
        PRIMARY_COLOR = '#1976D2'      # 深蓝
        SUCCESS_COLOR = '#388E3C'      # 深绿
        BG_COLOR = '#FFFFFF'           # 纯白背景
        CARD_BG = '#FFFFFF'            # 卡片白
        TEXT_COLOR = '#212121'         # 深色文字
        
        # 配置标题样式
        style.configure('Title.TLabel',
                       font=('微软雅黑', 20, 'bold'),
                       foreground=PRIMARY_COLOR,
                       background=BG_COLOR)
        
        # 配置副标题样式
        style.configure('Subtitle.TLabel',
                       font=('微软雅黑', 10),
                       foreground='#757575',
                       background=BG_COLOR)
        
        # 配置按钮样式
        style.configure('TButton',
                       font=('微软雅黑', 10),
                       padding=8)
        
        # 配置 LabelFrame 样式
        style.configure('Card.TLabelframe',
                       background=CARD_BG,
                       foreground=TEXT_COLOR,
                       relief='solid',
                       borderwidth=2)
        
        style.configure('Card.TLabelframe.Label',
                       background=CARD_BG,
                       foreground=TEXT_COLOR,
                       font=('微软雅黑', 11, 'bold'))
        
        # 配置 Notebook 样式
        style.configure('Modern.TNotebook',
                       background=BG_COLOR,
                       borderwidth=0)
        
        style.configure('Modern.TNotebook.Tab',
                       font=('微软雅黑', 10, 'bold'),
                       padding=[20, 12],
                       background='#F5F5F5',
                       foreground='#757575')
        
        # 配置 Treeview（历史记录表格）
        style.configure("Treeview",
                       font=('微软雅黑', 9),
                       rowheight=28,
                       background=BG_COLOR,
                       fieldbackground=BG_COLOR,
                       foreground=TEXT_COLOR)
        
        style.configure("Treeview.Heading",
                       font=('微软雅黑', 10, 'bold'),
                       background='#E3F2FD',
                       foreground=PRIMARY_COLOR)
        
        # 配置 Combobox
        style.configure('TCombobox',
                       font=('微软雅黑', 9),
                       padding=5)
        
        # 配置 Spinbox
        style.configure('TSpinbox',
                       font=('微软雅黑', 9),
                       padding=5)
    
    def create_widgets(self):
        """创建界面组件"""
        # 标题区域 - 使用渐变色背景
        title_frame = ttk.Frame(self.root)
        title_frame.pack(fill='x', padx=15, pady=10)
        
        # 主标题
        title_label = ttk.Label(
            title_frame,
            text="🎓 学术论文摘要生成与关键词提取系统",
            style='Title.TLabel'
        )
        title_label.pack(anchor='center')
        
        # 副标题
        subtitle_label = ttk.Label(
            title_frame,
            text="支持 PDF/TXT | BERT/T5 生成式摘要 | 智能关键词提取 | 结果对比分析 | Word/TXT 导出",
            style='Subtitle.TLabel'
        )
        subtitle_label.pack(anchor='center', pady=(5, 0))
        
        # 分隔线
        separator = ttk.Separator(self.root, orient='horizontal')
        separator.pack(fill='x', padx=20, pady=10)
        
        # === 左侧面板（输入和参数） ===
        left_panel = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        left_panel.pack(fill='both', expand=True, padx=10, pady=5)
        
        # 左侧：输入区域 - 使用卡片样式
        input_frame = ttk.LabelFrame(left_panel, text=" 📝 论文输入 ", padding=15, style='Card.TLabelframe')
        left_panel.add(input_frame, weight=1)
        
        # 文件加载按钮 - 使用现代按钮样式
        btn_frame = ttk.Frame(input_frame)
        btn_frame.pack(fill='x', pady=(0, 10))
        
        # 按钮容器
        btn_container = ttk.Frame(btn_frame)
        btn_container.pack()
        
        btn_load_pdf = ttk.Button(
            btn_container,
            text="📄 加载 PDF",
            command=self.load_pdf_file,
            style='Primary.TButton'
        )
        btn_load_pdf.pack(side='left', padx=5)
        
        btn_load_txt = ttk.Button(
            btn_container,
            text="📝 加载 TXT",
            command=self.load_txt_file,
            style='Primary.TButton'
        )
        btn_load_txt.pack(side='left', padx=5)
        
        btn_clear = ttk.Button(
            btn_container,
            text="🗑️ 清空",
            command=self.clear_text,
            style='Warning.TButton'
        )
        btn_clear.pack(side='left', padx=5)
        
        # 文本输入框 - 使用更好的视觉样式
        self.text_input = scrolledtext.ScrolledText(
            input_frame,
            height=15,
            wrap=tk.WORD,
            font=('Consolas', 10),
            bg='#FFFFFF',
            fg='#212121',
            relief='solid',
            borderwidth=1,
            selectbackground='#E3F2FD',
            selectforeground='#212121'
        )
        self.text_input.pack(fill='both', expand=True, pady=10)
        
        # 文本统计 - 使用图标
        self.text_stats_var = tk.StringVar(value="📊 字数：0")
        text_stats_label = ttk.Label(
            input_frame, 
            textvariable=self.text_stats_var,
            style='Subtitle.TLabel'
        )
        text_stats_label.pack(anchor='w', pady=(10, 0))
        
        # 绑定文本变化事件
        self.text_input.bind('<KeyRelease>', self.update_text_stats)
        
        # 右侧：参数设置 - 使用卡片样式
        param_frame = ttk.LabelFrame(left_panel, text=" ⚙️ 参数设置 ", padding=15, style='Card.TLabelframe')
        left_panel.add(param_frame, weight=1)
        
        # 配置网格布局权重
        param_frame.columnconfigure(1, weight=1)
        param_frame.columnconfigure(2, weight=0)
        
        # 摘要方法选择
        ttk.Label(param_frame, text="摘要方法:", font=('宋体', 9, 'bold')).grid(
            row=0, column=0, padx=5, pady=5, sticky='w')
        
        self.summary_method = ttk.Combobox(
            param_frame,
            values=['TextRank (抽取式) ⭐⭐⭐⭐⭐', 'TF-IDF (抽取式) ⭐⭐⭐⭐', 'BERT (生成式) ⭐⭐⭐', 'T5 (生成式) ⭐⭐'],
            state='readonly',
            width=20
        )
        self.summary_method.set('TextRank (抽取式) ⭐⭐⭐⭐⭐')
        self.summary_method.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # 添加说明标签
        ttk.Label(
            param_frame, 
            text="💡 推荐：TextRank 稳定可靠", 
            font=('宋体', 8), 
            foreground='blue'
        ).grid(row=0, column=2, padx=5, pady=5, sticky='w')
        
        # 摘要长度控制
        ttk.Label(param_frame, text="摘要长度:", font=('宋体', 9, 'bold')).grid(
            row=1, column=0, padx=5, pady=5, sticky='w')
        
        self.summary_length = ttk.Spinbox(param_frame, from_=1, to=10, width=15)
        self.summary_length.set(3)
        self.summary_length.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        ttk.Label(param_frame, text="句子数").grid(row=1, column=2, padx=2, pady=5, sticky='w')
        
        # 关键词方法
        ttk.Label(param_frame, text="关键词方法:", font=('宋体', 9, 'bold')).grid(
            row=2, column=0, padx=5, pady=5, sticky='w')
        
        self.keyword_method = ttk.Combobox(
            param_frame,
            values=['混合方法', 'TF-IDF', 'TextRank'],
            state='readonly',
            width=20
        )
        self.keyword_method.set('混合方法')
        self.keyword_method.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # 关键词数量
        ttk.Label(param_frame, text="关键词数量:", font=('宋体', 9, 'bold')).grid(
            row=3, column=0, padx=5, pady=5, sticky='w')
        
        self.keyword_count = ttk.Spinbox(param_frame, from_=3, to=10, width=15)
        self.keyword_count.set(5)
        self.keyword_count.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        ttk.Label(param_frame, text="个 (3-10)").grid(row=3, column=2, padx=2, pady=5, sticky='w')
        
        # 参考数据输入
        ttk.Separator(param_frame, orient='horizontal').grid(
            row=4, column=0, columnspan=3, sticky='ew', pady=10)
        
        ttk.Label(param_frame, text="参考数据（对比用）:", font=('宋体', 9, 'bold')).grid(
            row=5, column=0, padx=5, pady=5, sticky='w')
        
        ttk.Label(param_frame, text="人工摘要:").grid(row=6, column=0, padx=5, pady=5, sticky='nw')
        self.reference_summary_text = scrolledtext.ScrolledText(
            param_frame, height=4, width=30, font=('宋体', 9))
        self.reference_summary_text.grid(row=6, column=1, padx=5, pady=5, sticky='ew')
        
        ttk.Label(param_frame, text="官方关键词:").grid(row=7, column=0, padx=5, pady=5, sticky='nw')
        self.reference_keywords_entry = ttk.Entry(param_frame, width=30)
        self.reference_keywords_entry.grid(row=7, column=1, padx=5, pady=5, sticky='ew')
        ttk.Label(param_frame, text="用逗号分隔").grid(row=7, column=2, padx=2, pady=5, sticky='w')
        
        param_frame.columnconfigure(1, weight=1)
        
        # 关闭左侧面板
        left_panel.pack(fill='both', expand=True, padx=5, pady=5)
        
        # === 处理按钮区域 - 使用工具栏样式 ===
        btn_process_frame = ttk.Frame(self.root)
        btn_process_frame.pack(fill='x', padx=15, pady=10)
        
        # 主要操作按钮
        self.btn_process = ttk.Button(
            btn_process_frame,
            text="🚀 开始处理",
            command=self.process_thread,
            style='Success.TButton'
        )
        self.btn_process.pack(side='left', padx=8)
        
        btn_compare = ttk.Button(
            btn_process_frame,
            text="📊 生成对比报告",
            command=self.generate_comparison_report
        )
        btn_compare.pack(side='left', padx=8)
        
        btn_export_word = ttk.Button(
            btn_process_frame,
            text="💾 导出 Word",
            command=self.export_to_word
        )
        btn_export_word.pack(side='left', padx=8)
        
        btn_export_txt = ttk.Button(
            btn_process_frame,
            text="📄 导出 TXT",
            command=self.export_to_txt
        )
        btn_export_txt.pack(side='left', padx=8)
        
        # 可视化选项 - 使用复选框样式
        self.visualize_var = tk.BooleanVar(value=True)
        chk_visualize = ttk.Checkbutton(
            btn_process_frame,
            text="📈 生成可视化图表",
            variable=self.visualize_var,
            style='Subtitle.TCheckbutton'
        )
        chk_visualize.pack(side='right', padx=15)
        
        # === 输出区域 - 使用卡片式 Notebook ===
        output_frame = ttk.LabelFrame(self.root, text=" 📋 处理结果 ", padding=15, style='Card.TLabelframe')
        output_frame.pack(fill='both', expand=True, padx=15, pady=10)
        
        # 创建现代化 Notebook
        notebook = ttk.Notebook(output_frame, style='Modern.TNotebook')
        notebook.pack(fill='both', expand=True)
        
        # 摘要标签页 - 添加图标
        summary_tab = ttk.Frame(notebook)
        notebook.add(summary_tab, text=' 📝 摘要内容 ')
        
        self.text_output = scrolledtext.ScrolledText(
            summary_tab,
            height=10,
            wrap=tk.WORD,
            font=('Consolas', 10),
            bg='#FFFFFF',
            fg='#212121',
            relief='solid',
            borderwidth=1,
            selectbackground='#E3F2FD',
            selectforeground='#212121'
        )
        self.text_output.pack(fill='both', expand=True)
        
        # 关键词标签页
        keyword_tab = ttk.Frame(notebook)
        notebook.add(keyword_tab, text=' 🔑 关键词 ')
        
        self.keyword_output = scrolledtext.ScrolledText(
            keyword_tab,
            height=10,
            wrap=tk.WORD,
            font=('Consolas', 10),
            bg='#FFFFFF',
            fg='#212121',
            relief='solid',
            borderwidth=1,
            selectbackground='#E3F2FD',
            selectforeground='#212121'
        )
        self.keyword_output.pack(fill='both', expand=True)
        
        # 对比报告标签页
        comparison_tab = ttk.Frame(notebook)
        notebook.add(comparison_tab, text=' 📊 对比报告 ')
        
        self.comparison_output = scrolledtext.ScrolledText(
            comparison_tab,
            height=10,
            wrap=tk.WORD,
            font=('Consolas', 10),
            bg='#FFFFFF',
            fg='#212121',
            relief='solid',
            borderwidth=1,
            selectbackground='#E3F2FD',
            selectforeground='#212121'
        )
        self.comparison_output.pack(fill='both', expand=True)
        
        # 历史记录标签页
        history_tab = ttk.Frame(notebook)
        notebook.add(history_tab, text=' 📜 历史记录 ')
        
        # 历史记录工具栏
        history_toolbar = ttk.Frame(history_tab)
        history_toolbar.pack(fill='x', padx=5, pady=5)
        
        btn_refresh = ttk.Button(
            history_toolbar,
            text="🔄 刷新",
            command=self.refresh_history
        )
        btn_refresh.pack(side='left', padx=2)
        
        btn_delete = ttk.Button(
            history_toolbar,
            text="🗑️ 删除选中",
            command=self.delete_selected_history
        )
        btn_delete.pack(side='left', padx=2)
        
        btn_clear_all = ttk.Button(
            history_toolbar,
            text="🧹 清空全部",
            command=self.clear_all_history
        )
        btn_clear_all.pack(side='left', padx=2)
        
        # 搜索框
        ttk.Label(history_toolbar, text="🔍 搜索:").pack(side='left', padx=(20, 2))
        self.history_search_var = tk.StringVar()
        self.history_search_entry = ttk.Entry(history_toolbar, textvariable=self.history_search_var, width=20)
        self.history_search_entry.pack(side='left', padx=2)
        self.history_search_entry.bind('<Return>', lambda e: self.search_history())
        
        # 历史记录列表
        history_columns = ('时间', '文件名', '摘要方法', '关键词数', '压缩比')
        self.history_tree = ttk.Treeview(history_tab, columns=history_columns, show='headings', height=15)
        
        # 设置列标题和宽度
        for col in history_columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=150)
        
        self.history_tree.pack(fill='both', expand=True, padx=5, pady=5)
        
        # 绑定双击事件加载历史记录
        self.history_tree.bind('<Double-1>', self.load_selected_history)
        
        # 初始化时加载历史记录
        self.refresh_history()
        
        # 状态栏 - 使用现代样式
        self.status_var = tk.StringVar(value="✅ 就绪")
        status_bar = ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            style='Subtitle.TLabel',
            padding=(10, 5)
        )
        status_bar.pack(fill='x', side=tk.BOTTOM, padx=10, pady=5)
        
        # 进度条 - 使用现代化样式
        self.progress = ttk.Progressbar(
            self.root,
            mode='indeterminate',
            length=200,
            orient=tk.HORIZONTAL
        )
        self.progress.pack(fill='x', side=tk.BOTTOM, padx=10, pady=(0, 5))
    
    def load_sample_text(self):
        """加载示例文本"""
        from main import load_sample_text
        sample = load_sample_text()
        self.text_input.delete('1.0', tk.END)
        self.text_input.insert('1.0', sample)
        self.update_text_stats()
        self.status_var.set("已加载示例文本")
    
    def load_pdf_file(self):
        """加载 PDF 文件"""
        file_path = filedialog.askopenfilename(
            title="选择 PDF 文件",
            filetypes=[("PDF 文件", "*.pdf")]
        )
        
        if file_path:
            try:
                self.status_var.set(f"正在加载 PDF: {os.path.basename(file_path)}...")
                text = self.pdf_extractor.extract(file_path)
                self.text_input.delete('1.0', tk.END)
                self.text_input.insert('1.0', text)
                self.update_text_stats()
                self.status_var.set(f"✓ PDF 加载成功")
                
                # 保存文件名
                self.current_filename = os.path.basename(file_path)
                
                messagebox.showinfo("成功", f"PDF 加载成功！\n页数：{self.pdf_extractor.get_page_count(file_path)}")
            except Exception as e:
                messagebox.showerror("错误", f"PDF 加载失败:\n{str(e)}")
                self.status_var.set("✗ PDF 加载失败")
    
    def load_txt_file(self):
        """加载 TXT 文件"""
        file_path = filedialog.askopenfilename(
            title="选择 TXT 文件",
            filetypes=[("TXT 文件", "*.txt"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                self.status_var.set(f"正在加载 TXT: {os.path.basename(file_path)}...")
                text = TextFileLoader.load_text_file(file_path)
                self.text_input.delete('1.0', tk.END)
                self.text_input.insert('1.0', text)
                self.update_text_stats()
                self.status_var.set(f"✓ TXT 加载成功")
                
                # 保存文件名
                self.current_filename = os.path.basename(file_path)
            except Exception as e:
                messagebox.showerror("错误", f"TXT 加载失败:\n{str(e)}")
                self.status_var.set("✗ TXT 加载失败")
    
    def clear_text(self):
        """清空文本"""
        self.text_input.delete('1.0', tk.END)
        self.text_output.delete('1.0', tk.END)
        self.keyword_output.delete('1.0', tk.END)
        self.comparison_output.delete('1.0', tk.END)
        self.update_text_stats()
        self.status_var.set("已清空")
    
    def update_text_stats(self, event=None):
        """更新文本统计"""
        text = self.text_input.get('1.0', tk.END)
        char_count = len(text) - 1  # 减去最后的换行符
        word_count = len(text.split())
        self.text_stats_var.set(f"字符数：{char_count} | 词数：{word_count}")
    
    def process_thread(self):
        """在新线程中处理，避免界面卡顿"""
        thread = threading.Thread(target=self.process_paper)
        thread.daemon = True
        thread.start()
    
    def process_paper(self):
        """处理论文"""
        try:
            # 获取输入
            text = self.text_input.get('1.0', tk.END).strip()
                
            if not text or len(text) < 50:
                messagebox.showwarning("警告", "请输入有效的论文文本（至少 50 个字符）")
                return
                
            # 获取参数
            summary_method_str = self.summary_method.get()
            keyword_method_str = self.keyword_method.get()
            summary_length = int(self.summary_length.get())
            keyword_count = int(self.keyword_count.get())
            visualize = self.visualize_var.get()
                
            # 映射方法名称（移除表情符号）
            method_map = {
                'TextRank (抽取式) ⭐⭐⭐⭐⭐': 'textrank',
                'TF-IDF (抽取式) ⭐⭐⭐⭐': 'tfidf',
                'BERT (生成式) ⭐⭐⭐': 'bert',
                'T5 (生成式) ⭐⭐': 't5'
            }
            summary_method = method_map.get(summary_method_str, 'textrank')
                
            keyword_map = {
                '混合方法': 'hybrid',
                'TF-IDF': 'tfidf',
                'TextRank': 'textrank'
            }
            keyword_method = keyword_map.get(keyword_method_str, 'hybrid')
                
            # 更新状态
            self.status_var.set(f"正在处理... (方法：{summary_method}, 关键词：{keyword_count}个)")
            self.progress.start()
                
            # 禁用按钮
            for widget in self.root.winfo_children():
                if isinstance(widget, ttk.Button):
                    widget.config(state='disabled')
                
            # 处理论文
            results = self.processor.process_paper(
                text,
                summary_method=summary_method,
                keyword_method=keyword_method,
                num_sentences=summary_length,
                top_k_keywords=keyword_count,
                visualize=visualize
            )
                
            # 保存当前结果
            self.current_results = results
                
            # 显示摘要
            self.text_output.delete('1.0', tk.END)
            self.text_output.insert('1.0', results['summary'])
                
            # 显示关键词
            self.keyword_output.delete('1.0', tk.END)
            keywords_text = "\n".join([f"{word}: {score:.4f}" for word, score in results['keywords']])
            self.keyword_output.insert('1.0', keywords_text)
                
            self.status_var.set("✓ 处理完成！")
            messagebox.showinfo("成功", "论文处理完成！")
                
            # 保存到历史记录
            self.save_to_history(results)
                
        except Exception as e:
            self.status_var.set(f"✗ 错误：{str(e)}")
            messagebox.showerror("错误", f"处理失败:\n{str(e)}")
            import traceback
            traceback.print_exc()
            
        finally:
            self.progress.stop()
            # 启用按钮
            for widget in self.root.winfo_children():
                if isinstance(widget, ttk.Button):
                    widget.config(state='normal')
    
    def generate_comparison_report(self):
        """生成对比报告"""
        try:
            if not self.current_results:
                messagebox.showwarning("警告", "请先处理论文")
                return
            
            # 获取参考数据
            ref_summary = self.reference_summary_text.get('1.0', tk.END).strip()
            ref_keywords_str = self.reference_keywords_entry.get().strip()
            
            if not ref_summary and not ref_keywords_str:
                messagebox.showwarning("警告", "请输入参考摘要或官方关键词")
                return
            
            comparator = ResultComparator()
            
            # 对比摘要
            if ref_summary:
                summary_result = comparator.compare_summaries(
                    self.current_results['summary'],
                    ref_summary
                )
            else:
                summary_result = None
            
            # 对比关键词
            if ref_keywords_str:
                # 支持中英文逗号分隔
                ref_keywords = [k.strip() for k in re.split(r'[,\uff0c]', ref_keywords_str) if k.strip()]
                keyword_result = comparator.compare_keywords(
                    self.current_results['keywords'],
                    ref_keywords
                )
            else:
                keyword_result = None
            
            # 生成报告
            report_lines = []
            report_lines.append("=" * 80)
            report_lines.append("结果对比报告")
            report_lines.append("=" * 80)
            report_lines.append("")
            
            if summary_result:
                report_lines.append("【摘要质量评估】")
                report_lines.append(f"  相似度：{summary_result['similarity']*100:.1f}%")
                report_lines.append(f"  长度比例：{summary_result['length_ratio']:.2f}")
                report_lines.append(f"  质量得分：{summary_result['quality_score']*100:.1f}/100")
                report_lines.append("")
            
            if keyword_result:
                report_lines.append("【关键词质量评估】")
                report_lines.append(f"  精确率：{keyword_result['precision']*100:.1f}%")
                report_lines.append(f"  召回率：{keyword_result['recall']*100:.1f}%")
                report_lines.append(f"  F1 分数：{keyword_result['f1_score']*100:.1f}%")
                report_lines.append(f"  匹配关键词：{', '.join(keyword_result['matched_keywords']) or '无'}")
                
                if keyword_result['missing_keywords']:
                    report_lines.append(f"  缺失关键词：{', '.join(keyword_result['missing_keywords'])}")
                
                if keyword_result['extra_keywords']:
                    report_lines.append(f"  额外关键词：{', '.join(keyword_result['extra_keywords'])}")
                
                report_lines.append("")
            
            report_lines.append("=" * 80)
            
            report_text = "\n".join(report_lines)
            
            # 显示报告
            self.comparison_output.delete('1.0', tk.END)
            self.comparison_output.insert('1.0', report_text)
            
            self.status_var.set("✓ 对比报告已生成")
            messagebox.showinfo("成功", "对比报告已生成！")
            
        except Exception as e:
            self.status_var.set(f"✗ 对比失败：{str(e)}")
            messagebox.showerror("错误", f"对比失败:\n{str(e)}")
    
    def export_to_word(self):
        """导出为 Word 文档"""
        try:
            if not self.current_results:
                messagebox.showwarning("警告", "请先处理论文")
                return
            
            file_path = filedialog.asksaveasfilename(
                title="保存 Word 文档",
                defaultextension=".docx",
                filetypes=[("Word 文档", "*.docx")]
            )
            
            if file_path:
                exporter = ResultExporter()
                exporter.export_to_word(self.current_results, file_path)
                self.status_var.set(f"✓ 已导出：{os.path.basename(file_path)}")
                messagebox.showinfo("成功", f"Word 文档已保存:\n{file_path}")
        
        except Exception as e:
            self.status_var.set(f"✗ 导出失败：{str(e)}")
            messagebox.showerror("错误", f"导出失败:\n{str(e)}")
    
    def export_to_txt(self):
        """导出为 TXT 文件"""
        try:
            if not self.current_results:
                messagebox.showwarning("警告", "请先处理论文")
                return
            
            file_path = filedialog.asksaveasfilename(
                title="保存 TXT 文件",
                defaultextension=".txt",
                filetypes=[("TXT 文件", "*.txt")]
            )
            
            if file_path:
                exporter = ResultExporter()
                exporter.export_to_txt(self.current_results, file_path)
                self.status_var.set(f"✓ 已导出：{os.path.basename(file_path)}")
                messagebox.showinfo("成功", f"TXT 文件已保存:\n{file_path}")
        
        except Exception as e:
            self.status_var.set(f"✗ 导出失败：{str(e)}")
            messagebox.showerror("错误", f"导出失败:\n{str(e)}")
    
    def on_closing(self):
        """窗口关闭时的清理函数"""
        import gc
        import matplotlib.pyplot as plt
        
        try:
            # 1. 关闭所有 matplotlib 图形窗口
            plt.close('all')
            
            # 2. 清理 tkinter 图像引用
            if hasattr(self, 'image_refs'):
                self.image_refs.clear()
            
            # 3. 清理 matplotlib figure 引用
            if hasattr(self, 'figures'):
                for fig in self.figures:
                    try:
                        plt.close(fig)
                    except:
                        pass
                self.figures.clear()
            
            # 4. 强制垃圾回收
            gc.collect()
            
            print("✓ 资源已清理")
        except Exception as e:
            print(f"⚠ 清理资源时出错：{e}")
        
        # 5. 销毁窗口
        self.root.destroy()
    
    # ========== 历史记录管理方法 ==========
    
    def save_to_history(self, results: dict):
        """保存处理结果到历史记录"""
        try:
            # 获取文件名（如果有）
            filename = getattr(self, 'current_filename', '未命名文档')
            
            # 获取当前参数
            summary_method = self.summary_method.get()
            keyword_count = int(self.keyword_count.get())
            
            # 获取原文内容
            original_text = self.text_input.get('1.0', tk.END).strip()
            
            # 计算压缩比
            stats = results.get('stats', {})
            compression_ratio = stats.get('compression_ratio', 0) * 100
            
            # 创建记录
            record = {
                'filename': filename,
                'summary_method': summary_method,
                'keyword_count': keyword_count,
                'compression_ratio': f"{compression_ratio:.1f}%",
                'original_length': stats.get('original_length', 0),
                'summary_length': stats.get('summary_length', 0),
                'original_text': original_text,  # 保存原文
                'summary': results.get('summary', ''),
                'keywords': results.get('keywords', []),
                'results': results  # 保存完整结果
            }
            
            # 添加到历史记录
            self.history_manager.add_record(record)
            
            # 刷新历史记录显示
            self.refresh_history()
            
            print(f"✓ 已保存历史记录")
        except Exception as e:
            print(f"⚠ 保存历史记录失败：{e}")
    
    def refresh_history(self):
        """刷新历史记录列表"""
        try:
            # 清空现有项
            for item in self.history_tree.get_children():
                self.history_tree.delete(item)
            
            # 获取所有历史记录
            records = self.history_manager.get_all_records()
            
            # 添加到列表
            for i, record in enumerate(records):
                self.history_tree.insert('', 'end', 
                    values=(
                        record.get('timestamp', '未知'),
                        record.get('filename', '未知'),
                        record.get('summary_method', '未知'),
                        record.get('keyword_count', 0),
                        record.get('compression_ratio', '0%')
                    ),
                    tags=(i,))  # 使用索引作为标签
            
            print(f"✓ 历史记录已刷新 ({len(records)} 条)")
        except Exception as e:
            print(f"⚠ 刷新历史记录失败：{e}")
    
    def delete_selected_history(self):
        """删除选中的历史记录"""
        try:
            selected = self.history_tree.selection()
            if not selected:
                messagebox.showwarning("警告", "请先选择要删除的记录")
                return
            
            # 获取选中项的索引
            indices = [int(self.history_tree.item(item)['tags'][0]) for item in selected]
            
            # 从后往前删除（避免索引变化）
            for index in sorted(indices, reverse=True):
                self.history_manager.delete_record(index)
            
            # 刷新显示
            self.refresh_history()
            
            messagebox.showinfo("成功", f"已删除 {len(selected)} 条记录")
        except Exception as e:
            messagebox.showerror("错误", f"删除失败：{e}")
    
    def clear_all_history(self):
        """清空所有历史记录"""
        try:
            if messagebox.askyesno("确认", "确定要清空所有历史记录吗？此操作不可恢复！"):
                self.history_manager.clear_history()
                self.refresh_history()
                messagebox.showinfo("成功", "历史记录已清空")
        except Exception as e:
            messagebox.showerror("错误", f"清空失败：{e}")
    
    def search_history(self):
        """搜索历史记录"""
        try:
            keyword = self.history_search_var.get().strip()
            if not keyword:
                self.refresh_history()
                return
            
            # 搜索记录
            records = self.history_manager.search_records(keyword)
            
            # 清空现有项
            for item in self.history_tree.get_children():
                self.history_tree.delete(item)
            
            # 添加搜索结果
            for i, record in enumerate(records):
                self.history_tree.insert('', 'end', 
                    values=(
                        record.get('timestamp', '未知'),
                        record.get('filename', '未知'),
                        record.get('summary_method', '未知'),
                        record.get('keyword_count', 0),
                        record.get('compression_ratio', '0%')
                    ))
            
            messagebox.showinfo("搜索结果", f"找到 {len(records)} 条匹配记录")
        except Exception as e:
            messagebox.showerror("错误", f"搜索失败：{e}")
    
    def load_selected_history(self, event=None):
        """加载选中的历史记录"""
        try:
            selected = self.history_tree.selection()
            if not selected:
                messagebox.showwarning("警告", "请先选择要加载的记录")
                return
            
            # 获取选中项的索引
            item = selected[0]
            index = int(self.history_tree.item(item)['tags'][0])
            
            # 获取记录
            record = self.history_manager.get_record(index)
            if not record:
                messagebox.showerror("错误", "记录不存在")
                return
            
            # 恢复原文到输入框
            original_text = record.get('original_text', '')
            if original_text:
                print(f"\n🔍 [加载历史] 准备加载原文，长度：{len(original_text)} 字符")
                self.text_input.delete('1.0', tk.END)
                self.text_input.insert('1.0', original_text)
                self.update_text_stats()
                # 强制刷新 UI
                self.text_input.update()
                print(f"✓ [加载历史] 原文已加载到输入框")
            else:
                print(f"⚠️ [加载历史] 警告：记录中没有原文内容")
            
            # 加载结果
            results = record.get('results')
            if results:
                self.current_results = results
                
                # 显示摘要
                self.text_output.delete('1.0', tk.END)
                self.text_output.insert('1.0', results.get('summary', ''))
                
                # 显示关键词
                self.keyword_output.delete('1.0', tk.END)
                keywords_text = "\n".join([f"{word}: {score:.4f}" for word, score in results.get('keywords', [])])
                self.keyword_output.insert('1.0', keywords_text)
                
                # 恢复文件名
                filename = record.get('filename', '未命名文档')
                self.current_filename = filename
                
                # 切换到摘要标签页（直接调用父组件的 select 方法）
                # 找到包含历史记录标签页的 notebook
                notebook = self.history_tree.master
                while notebook and not isinstance(notebook, ttk.Notebook):
                    notebook = notebook.master
                
                if notebook:
                    notebook.select(0)  # 切换到第一个标签页（摘要）
                
                # 强制刷新整个窗口
                self.root.update()
                
                print(f"✓ [加载历史] 成功加载记录：{filename}")
                messagebox.showinfo("成功", f"历史记录已加载\n文件：{filename}")
            else:
                messagebox.showerror("错误", "记录数据不完整")
        except Exception as e:
            print(f"✗ [加载历史] 错误：{e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("错误", f"加载失败：{e}")
    
def main():
    """启动 GUI"""
    root = tk.Tk()
    app = AcademicPaperProcessorGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
