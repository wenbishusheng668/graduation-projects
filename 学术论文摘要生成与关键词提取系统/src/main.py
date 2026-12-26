"""
基于自然语言处理的学术论文摘要生成与关键词提取系统

功能模块：
1. 文本预处理：清洗、分词、去停用词
2. 摘要生成：TextRank 和 TF-IDF 两种抽取式方法
3. 关键词提取：TF-IDF、TextRank 和混合方法
4. 结果可视化：词云、柱状图、折线图等

作者：毕业设计系统
日期：2026
"""

import os
import sys
from preprocessing import TextPreprocessor
from summarization import SummarizerFactory, TextRankSummarizer, TFIDFSummarizer
from keyword_extraction import KeywordExtractorFactory, HybridKeywordExtractor
from visualization import ResultVisualizer
from generative_summarizer import BertSummarizer, T5Summarizer


class AcademicPaperProcessor:
    """学术论文处理器"""
    
    def __init__(self, stop_words_file: str = None, font_path: str = None):
        """
        初始化处理器
        :param stop_words_file: 停用词文件路径（默认：../utils/stopwords.txt）
        :param font_path: 中文字体路径
        """
        # 设置默认停用词路径
        if stop_words_file is None:
            # 获取当前文件所在目录的父目录（项目根目录）
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            stop_words_file = os.path.join(project_root, 'utils', 'stopwords.txt')
        
        self.preprocessor = TextPreprocessor(stop_words_file)
        self.visualizer = ResultVisualizer(font_path)
        self.summarizer_factory = SummarizerFactory()
        self.keyword_extractor_factory = KeywordExtractorFactory()
    
    def process_paper(self, text: str, 
                     summary_method: str = 'textrank',
                     keyword_method: str = 'hybrid',
                     num_sentences: int = 3,
                     top_k_keywords: int = 5,
                     visualize: bool = True,
                     viz_output_dir: str = None) -> dict:
        """
        处理学术论文
        :param text: 论文文本
        :param summary_method: 摘要生成方法 ('textrank', 'tfidf', 'bert', 't5')
        :param keyword_method: 关键词提取方法 ('tfidf', 'textrank', 'hybrid')
        :param num_sentences: 摘要句子数量
        :param top_k_keywords: 关键词数量
        :param visualize: 是否可视化
        :param viz_output_dir: 可视化输出目录（默认当前目录）
        :return: 结果字典
        """
        print("\n正在处理论文...\n")
        
        # 1. 文本预处理
        print("=" * 80)
        print("步骤 1: 文本预处理")
        print("=" * 80)
        cleaned_text, segmented_words, filtered_words = self.preprocessor.preprocess(text)
        print(f"✓ 文本清洗完成")
        print(f"✓ 分词完成，共 {len(segmented_words)} 个词")
        print(f"✓ 去除停用词后剩余 {len(filtered_words)} 个词")
        
        # 统计词频
        word_freq = self.preprocessor.get_word_frequencies(filtered_words)
        print(f"✓ 词频统计完成，不重复词语 {len(word_freq)} 个")
        
        # 2. 生成摘要
        print(f"\n{'=' * 80}")
        print(f"步骤 2: 生成摘要 (方法：{summary_method.upper()})")
        print("=" * 80)
        
        # 根据方法选择摘要生成器
        if summary_method.lower() in ['bert', 't5']:
            # 生成式摘要
            if summary_method.lower() == 'bert':
                try:
                    # 自动检测文本语言
                    chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
                    detected_lang = 'zh' if len(text) > 0 and chinese_chars / len(text) > 0.5 else 'en'
                    
                    print(f"检测到输入文本为{'中文' if detected_lang == 'zh' else '英文'}")
                    
                    if detected_lang == 'zh':
                        # 使用多语言摘要模型
                        print("✓ 将使用 PEGASUS (多语言预训练摘要模型)")
                        print("💡 这是 Google 训练的通用摘要模型，支持中文\n")
                        summarizer = BertSummarizer(language='zh')
                    else:
                        print("✓ 英文论文将使用 BART-large-cnn 模型\n")
                        summarizer = BertSummarizer(language='en')
                    
                    # 检查是否加载成功
                    if summarizer.summarizer_pipeline is None:
                        print("BERT 模型加载失败，自动切换到 T5 模型...")
                        summarizer = T5Summarizer()
                except Exception as e:
                    print(f"BERT 模型加载失败：{e}")
                    print("将使用 T5 模型...")
                    summarizer = T5Summarizer()
            else:  # t5
                # 自动检测文本语言并选择合适的 T5 模型
                chinese_chars_t5 = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
                detected_lang_t5 = 'zh' if len(text) > 0 and chinese_chars_t5 / len(text) > 0.5 else 'en'
                
                print(f"检测到输入文本为{'中文' if detected_lang_t5 == 'zh' else '英文'}")
                
                if detected_lang_t5 == 'zh':
                    print("✓ 将使用 T5-Chinese (中文预训练模型)")
                    print("💡 这是 UER 训练的中文 T5 模型")
                    print("⚠️ 提示：如生成效果不佳，会自动降级到 TextRank\n")
                else:
                    print("✓ 将使用 T5-base (英文模型)")
                    print("💡 这是 Google 训练的通用 T5 模型\n")
                
                summarizer = T5Summarizer(language=detected_lang_t5)
            
            # 根据句子数计算合适的长度（避免过短或过长）
            max_length = max(50, num_sentences * 30)  # 最少 50，每句约 30 字
            min_length = max(20, num_sentences * 15)  # 最少 20，每句约 15 字
            summary, confidence = summarizer.summarize(
                text, 
                max_length=max_length, 
                min_length=min_length,
                num_sentences=num_sentences  # ← 添加这个参数
            )
            
            # 如果生成式失败或检测到问题，自动降级到抽取式
            # 只有在明确失败时才降级（返回错误或警告）
            if '[错误]' in summary or '[警告]' in summary:
                print(f"\n⚠ 生成式摘要问题：{summary} (置信度：{confidence:.2f})")
                print("🔄 自动切换到 TextRank 抽取式方法...\n")
                summarizer = self.summarizer_factory.get_summarizer('textrank', self.preprocessor)
                summary, sentence_scores = summarizer.summarize(text, num_sentences)
            else:
                # 生成成功，计算句子得分用于可视化
                sentence_scores = [(i, 1.0) for i in range(num_sentences)]  # 占位
        else:
            # 抽取式摘要
            summarizer = self.summarizer_factory.get_summarizer(summary_method, self.preprocessor)
            summary, sentence_scores = summarizer.summarize(text, num_sentences)
        
        print(f"✓ 摘要生成完成")
        print(f"✓ 原文句子数：{len(self.preprocessor.extract_sentences(text))}")
        print(f"✓ 摘要句子数：{num_sentences}")
        
        # 3. 提取关键词
        print(f"\n{'=' * 80}")
        print(f"步骤 3: 提取关键词 (方法：{keyword_method.upper()})")
        print("=" * 80)
        
        extractor = self.keyword_extractor_factory.get_extractor(keyword_method, self.preprocessor)
        keywords = extractor.extract_keywords(text, top_k_keywords)
        
        print(f"✓ 关键词提取完成")
        print(f"✓ 提取关键词数：{len(keywords)}")
        
        # 4. 显示结果
        print(f"\n{'=' * 80}")
        print("步骤 4: 结果展示")
        print("=" * 80)
        
        self.visualizer.display_summary(text, summary, keywords)
        
        # 5. 可视化
        if visualize:
            print(f"\n{'=' * 80}")
            print("步骤 5: 可视化展示")
            print("=" * 80)
            
            # 词云
            print("\n生成关键词词云...")
            self.visualizer.plot_keyword_cloud(
                keywords, 
                title=f"关键词词云 ({keyword_method.upper()})",
                save_path=os.path.join(viz_output_dir, 'keyword_cloud.png') if viz_output_dir else 'keyword_cloud.png'
            )
            
            # 关键词柱状图
            print("生成关键词得分柱状图...")
            self.visualizer.plot_keyword_scores(
                keywords,
                title=f"关键词得分 ({keyword_method.upper()})",
                save_path=os.path.join(viz_output_dir, 'keyword_scores.png') if viz_output_dir else 'keyword_scores.png'
            )
            
            # 句子得分折线图
            print("生成句子重要性得分图...")
            self.visualizer.plot_sentence_scores(
                sentence_scores,
                title=f"句子重要性得分 ({summary_method.upper()})",
                save_path=os.path.join(viz_output_dir, 'sentence_scores.png') if viz_output_dir else 'sentence_scores.png'
            )
            
            # 词频统计图
            print("生成词频统计图...")
            self.visualizer.plot_word_frequency(
                word_freq,
                top_n=15,
                title="高频词语 TOP",
                save_path=os.path.join(viz_output_dir, 'word_frequency.png') if viz_output_dir else 'word_frequency.png'
            )
            
            print("\n✓ 所有可视化图表已保存")
        
        # 返回结果
        results = {
            'original_text': text,
            'cleaned_text': cleaned_text,
            'summary': summary,
            'sentence_scores': sentence_scores,
            'keywords': keywords,
            'word_freq': word_freq,
            'stats': {
                'original_length': len(text),
                'summary_length': len(summary),
                'compression_ratio': 1 - len(summary) / len(text),
                'total_words': len(segmented_words),
                'filtered_words': len(filtered_words),
                'unique_words': len(word_freq)
            }
        }
        
        return results
    
    def compare_methods(self, text: str, num_sentences: int = 3, 
                       top_k_keywords: int = 5):
        """
        对比不同方法的效果
        :param text: 输入文本
        :param num_sentences: 摘要句子数
        :param top_k_keywords: 关键词数
        """
        print("\n" + "=" * 80)
        print("方法对比实验")
        print("=" * 80)
        
        # 对比摘要生成方法
        print("\n【摘要生成方法对比】")
        print("-" * 80)
        
        textrank = TextRankSummarizer(self.preprocessor)
        tfidf = TFIDFSummarizer(self.preprocessor)
        
        summary_tr, scores_tr = textrank.summarize(text, num_sentences)
        summary_tf, scores_tf = tfidf.summarize(text, num_sentences)
        
        print(f"TextRank 摘要:\n{summary_tr}\n")
        print(f"TF-IDF 摘要:\n{summary_tf}\n")
        
        # 对比关键词提取方法
        print("\n【关键词提取方法对比】")
        print("-" * 80)
        
        tfidf_ext = HybridKeywordExtractor(self.preprocessor).tfidf_extractor
        textrank_ext = HybridKeywordExtractor(self.preprocessor).textrank_extractor
        hybrid_ext = HybridKeywordExtractor(self.preprocessor)
        
        kw_tfidf = tfidf_ext.extract_keywords(text, top_k_keywords)
        kw_tr = textrank_ext.extract_keywords(text, top_k_keywords)
        kw_hybrid = hybrid_ext.extract_keywords(text, top_k_keywords)
        
        print(f"TF-IDF 关键词：{kw_tfidf}")
        print(f"TextRank 关键词：{kw_tr}")
        print(f"混合方法关键词：{kw_hybrid}")
        
        # 可视化对比
        comparison_data = {
            'TF-IDF': kw_tfidf,
            'TextRank': kw_tr,
            '混合方法': kw_hybrid
        }
        
        self.visualizer.plot_comparison(
            comparison_data,
            title='不同关键词提取方法对比',
            save_path='method_comparison.png'
        )
        
        return {
            'summaries': {'textrank': summary_tr, 'tfidf': summary_tf},
            'keywords': {'tfidf': kw_tfidf, 'textrank': kw_tr, 'hybrid': kw_hybrid}
        }


