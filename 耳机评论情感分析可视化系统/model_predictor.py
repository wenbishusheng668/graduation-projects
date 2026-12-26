# -*- coding: utf-8 -*-
"""
模型预测模块 - 处理情感预测和 LDA 主题预测
"""

import pickle
import numpy as np
import pandas as pd
from typing import List, Tuple, Dict
import jieba
import joblib
import re

class SentimentPredictor:
    """情感分类预测器（基于 SVM）"""
    
    def __init__(self, model_path='Step4_Best_Model_SVM.pkl', 
                 vectorizer_path='Step4_TFIDF_Vectorizer.pkl'):
        """
        初始化预测器
        
        Args:
            model_path: SVM 模型文件路径
            vectorizer_path: TF-IDF 向量化器路径
        """
        self.model = None
        self.vectorizer = None
        self.stop_words = set()
        self._load_model(model_path, vectorizer_path)
        self._load_stopwords()
    
    def _load_model(self, model_path, vectorizer_path):
        """加载模型和向量化器"""
        try:
            self.model = joblib.load(model_path)
            self.vectorizer = joblib.load(vectorizer_path)
            
            print(f"✓ 模型已加载：{model_path}")
            print(f"✓ 向量化器已加载：{vectorizer_path}")
        except Exception as e:
            print(f"✗ 模型加载失败：{str(e)}")
            raise
    
    def _load_stopwords(self):
        """加载停用词表和自定义词典，与训练时保持一致"""
        # 1. 加载耳机领域自定义词典
        headphone_custom_words = [
            '音质', '降噪', '续航', '佩戴', '佩戴感', '舒适度', '耳罩', '头梁',
            'HiFi', '推力', '推得动', '底噪', '漏音', '听诊器效应',
            '解析力', '声场', '结像', '分离度', '三频', '低频', '中频', '高频',
            '人声', '乐器', '听感', '齿音', '轰头', '闷', '糊', '刺耳',
            '蓝牙', '无线', '有线', '充电仓', '快充', 'AAC', 'SBC', 'LDAC',
            '麦克风', '通话', '风噪', '通透', '环境音', 'APP', '固件', '升级'
        ]
        
        for word in headphone_custom_words:
            jieba.add_word(word)
        
        print(f"✓ 已加载 {len(headphone_custom_words)} 个耳机领域专业词汇到 jieba 词典")
        
        # 2. 加载停用词表
        stopwords_file = 'data/cn_stopwords.txt'
        try:
            with open(stopwords_file, 'r', encoding='utf-8') as f:
                for line in f:
                    word = line.strip()
                    if word:
                        self.stop_words.add(word)
            print(f"✓ 成功从 {stopwords_file} 加载了 {len(self.stop_words)} 个基础停用词")
        except FileNotFoundError:
            print(f"⚠ 未找到停用词文件 {stopwords_file}，使用默认停用词表")
            self.stop_words = {
                '的', '了', '和', '是', '就', '都', '而', '及', '与', '或', '着', '地', '得',
                '在', '上', '下', '里', '中', '从', '由', '向', '对', '对于', '关于',
                '这', '那', '我', '你', '他', '她', '它', '我们', '你们', '他们', '它们'
            }
        
        # 3. 添加耳机领域特定的停用词
        domain_stop_words = [
            '耳机', '这个', '那个', '觉得', '可以', '东西', '什么', '怎么', '这样',
            '那样', '还是', '没有', '其实', '就是', '知道', '大家', '自己',
            '帖子', '回复', '功能', '软件', '版本', '问题', '一下下',
            '音色', '声音'
        ]
        
        for word in domain_stop_words:
            self.stop_words.add(word)
        
        print(f"✓ 额外添加 {len(domain_stop_words)} 个领域停用词")
        print(f"✓ 停用词表总计：{len(self.stop_words)} 个词")
    
    def preprocess_text(self, text: str) -> str:
        """
        文本预处理（分词 + 停用词过滤）
        
        Args:
            text: 原始文本
            
        Returns:
            过滤后的分词结果（空格分隔）
        """
        # 1. 使用 jieba 进行分词
        words = jieba.lcut(text)
        
        # 2. 过滤：去除停用词、单字词、纯数字
        filtered_words = [
            word for word in words
            if word not in self.stop_words      # 不在停用词表中
               and len(word) > 1                # 不是单字
               and not re.match(r'^\d+$', word) # 不是纯数字
        ]
        
        return ' '.join(filtered_words)
    
    def predict(self, texts: List[str]) -> List[str]:
        """
        预测情感标签
        
        Args:
            texts: 文本列表
            
        Returns:
            情感标签列表
        """
        # 文本预处理
        processed_texts = [self.preprocess_text(text) for text in texts]
        
        # TF-IDF 向量化
        X = self.vectorizer.transform(processed_texts)
        
        # 预测
        predictions = self.model.predict(X)
        
        return predictions.tolist()
    
    def predict_with_proba(self, texts: List[str]) -> List[Tuple[str, float]]:
        """
        预测情感标签及置信度
        
        Args:
            texts: 文本列表
            
        Returns:
            (情感标签，置信度) 元组列表
        """
        # 文本预处理
        processed_texts = [self.preprocess_text(text) for text in texts]
        
        # TF-IDF 向量化
        X = self.vectorizer.transform(processed_texts)
        
        # 预测
        predictions = self.model.predict(X)
        
        # 使用决策函数值计算置信度（对于 LinearSVC）
        decision_scores = self.model.decision_function(X)
        
        # 将决策分数转换为置信度（取绝对值最大的作为置信度）
        confidence = np.max(np.abs(decision_scores), axis=1)
        
        # 归一化到 0-1 范围（使用 sigmoid-like 转换）
        # 简单方法：使用 min-max 归一化
        if len(confidence) > 1:
            conf_min = confidence.min()
            conf_max = confidence.max()
            if conf_max - conf_min > 0:
                confidence = (confidence - conf_min) / (conf_max - conf_min) * 0.8 + 0.2
            else:
                confidence = np.ones_like(confidence) * 0.9
        else:
            # 单个样本时，将决策分数映射到 0.5-1.0
            confidence = np.array([min(1.0, max(0.5, abs(confidence[0]) / 10 + 0.5))])
        
        results = list(zip(predictions, confidence))
        return results


