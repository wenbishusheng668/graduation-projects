"""
文本预处理模块
负责学术论文的清洗、分词、去停用词等操作
"""

import re
import jieba
from typing import List, Tuple


class TextPreprocessor:
    """文本预处理器"""
    
    def __init__(self, stop_words_file: str = None):
        """
        初始化预处理器
        :param stop_words_file: 停用词文件路径
        """
        self.stop_words = set()
        if stop_words_file:
            self.load_stop_words(stop_words_file)
        else:
            # 默认停用词表
            self.stop_words = {
                '的', '了', '在', '是', '我', '有', '和', '就', '不', '人',
                '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去',
                '你', '会', '着', '没有', '看', '好', '自己', '这', '那',
                '个', '但', '为', '什么', '吗', '呢', '而', '及', '等',
                '其', '与', '或', '等', '者', '所', '以', '之', '用',
                'this', 'that', 'the', 'is', 'are', 'was', 'were', 'be',
                'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
                'will', 'would', 'could', 'should', 'may', 'might', 'must',
                'and', 'or', 'but', 'if', 'then', 'else', 'when', 'where',
                'which', 'who', 'whom', 'whose', 'what', 'how', 'why',
                'a', 'an', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
                'by', 'from', 'as', 'into', 'through', 'during', 'before',
                'after', 'above', 'below', 'between', 'under', 'again',
                'further', 'then', 'once', 'here', 'there', 'all', 'each',
                'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
                'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
                'can', 'just', 'now', 'about', 'it', 'its', 'we', 'they',
                'them', 'their', 'he', 'she', 'him', 'her', 'his', 'hers'
            }
    
    def load_stop_words(self, file_path: str):
        """加载停用词文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    self.stop_words.add(line.strip())
            print(f"已加载 {len(self.stop_words)} 个停用词")
        except Exception as e:
            print(f"加载停用词文件失败：{e}")
    
    def clean_text(self, text: str) -> str:
        """
        清洗文本，去除特殊字符、多余空格等
        :param text: 原始文本
        :return: 清洗后的文本
        """
        # 去除 URL
        text = re.sub(r'http[s]?://\S+', '', text)
        # 去除邮箱
        text = re.sub(r'\S+@\S+', '', text)
        # 去除数字（保留百分比等）
        text = re.sub(r'\b\d+\b', '', text)
        # 去除特殊字符和标点符号
        text = re.sub(r'[^\w\s\u4e00-\u9fa5]', ' ', text)
        # 去除多余空格
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def segment_text(self, text: str, mode: str = 'accurate') -> List[str]:
        """
        中文分词
        :param text: 文本
        :param mode: 分词模式 (accurate/Full/search_engine)
        :return: 分词后的列表
        """
        if mode == 'accurate':
            words = jieba.lcut(text)
        elif mode == 'full':
            words = jieba.lcut(text, cut_all=True)
        elif mode == 'search_engine':
            words = jieba.lcut_for_search(text)
        else:
            words = jieba.lcut(text)
        
        return words
    
    def remove_stop_words(self, words: List[str]) -> List[str]:
        """
        去除停用词
        :param words: 分词后的列表
        :return: 过滤后的列表
        """
        return [word for word in words if word and 
                word.lower() not in self.stop_words and 
                len(word.strip()) > 1]
    
    def preprocess(self, text: str, need_clean: bool = True, 
                   seg_mode: str = 'accurate') -> Tuple[str, List[str], List[str]]:
        """
        完整的预处理流程
        :param text: 原始文本
        :param need_clean: 是否需要清洗
        :param seg_mode: 分词模式
        :return: (清洗后文本，分词结果，去停用词后结果)
        """
        # 清洗
        if need_clean:
            cleaned_text = self.clean_text(text)
        else:
            cleaned_text = text
        
        # 分词
        segmented_words = self.segment_text(cleaned_text, seg_mode)
        
        # 去停用词
        filtered_words = self.remove_stop_words(segmented_words)
        
        return cleaned_text, segmented_words, filtered_words
    
    def get_word_frequencies(self, words: List[str]) -> dict:
        """
        统计词频
        :param words: 词语列表
        :return: 词频字典
        """
        freq_dict = {}
        for word in words:
            freq_dict[word] = freq_dict.get(word, 0) + 1
        return freq_dict
    
    def extract_sentences(self, text: str) -> List[str]:
        """
        提取句子列表
        :param text: 文本
        :return: 句子列表
        """
        # 按中文句号、问号、感叹号分割
        sentences = re.split(r'[.!?！？。]\s*', text)
        # 去除空句子
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences


# 测试代码
if __name__ == '__main__':
    # 示例文本
    sample_text = """
    深度学习是机器学习的一个分支，它通过多层神经网络来学习数据的层次化表示。
    近年来，深度学习在计算机视觉、自然语言处理等领域取得了显著的成果。
    卷积神经网络（CNN）和循环神经网络（RNN）是两种常用的深度学习模型。
    这些模型在图像分类、目标检测、机器翻译等任务中表现出色。
    """
    
    preprocessor = TextPreprocessor()
    cleaned, segmented, filtered = preprocessor.preprocess(sample_text)
    
    print("=" * 60)
    print("文本预处理示例")
    print("=" * 60)
    print(f"\n原始文本：{sample_text}")
    print(f"\n清洗后：{cleaned}")
    print(f"\n分词结果：{'/'.join(segmented)}")
    print(f"\n去停用词后：{'/'.join(filtered)}")
    print(f"\n词频统计：{preprocessor.get_word_frequencies(filtered)}")
    print(f"\n句子列表：{preprocessor.extract_sentences(sample_text)}")
