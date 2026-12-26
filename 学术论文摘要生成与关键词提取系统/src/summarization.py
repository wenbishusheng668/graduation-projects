"""
摘要生成模块
实现抽取式和生成式两种摘要生成方法
"""

import numpy as np
from typing import List, Tuple
import networkx as nx
from preprocessing import TextPreprocessor


class TextRankSummarizer:
    """基于 TextRank 的抽取式摘要生成器"""
    
    def __init__(self, preprocessor: TextPreprocessor = None):
        """
        初始化 TextRank 摘要器
        :param preprocessor: 文本预处理器
        """
        self.preprocessor = preprocessor or TextPreprocessor()
        self.damping_factor = 0.85  # 阻尼系数
        self.max_iter = 100  # 最大迭代次数
        self.threshold = 1e-6  # 收敛阈值
    
    def _build_similarity_graph(self, sentences: List[str]) -> np.ndarray:
        """
        构建句子相似度图
        :param sentences: 句子列表
        :return: 相似度矩阵
        """
        n = len(sentences)
        similarity_matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    # 计算句子间的词语重叠度
                    words_i = set(self.preprocessor.segment_text(sentences[i]))
                    words_j = set(self.preprocessor.segment_text(sentences[j]))
                    
                    # Jaccard 相似度
                    intersection = len(words_i & words_j)
                    union = len(words_i | words_j)
                    
                    if union > 0:
                        similarity_matrix[i][j] = intersection / union
        
        return similarity_matrix
    
    def _compute_scores(self, similarity_matrix: np.ndarray) -> List[float]:
        """
        使用 PageRank 算法计算句子重要性得分
        :param similarity_matrix: 相似度矩阵
        :return: 句子得分列表
        """
        n = len(similarity_matrix)
        scores = np.ones(n) / n  # 初始化得分
        
        for _ in range(self.max_iter):
            new_scores = np.zeros(n)
            
            for i in range(n):
                for j in range(n):
                    if i != j:
                        # 归一化
                        row_sum = np.sum(similarity_matrix[j])
                        if row_sum > 0:
                            new_scores[i] += (similarity_matrix[j][i] / row_sum) * scores[j]
                
                new_scores[i] = (1 - self.damping_factor) + self.damping_factor * new_scores[i]
            
            # 检查收敛
            if np.sum(np.abs(new_scores - scores)) < self.threshold:
                break
            
            scores = new_scores
        
        return scores.tolist()
    
    def summarize(self, text: str, num_sentences: int = 3) -> Tuple[str, List[Tuple[int, float]]]:
        """
        生成摘要
        :param text: 输入文本
        :param num_sentences: 摘要句子数量
        :return: (摘要文本，句子索引和得分列表)
        """
        # 提取句子
        sentences = self.preprocessor.extract_sentences(text)
        
        if len(sentences) <= num_sentences:
            return text, [(i, 1.0) for i in range(len(sentences))]
        
        # 构建相似度图
        similarity_matrix = self._build_similarity_graph(sentences)
        
        # 计算句子得分
        scores = self._compute_scores(similarity_matrix)
        
        # 选择得分最高的句子
        sentence_scores = list(enumerate(scores))
        sentence_scores.sort(key=lambda x: x[1], reverse=True)
        
        # 取前 num_sentences 个句子，并按原文顺序排列
        top_sentences = sorted(sentence_scores[:num_sentences], key=lambda x: x[0])
        
        # 生成摘要
        summary = ' '.join([sentences[idx] for idx, _ in top_sentences])
        
        return summary, top_sentences