class TopicPredictor:
    """LDA 主题分布预测器"""
    
    def __init__(self, model_path='Step3_LDA_Model_K5.model',
                 dictionary_path='Step3_LDA_Dictionary.dict'):
        """
        初始化 LDA 主题预测器
        
        Args:
            model_path: LDA 模型路径
            dictionary_path: 词典路径
        """
        from gensim import corpora
        
        self.model = None
        self.dictionary = None
        self._load_model(model_path, dictionary_path)
    
    def _load_model(self, model_path, dictionary_path):
        """加载 LDA 模型和词典"""
        try:
            from gensim.models import LdaModel
            from gensim import corpora
            import warnings
            warnings.filterwarnings('ignore', category=FutureWarning)
            
            self.model = LdaModel.load(model_path)
            self.dictionary = corpora.Dictionary.load(dictionary_path)
            
            print(f"✓ LDA 模型已加载：{model_path}")
            print(f"✓ 词典已加载：{dictionary_path}")
        except Exception as e:
            print(f"✗ LDA 模型加载失败：{str(e)}")
            raise
    
    def predict(self, texts: List[str]) -> List[Dict]:
        """
        预测文档的主题分布
        
        Args:
            texts: 分词后的文本列表
            
        Returns:
            主题分布列表
        """
        results = []
        
        for text in texts:
            # 分词
            words = text.split()
            
            # 转换为 BoW
            bow = self.dictionary.doc2bow(words)
            
            # 获取主题分布
            topic_dist = self.model.get_document_topics(bow, minimum_probability=0)
            
            # 转换为字典格式
            topic_dict = {topic_id: prob for topic_id, prob in topic_dist}
            results.append(topic_dict)
        
        return results
    
    def get_dominant_topic(self, texts: List[str]) -> List[Tuple[int, str]]:
        """
        获取主导主题
        
        Args:
            texts: 分词后的文本列表
            
        Returns:
            (主题 ID, 主题名称) 元组列表
        """
        # 加载主题名称映射
        topic_names = {
            1: '听感',
            2: '触感',
            3: '硬件',
            4: '综合讨论',
            5: '价格评价'
        }
        
        topic_dists = self.predict(texts)
        results = []
        
        for dist in topic_dists:
            # 找到概率最大的主题
            dominant_topic_id = max(dist, key=dist.get) + 1  # 转为 1-based
            dominant_topic_name = topic_names.get(dominant_topic_id, '未知')
            results.append((dominant_topic_id, dominant_topic_name))
        
        return results
