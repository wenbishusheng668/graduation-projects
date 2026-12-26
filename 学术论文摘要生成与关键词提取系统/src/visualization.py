"""
可视化模块
实现摘要和关键词提取结果的可视化展示
"""

import matplotlib.pyplot as plt
from wordcloud import WordCloud
import numpy as np
from typing import List, Tuple, Dict
import matplotlib
# 使用 Agg 后端（非交互式，适合 Web/服务器环境，避免 tkinter 冲突）
matplotlib.use('Agg')


class ResultVisualizer:
    """结果可视化器"""
    
    def __init__(self, font_path: str = None):
        """
        初始化可视化器
        :param font_path: 中文字体路径（如 SimHei.ttf）
        """
        self.font_path = font_path
        self._setup_chinese_font()
    
    def _setup_chinese_font(self):
        """设置中文字体"""
        # 尝试常见的中文字体路径
        common_fonts = [
            'SimHei',  # 黑体
            'Microsoft YaHei',  # 微软雅黑
            'SimSun',  # 宋体
            'KaiTi',  # 楷体
        ]
        
        font_found = False
        for font in common_fonts:
            try:
                plt.rcParams['font.sans-serif'] = [font]
                plt.rcParams['axes.unicode_minus'] = False
                font_found = True
                break
            except:
                continue
        
        if not font_found:
            # 如果找不到中文字体，使用默认字体
            plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'DejaVu Sans']
            plt.rcParams['axes.unicode_minus'] = False
    
    def plot_keyword_cloud(self, keywords: List[Tuple[str, float]], 
                           title: str = "关键词词云", 
                           save_path: str = None):
        """
        生成关键词词云
        :param keywords: (关键词，得分) 列表
        :param title: 标题
        :param save_path: 保存路径
        """
        try:
            # 创建词云字典
            word_dict = {word: score for word, score in keywords}
            
            # 生成词云
            wc = WordCloud(
                font_path=self.font_path or 'C:/Windows/Fonts/simhei.ttf',
                width=800,
                height=600,
                background_color='white',
                max_words=50,
                colormap='viridis'
            ).generate_from_frequencies(word_dict)
            
            # 显示
            plt.figure(figsize=(10, 8))
            plt.imshow(wc, interpolation='bilinear')
            plt.axis('off')
            plt.title(title, fontsize=16, pad=20)
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                print(f"词云已保存到：{save_path}")
            
            # 强制清理图形资源
            plt.close('all')
        except Exception as e:
            print(f"⚠ 词云生成失败：{e}")
            if save_path:
                print(f"💡 建议：检查字体文件是否存在 - {self.font_path}")
    
    def plot_keyword_scores(self, keywords: List[Tuple[str, float]], 
                            title: str = "关键词得分",
                            save_path: str = None):
        """
        绘制关键词得分柱状图
        :param keywords: (关键词，得分) 列表
        :param title: 标题
        :param save_path: 保存路径
        """
        try:
            words = [word for word, _ in keywords]
            scores = [score for _, score in keywords]
            
            plt.figure(figsize=(12, 6))
            bars = plt.bar(range(len(words)), scores, color=plt.cm.viridis(np.linspace(0, 1, len(words))))
            
            # 设置 x 轴标签
            plt.xticks(range(len(words)), words, rotation=45, ha='right')
            plt.xlabel('关键词', fontsize=12)
            plt.ylabel('得分', fontsize=12)
            plt.title(title, fontsize=14, pad=15)
            
            # 在柱子上方添加得分值
            for bar, score in zip(bars, scores):
                plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01, 
                        f'{score:.3f}', ha='center', va='bottom', fontsize=9)
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                print(f"柱状图已保存到：{save_path}")
            
            # 强制清理图形资源
            plt.close('all')
        except Exception as e:
            print(f"⚠ 柱状图生成失败：{e}")
    
    def plot_sentence_scores(self, sentence_scores: List[Tuple[int, float]], 
                             title: str = "句子重要性得分",
                             save_path: str = None):
        """
        绘制句子得分折线图
        :param sentence_scores: (句子索引，得分) 列表
        :param title: 标题
        :param save_path: 保存路径
        """
        try:
            indices = [idx for idx, _ in sorted(sentence_scores, key=lambda x: x[0])]
            scores = [score for _, score in sorted(sentence_scores, key=lambda x: x[0])]
            
            plt.figure(figsize=(12, 6))
            plt.plot(indices, scores, marker='o', linewidth=2, markersize=8, color='#2E86AB')
            plt.fill_between(indices, scores, alpha=0.3, color='#2E86AB')
            
            plt.xlabel('句子索引', fontsize=12)
            plt.ylabel('重要性得分', fontsize=12)
            plt.title(title, fontsize=14, pad=15)
            plt.grid(True, alpha=0.3)
            
            # 在每个点旁边标注得分
            for idx, score in zip(indices, scores):
                plt.annotate(f'{score:.3f}', xy=(idx, score), 
                            textcoords="offset points", xytext=(0, 10),
                            ha='center', fontsize=9)
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                print(f"折线图已保存到：{save_path}")
            
            # 强制清理图形资源
            plt.close('all')
        except Exception as e:
            print(f"⚠ 折线图生成失败：{e}")
    
    def plot_comparison(self, results_dict: Dict[str, List[Tuple[str, float]]], 
                       title: str = "不同方法对比",
                       save_path: str = None):
        """
        对比不同方法的关键词提取结果
        :param results_dict: {方法名：[(关键词，得分), ...]}
        :param title: 标题
        :param save_path: 保存路径
        """
        try:
            fig, axes = plt.subplots(1, len(results_dict), figsize=(6 * len(results_dict), 6))
            
            if len(results_dict) == 1:
                axes = [axes]
            
            colors = plt.cm.viridis(np.linspace(0, 1, len(results_dict)))
            
            for idx, (method, keywords) in enumerate(results_dict.items()):
                words = [word for word, _ in keywords]
                scores = [score for _, score in keywords]
                
                ax = axes[idx]
                bars = ax.bar(range(len(words)), scores, color=colors[idx])
                ax.set_xticks(range(len(words)))
                ax.set_xticklabels(words, rotation=45, ha='right')
                ax.set_xlabel('关键词', fontsize=11)
                ax.set_ylabel('得分', fontsize=11)
                ax.set_title(method, fontsize=13, pad=12)
                
                # 添加得分值
                for bar, score in zip(bars, scores):
                    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
                           f'{score:.3f}', ha='center', va='bottom', fontsize=8)
            
            plt.suptitle(title, fontsize=15, y=1.02)
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                print(f"对比图已保存到：{save_path}")
            
            # 强制清理图形资源
            plt.close('all')
        except Exception as e:
            print(f"⚠ 对比图生成失败：{e}")
    
    def plot_word_frequency(self, word_freq: Dict[str, int], 
                           top_n: int = 10,
                           title: str = "词频统计 TOP",
                           save_path: str = None):
        """
        绘制词频统计图
        :param word_freq: {词语：频率} 字典
        :param top_n: 显示前 N 个词
        :param title: 标题
        :param save_path: 保存路径
        """
        try:
            # 排序取 top_n
            sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:top_n]
            
            words = [word for word, _ in sorted_words]
            freqs = [freq for _, freq in sorted_words]
            
            plt.figure(figsize=(12, 6))
            bars = plt.bar(range(len(words)), freqs, color=plt.cm.plasma(np.linspace(0, 1, len(words))))
            
            plt.xticks(range(len(words)), words, rotation=45, ha='right')
            plt.xlabel('词语', fontsize=12)
            plt.ylabel('出现频次', fontsize=12)
            plt.title(f"{title} {top_n}", fontsize=14, pad=15)
            
            # 添加频次值
            for bar, freq in zip(bars, freqs):
                plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                        str(freq), ha='center', va='bottom', fontsize=9)
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                print(f"词频图已保存到：{save_path}")
            
            # 强制清理图形资源
            plt.close('all')
        except Exception as e:
            print(f"⚠ 词频图生成失败：{e}")
    
    def display_summary(self, original_text: str, summary: str, 
                       keywords: List[Tuple[str, float]] = None):
        """
        美观地显示摘要结果
        :param original_text: 原文
        :param summary: 摘要
        :param keywords: 关键词列表
        """
        print("\n" + "=" * 80)
        print("摘要生成结果")
        print("=" * 80)
        
        print(f"\n【原文长度】{len(original_text)} 字符")
        print(f"\n【摘要内容】")
        print("-" * 80)
        print(summary)
        print("-" * 80)
        
        print(f"\n【压缩比】{(1 - len(summary)/len(original_text)) * 100:.1f}%")
        
        if keywords:
            print(f"\n【关键词】")
            keyword_str = " | ".join([f"{word}({score:.3f})" for word, score in keywords])
            print(keyword_str)
        
        print("=" * 80)