class TFIDFSummarizer:
    """基于 TF-IDF 的抽取式摘要生成器"""
    
    def __init__(self, preprocessor: TextPreprocessor = None):
        """
        初始化 TF-IDF 摘要器
        :param preprocessor: 文本预处理器
        """
        self.preprocessor = preprocessor or TextPreprocessor()
    
    def _compute_tfidf(self, sentences: List[str]) -> Tuple[np.ndarray, dict]:
        """
        计算句子的 TF-IDF 得分
        :param sentences: 句子列表
        :return: (句子得分数组，词频字典)
        """
        # 分句并分词
        sentence_words = [self.preprocessor.segment_text(sent) for sent in sentences]
        
        # 计算文档频率 (DF)
        doc_freq = {}
        for words in sentence_words:
            unique_words = set(words)
            for word in unique_words:
                doc_freq[word] = doc_freq.get(word, 0) + 1
        
        # 计算 TF-IDF
        n_docs = len(sentences)
        sentence_scores = np.zeros(n_docs)
        
        for i, words in enumerate(sentence_words):
            # 计算词频 (TF)
            word_freq = {}
            for word in words:
                word_freq[word] = word_freq.get(word, 0) + 1
            
            # 计算 TF-IDF 得分
            tfidf_score = 0
            for word, freq in word_freq.items():
                tf = freq / len(words) if words else 0
                idf = np.log((n_docs + 1) / (doc_freq.get(word, 0) + 1)) + 1
                tfidf_score += tf * idf
            
            sentence_scores[i] = tfidf_score
        
        return sentence_scores, doc_freq
    
    def summarize(self, text: str, num_sentences: int = 3) -> Tuple[str, List[Tuple[int, float]]]:
        """
        生成摘要
        :param text: 输入文本
        :param num_sentences: 摘要句子数量
        :return: (摘要文本，句子索引和得分列表)
        """
        sentences = self.preprocessor.extract_sentences(text)
        
        if len(sentences) <= num_sentences:
            return text, [(i, 1.0) for i in range(len(sentences))]
        
        # 计算 TF-IDF 得分
        scores, _ = self._compute_tfidf(sentences)
        
        # 选择得分最高的句子
        sentence_scores = list(enumerate(scores))
        sentence_scores.sort(key=lambda x: x[1], reverse=True)
        
        # 取前 num_sentences 个句子，并按原文顺序排列
        top_sentences = sorted(sentence_scores[:num_sentences], key=lambda x: x[0])
        
        # 生成摘要
        summary = ' '.join([sentences[idx] for idx, _ in top_sentences])
        
        return summary, top_sentences


class SummarizerFactory:
    """摘要生成器工厂"""
    
    @staticmethod
    def get_summarizer(method: str = 'textrank', preprocessor: TextPreprocessor = None):
        """
        获取摘要生成器
        :param method: 方法名称 ('textrank' 或 'tfidf')
        :param preprocessor: 预处理器
        :return: 摘要生成器实例
        """
        if method.lower() == 'textrank':
            return TextRankSummarizer(preprocessor)
        elif method.lower() == 'tfidf':
            return TFIDFSummarizer(preprocessor)
        else:
            raise ValueError(f"不支持的摘要生成方法：{method}")


# 测试代码
if __name__ == '__main__':
    sample_text = """
    深度学习是机器学习的一个分支，它通过多层神经网络来学习数据的层次化表示。
    近年来，深度学习在计算机视觉、自然语言处理等领域取得了显著的成果。
    卷积神经网络（CNN）和循环神经网络（RNN）是两种常用的深度学习模型。
    这些模型在图像分类、目标检测、机器翻译等任务中表现出色。
    深度学习的训练需要大量的数据和计算资源，但随着硬件技术的发展，这些问题正在逐步得到解决。
    未来，深度学习有望在更多领域发挥重要作用，推动人工智能技术的进一步发展。
    """
    
    print("=" * 60)
    print("TextRank 摘要生成")
    print("=" * 60)
    
    textrank = TextRankSummarizer()
    summary_tr, scores_tr = textrank.summarize(sample_text, num_sentences=2)
    print(f"\n原文句子数：{len(textrank.preprocessor.extract_sentences(sample_text))}")
    print(f"\n摘要：{summary_tr}")
    print(f"\n句子得分：{scores_tr}")
    
    print("\n" + "=" * 60)
    print("TF-IDF 摘要生成")
    print("=" * 60)
    
    tfidf = TFIDFSummarizer()
    summary_tf, scores_tf = tfidf.summarize(sample_text, num_sentences=2)
    print(f"\n摘要：{summary_tf}")
    print(f"\n句子得分：{scores_tf}")