def load_sample_text():
    """加载示例文本"""
    sample_text = """
    深度学习是机器学习的一个分支，它通过多层神经网络来学习数据的层次化表示。
    近年来，深度学习在计算机视觉、自然语言处理等领域取得了显著的成果。
    卷积神经网络（CNN）和循环神经网络（RNN）是两种常用的深度学习模型。
    这些模型在图像分类、目标检测、机器翻译等任务中表现出色。
    
    深度学习的训练需要大量的数据和计算资源，但随着硬件技术的发展，这些问题正在逐步得到解决。
    反向传播算法是深度学习中的核心算法之一，它通过梯度下降法来优化网络参数。
    激活函数如 ReLU、Sigmoid 等在神经网络中起着至关重要的作用。
    
    未来，深度学习有望在更多领域发挥重要作用，推动人工智能技术的进一步发展。
    医学影像分析、自动驾驶、智能语音助手等应用都已经受益于深度学习技术。
    然而，深度学习模型的可解释性仍然是一个亟待解决的问题。
    """
    return sample_text


def main():
    """主函数"""
    print("\n" + "=" * 80)
    print(" " * 20 + "学术论文摘要生成与关键词提取系统")
    print("=" * 80)
    print("\n功能模块:")
    print("  1. 文本预处理（清洗、分词、去停用词）")
    print("  2. 摘要自动生成（TextRank / TF-IDF）")
    print("  3. 关键词精准提取（TF-IDF / TextRank / 混合方法）")
    print("  4. 结果可视化展示（词云、柱状图、折线图等）")
    print("=" * 80)
    
    # 创建处理器
    processor = AcademicPaperProcessor()
    
    # 加载示例文本
    text = load_sample_text()
    
    print("\n【待处理文本】")
    print("-" * 80)
    print(text[:200] + "...")
    print(f"\n文本总长度：{len(text)} 字符")
    print("-" * 80)
    
    # 处理论文（使用默认参数）
    results = processor.process_paper(
        text,
        summary_method='textrank',      # 使用 TextRank 生成摘要
        keyword_method='hybrid',         # 使用混合方法提取关键词
        num_sentences=3,                 # 生成 3 句摘要
        top_k_keywords=5,                # 提取 5 个关键词
        visualize=True                   # 启用可视化
    )
    
    # 方法对比（可选）
    print("\n\n")
    compare = input("是否进行方法对比？(y/n): ").strip().lower()
    if compare == 'y':
        processor.compare_methods(text)
    
    print("\n" + "=" * 80)
    print("处理完成！")
    print("=" * 80)
    print("\n生成的文件:")
    print("  - keyword_cloud.png (关键词词云)")
    print("  - keyword_scores.png (关键词得分柱状图)")
    print("  - sentence_scores.png (句子得分折线图)")
    print("  - word_frequency.png (词频统计图)")
    print("  - method_comparison.png (方法对比图，如果选择对比)")
    print("\n" + "=" * 80)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n发生错误：{e}")
        print("\n请确保已安装所需的依赖库：")
        print("  pip install -r requirements.txt")
        import traceback
        traceback.print_exc()