# 测试代码
if __name__ == '__main__':
    # 示例数据
    sample_keywords = [
        ('深度学习', 0.95),
        ('神经网络', 0.87),
        ('机器学习', 0.82),
        ('计算机视觉', 0.76),
        ('自然语言处理', 0.71)
    ]
    
    sample_sentence_scores = [
        (0, 0.85),
        (1, 0.92),
        (2, 0.78),
        (3, 0.88),
        (4, 0.65),
        (5, 0.73)
    ]
    
    visualizer = ResultVisualizer()
    
    print("=" * 60)
    print("可视化测试")
    print("=" * 60)
    
    # 测试词云
    print("\n1. 生成词云...")
    visualizer.plot_keyword_cloud(sample_keywords, "关键词词云示例")
    
    # 测试柱状图
    print("\n2. 生成柱状图...")
    visualizer.plot_keyword_scores(sample_keywords, "关键词得分示例")
    
    # 测试折线图
    print("\n3. 生成折线图...")
    visualizer.plot_sentence_scores(sample_sentence_scores, "句子得分示例")
    
    # 测试对比图
    print("\n4. 生成对比图...")
    comparison_data = {
        'TF-IDF': sample_keywords[:3],
        'TextRank': sample_keywords[2:],
        '混合方法': sample_keywords
    }
    visualizer.plot_comparison(comparison_data, "不同方法对比")
    
    print("\n所有可视化完成！")
