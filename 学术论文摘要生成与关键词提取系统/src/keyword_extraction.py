"""
关键词提取模块
实现基于 TF-IDF 和 TextRank 的关键词提取功能
"""

import numpy as np
from typing import List, Tuple, Dict
import networkx as nx
from preprocessing import TextPreprocessor


class TFIDFKeywordExtractor:
    """基于 TF-IDF 的关键词提取器"""
    
    def __init__(self, preprocessor: TextPreprocessor = None):
        """
        初始化 TF-IDF 关键词提取器
        :param preprocessor: 文本预处理器
        """
        self.preprocessor = preprocessor or TextPreprocessor()
    
    def extract_keywords(self, text: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        提取关键词
        :param text: 输入文本
        :param top_k: 返回的关键词数量 (3-10)
        :return: (关键词，得分) 列表
        """
        # 限制 top_k 范围
        top_k = max(3, min(10, top_k))
        
        # 预处理
        _, _, filtered_words = self.preprocessor.preprocess(text)
        
        if not filtered_words:
            return []
        
        # 计算词频 (TF)
        word_freq = self.preprocessor.get_word_frequencies(filtered_words)
        max_freq = max(word_freq.values()) if word_freq else 1
        
        # 计算文档频率 (DF) - 这里将每个句子视为一个文档
        sentences = self.preprocessor.extract_sentences(text)
        doc_freq = {}
        for sentence in sentences:
            _, _, words = self.preprocessor.preprocess(sentence)
            unique_words = set(words)
            for word in unique_words:
                doc_freq[word] = doc_freq.get(word, 0) + 1
        
        # 计算 TF-IDF 得分
        n_docs = len(sentences) if sentences else 1
        word_scores = {}
        
        for word, freq in word_freq.items():
            tf = freq / max_freq  # 归一化 TF
            idf = np.log((n_docs + 1) / (doc_freq.get(word, 0) + 1)) + 1
            word_scores[word] = tf * idf
        
        # 排序并返回 top_k
        sorted_words = sorted(word_scores.items(), key=lambda x: x[1], reverse=True)
        
        # 后处理：优先选择符合论文规范的关键词（3-5 字）
        return self._select_academic_keywords(sorted_words, top_k)
    
    def _select_academic_keywords(self, sorted_words: List[Tuple[str, float]], top_k: int) -> List[Tuple[str, float]]:
        """
        从候选词中选择更符合论文规范的关键词
        优先选择：3-5 字的术语、专业词汇
        :param sorted_words: 按得分排序的词语列表
        :param top_k: 需要选择的数量
        :return: 精选后的关键词列表
        """
        if not sorted_words:
            return []
        
        # 分类：双字词、三字词、四字词、五字及以上
        two_char = [(w, s) for w, s in sorted_words if len(w) == 2]
        three_char = [(w, s) for w, s in sorted_words if len(w) == 3]
        four_char = [(w, s) for w, s in sorted_words if len(w) == 4]
        five_plus_char = [(w, s) for w, s in sorted_words if len(w) >= 5]
        
        result = []
        
        # 1. 首先选择所有四字及以上的高分词（通常是专业术语）
        for word, score in five_plus_char[:2]:  # 最多 2 个
            result.append((word, score))
        
        for word, score in four_char[:2]:  # 最多 2 个
            result.append((word, score))
        
        # 2. 然后选择三字词（通常是重要概念）
        for word, score in three_char[:2]:  # 最多 2 个
            result.append((word, score))
        
        # 3. 如果还不够，补充高分的双字词
        remaining = top_k - len(result)
        if remaining > 0:
            for word, score in two_char[:remaining]:
                result.append((word, score))
        
        # 4. 按得分重新排序
        result.sort(key=lambda x: x[1], reverse=True)
        
        return result[:top_k]


class TextRankKeywordExtractor:
    """基于 TextRank 的关键词提取器"""
    
    def __init__(self, preprocessor: TextPreprocessor = None, window_size: int = 2):
        """
        初始化 TextRank 关键词提取器
        :param preprocessor: 文本预处理器
        :param window_size: 共现窗口大小
        """
        self.preprocessor = preprocessor or TextPreprocessor()
        self.window_size = window_size
        self.damping_factor = 0.85
        self.max_iter = 100
        self.threshold = 1e-6
    
    def _build_cooccurrence_graph(self, words: List[str]) -> Dict[str, Dict[str, float]]:
        """
        构建词语共现图
        :param words: 词语列表
        :return: 邻接字典
        """
        graph = {}
        n = len(words)
        
        for i in range(n):
            word = words[i]
            if word not in graph:
                graph[word] = {}
            
            # 在窗口内建立连接
            for j in range(i + 1, min(i + self.window_size + 1, n)):
                neighbor = words[j]
                if neighbor != word:
                    # 无向图，双向添加权重
                    graph[word][neighbor] = graph[word].get(neighbor, 0) + 1
                    if neighbor not in graph:
                        graph[neighbor] = {}
                    graph[neighbor][word] = graph[neighbor].get(word, 0) + 1
        
        return graph
    
    def _compute_scores(self, graph: Dict[str, Dict[str, float]]) -> Dict[str, float]:
        """
        使用 PageRank 算法计算词语重要性得分
        :param graph: 词语共现图
        :return: 词语得分数典
        """
        words = list(graph.keys())
        n = len(words)
        
        if n == 0:
            return {}
        
        # 初始化得分
        scores = {word: 1.0 for word in words}
        
        for _ in range(self.max_iter):
            new_scores = {}
            
            for word in words:
                # 计算来自邻居的贡献
                contribution = 0
                for neighbor, weight in graph[word].items():
                    # 计算邻居的出度总和
                    out_degree = sum(graph[neighbor].values())
                    if out_degree > 0:
                        contribution += (weight / out_degree) * scores[neighbor]
                
                new_scores[word] = (1 - self.damping_factor) + self.damping_factor * contribution
            
            # 检查收敛
            diff = sum(abs(new_scores[word] - scores[word]) for word in words)
            if diff < self.threshold:
                break
            
            scores = new_scores
        
        return scores
    
    def extract_keywords(self, text: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        提取关键词
        :param text: 输入文本
        :param top_k: 返回的关键词数量 (3-10)
        :return: (关键词，得分) 列表
        """
        # 限制 top_k 范围
        top_k = max(3, min(10, top_k))
        
        # 预处理
        _, _, filtered_words = self.preprocessor.preprocess(text)
        
        if not filtered_words:
            return []
        
        # 构建共现图
        graph = self._build_cooccurrence_graph(filtered_words)
        
        # 计算 TextRank 得分
        scores = self._compute_scores(graph)
        
        # 排序并返回 top_k
        sorted_words = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_words[:top_k]


class HybridKeywordExtractor:
    """混合关键词提取器（结合 TF-IDF 和 TextRank）"""
    
    def __init__(self, preprocessor: TextPreprocessor = None):
        """
        初始化混合关键词提取器
        :param preprocessor: 文本预处理器
        """
        self.preprocessor = preprocessor or TextPreprocessor()
        self.tfidf_extractor = TFIDFKeywordExtractor(preprocessor)
        self.textrank_extractor = TextRankKeywordExtractor(preprocessor)
    
    def extract_keywords(self, text: str, top_k: int = 5, 
                         method: str = 'hybrid',
                         alpha: float = 0.5) -> List[Tuple[str, float]]:
        """
        提取关键词
        :param text: 输入文本
        :param top_k: 返回的关键词数量 (3-10)
        :param method: 方法 ('tfidf', 'textrank', 'hybrid')
        :param alpha: 混合权重 (0=TextRank, 1=TF-IDF)
        :return: (关键词，得分) 列表
        """
        # 限制 top_k 范围
        top_k = max(3, min(10, top_k))
        if method.lower() == 'tfidf':
            return self.tfidf_extractor.extract_keywords(text, top_k)
        elif method.lower() == 'textrank':
            return self.textrank_extractor.extract_keywords(text, top_k)
        elif method.lower() == 'hybrid':
            # 获取两种方法的得分
            tfidf_keywords = dict(self.tfidf_extractor.extract_keywords(text, top_k * 2))
            textrank_keywords = dict(self.textrank_extractor.extract_keywords(text, top_k * 2))
            
            # 合并得分
            all_words = set(tfidf_keywords.keys()) | set(textrank_keywords.keys())
            
            # 归一化并加权
            max_tfidf = max(tfidf_keywords.values()) if tfidf_keywords else 1
            max_textrank = max(textrank_keywords.values()) if textrank_keywords else 1
            
            combined_scores = {}
            for word in all_words:
                tfidf_score = tfidf_keywords.get(word, 0) / max_tfidf
                textrank_score = textrank_keywords.get(word, 0) / max_textrank
                combined_scores[word] = alpha * tfidf_score + (1 - alpha) * textrank_score
            
            # 排序并返回 top_k
            sorted_words = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
            
            return sorted_words[:top_k]
        else:
            raise ValueError(f"不支持的方法：{method}")


class KeywordExtractorFactory:
    """关键词提取器工厂"""
    
    @staticmethod
    def get_extractor(method: str = 'hybrid', preprocessor: TextPreprocessor = None):
        """
        获取关键词提取器
        :param method: 方法名称 ('tfidf', 'textrank', 'hybrid')
        :param preprocessor: 预处理器
        :return: 关键词提取器实例
        """
        if method.lower() == 'hybrid':
            return HybridKeywordExtractor(preprocessor)
        elif method.lower() == 'tfidf':
            return TFIDFKeywordExtractor(preprocessor)
        elif method.lower() == 'textrank':
            return TextRankKeywordExtractor(preprocessor)
        else:
            raise ValueError(f"不支持的提取方法：{method}")


# 测试代码
if __name__ == '__main__':
    sample_text = """
    深度学习是机器学习的一个分支，它通过多层神经网络来学习数据的层次化表示。
    近年来，深度学习在计算机视觉、自然语言处理等领域取得了显著的成果。
    卷积神经网络（CNN）和循环神经网络（RNN）是两种常用的深度学习模型。
    这些模型在图像分类、目标检测、机器翻译等任务中表现出色。
    """
    
    print("=" * 60)
    print("TF-IDF 关键词提取")
    print("=" * 60)
    
    tfidf_extractor = TFIDFKeywordExtractor()
    keywords_tfidf = tfidf_extractor.extract_keywords(sample_text, top_k=5)
    print(f"\n关键词：{keywords_tfidf}")
    
    print("\n" + "=" * 60)
    print("TextRank 关键词提取")
    print("=" * 60)
    
    textrank_extractor = TextRankKeywordExtractor()
    keywords_tr = textrank_extractor.extract_keywords(sample_text, top_k=5)
    print(f"\n关键词：{keywords_tr}")
    
    print("\n" + "=" * 60)
    print("混合方法关键词提取")
    print("=" * 60)
    
    hybrid_extractor = HybridKeywordExtractor()
    keywords_hybrid = hybrid_extractor.extract_keywords(sample_text, top_k=5)
    print(f"\n关键词：{keywords_hybrid}")
