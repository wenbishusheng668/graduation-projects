"""
第二步：中文分词与特征提取 (Text Processing)

电商评论是典型的非结构化短文本，需要转化为计算机能理解的数字向量。

功能模块：
  1. 加载第一步清洗后的数据
  2. 使用 jieba 进行中文分词（包含自定义词典）
  3. 停用词过滤
  4. 使用 TF-IDF 算法将文本转化为特征矩阵
"""

import pandas as pd
import jieba
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
import warnings
import os

warnings.filterwarnings('ignore')

print("=" * 70)
print("第二步：中文分词与特征提取 (Text Processing)")
print("=" * 70)

# -----------------------------
# 1. 加载第一步清洗后的数据
# -----------------------------
print("\n【步骤 1：加载清洗后的数据】")

# 检查是否存在清洗后的数据文件
if os.path.exists('Step1_Cleaned_Headphone_Reviews.csv'):
    df = pd.read_csv('Step1_Cleaned_Headphone_Reviews.csv', encoding='utf-8-sig')
    print(f"✓ 成功加载清洗后的数据：{df.shape}")
    print(f"  列名：{list(df.columns)}")
else:
    # 如果不存在，从原始数据开始处理
    print("⚠ 未找到清洗后的数据，从原始数据开始处理...")
    file_path = 'data/earphone_sentiment.csv'
    df_raw = pd.read_csv(file_path, sep=',', encoding='utf-8', on_bad_lines='skip')
    
    # 简单清洗
    def clean_text(text):
        if pd.isna(text):
            return ""
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]', '', text)
        text = re.sub(r'[^\w\s]', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    df_raw['cleaned_content'] = df_raw['content'].apply(clean_text)
    df_raw = df_raw[df_raw['cleaned_content'].str.len() > 1]
    df_raw.drop_duplicates(subset=['cleaned_content'], keep='first', inplace=True)
    df = df_raw[['content_id', 'content', 'cleaned_content']]
    print(f"✓ 原始数据清洗完成：{df.shape}")

print(f"\n前 3 条数据预览:")
for idx in range(3):
    print(f"{idx+1}. {df.iloc[idx]['cleaned_content'][:50]}...")


# -----------------------------
# 2. 加载自定义词典与停用词
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 2：加载自定义词典与停用词】")
print("=" * 70)

# 2.1 耳机领域自定义词典
headphone_custom_words = [
    '音质', '降噪', '续航', '佩戴', '佩戴感', '舒适度', '耳罩', '头梁',
    'HiFi', '推力', '推得动', '底噪', '漏音', '听诊器效应',
    '解析力', '声场', '结像', '分离度', '三频', '低频', '中频', '高频',
    '人声', '乐器', '听感', '齿音', '轰头', '闷', '糊', '刺耳',
    '蓝牙', '无线', '有线', '充电仓', '快充', 'AAC', 'SBC', 'LDAC',
    '麦克风', '通话', '风噪', '通透', '环境音', 'APP', '固件', '升级'
]

# 将自定义词加入 jieba
for word in headphone_custom_words:
    jieba.add_word(word)

print(f"\n✓ 已加载 {len(headphone_custom_words)} 个耳机领域专业词汇到 jieba 词典")
print(f"  示例：{headphone_custom_words[:5]}")

# 2.2 加载中文停用词表
stopwords_file = 'data/cn_stopwords.txt'
stop_words = set()

try:
    with open(stopwords_file, 'r', encoding='utf-8') as f:
        for line in f:
            word = line.strip()
            if word:
                stop_words.add(word)
    print(f"\n✓ 成功从 {stopwords_file} 加载了 {len(stop_words)} 个基础停用词")
except FileNotFoundError:
    print(f"\n⚠ 警告：未找到停用词文件 {stopwords_file}，使用默认停用词表")
    stop_words = {
        '的', '了', '和', '是', '就', '都', '而', '及', '与', '或', '着', '地', '得',
        '在', '上', '下', '里', '中', '从', '由', '向', '对', '对于', '关于',
        '这', '那', '我', '你', '他', '她', '它', '我们', '你们', '他们', '它们'
    }

# 添加耳机领域特定的停用词
domain_stop_words = [
    '耳机', '这个', '那个', '觉得', '可以', '东西', '什么', '怎么', '这样',
    '那样', '还是', '没有', '其实', '就是', '知道', '大家', '自己',
    '帖子', '回复', '功能', '软件', '版本', '问题', '一下下',
    '音色', '声音'
]

for word in domain_stop_words:
    stop_words.add(word)

print(f"✓ 额外添加 {len(domain_stop_words)} 个领域停用词")
print(f"✓ 停用词表总计：{len(stop_words)} 个词")


# -----------------------------
# 3. 中文分词与停用词过滤
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 3：中文分词与停用词过滤】")
print("=" * 70)

def tokenize_and_filter(text):
    """
    分词并过滤停用词、单字词、纯数字
    
    Args:
        text: 输入文本
        
    Returns:
        过滤后的词语列表
    """
    # 1. 使用 jieba 进行分词
    words = jieba.lcut(text)
    
    # 2. 过滤：去除停用词、单字词、纯数字
    filtered_words = [
        word for word in words
        if word not in stop_words      # 不在停用词表中
           and len(word) > 1           # 不是单字
           and not re.match(r'^\d+$', word)  # 不是纯数字
    ]
    
    return filtered_words


# 应用分词处理
print("\n正在对全部评论进行分词...")
df['segmented'] = df['cleaned_content'].apply(tokenize_and_filter)

# 将分词结果转化为字符串（用于 TF-IDF 输入）
df['segmented_str'] = df['segmented'].apply(lambda x: ' '.join(x))

print(f"✓ 分词完成！")
print(f"\n分词效果示例（前 3 条）:")
for idx in range(3):
    original = df.iloc[idx]['cleaned_content']
    segmented = df.iloc[idx]['segmented']
    print(f"\n原文：{original}")
    print(f"分词：{' / '.join(segmented)}")


# -----------------------------
# 4. TF-IDF 特征提取
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 4：TF-IDF 特征提取】")
print("=" * 70)

print("\n正在构建 TF-IDF 特征矩阵...")
print("参数设置:")
print("  - max_features=5000: 选取 TF-IDF 值最高的 5000 个词")
print("  - min_df=2: 忽略出现在少于 2 个文档中的词")
print("  - max_df=0.8: 过滤掉出现在 80% 以上文档中的高频词")

# 初始化 TF-IDF 向量化器
vectorizer = TfidfVectorizer(
    max_features=5000,  # 选取 TF-IDF 值最高的 5000 个词
    min_df=2,           # 词至少出现在 2 个文档中
    max_df=0.8          # 过滤掉出现在 80% 以上文档中的高频词
)

# 拟合并转换数据
tfidf_matrix = vectorizer.fit_transform(df['segmented_str'])

# 获取特征词名称（即词汇表）
feature_names = vectorizer.get_feature_names_out()

print(f"\n✓ TF-IDF 特征矩阵生成成功！")
print(f"\n矩阵信息:")
print(f"  - 形状：{tfidf_matrix.shape}")
print(f"  - 评论数（样本数）：{tfidf_matrix.shape[0]}")
print(f"  - 特征词数（维度）：{tfidf_matrix.shape[1]}")
print(f"  - 稀疏性：{(1 - tfidf_matrix.nnz / (tfidf_matrix.shape[0] * tfidf_matrix.shape[1])) * 100:.2f}% 零元素")


# -----------------------------
# 5. 特征分析
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 5：特征词分析】")
print("=" * 70)

# 计算每个词的平均 TF-IDF 权重
tfidf_array = tfidf_matrix.toarray()
mean_tfidf = tfidf_array.mean(axis=0)

# 获取 Top 20 重要特征词
top_20_indices = mean_tfidf.argsort()[-20:][::-1]
top_20_words = feature_names[top_20_indices]
top_20_weights = mean_tfidf[top_20_indices]

print(f"\nTop 20 重要特征词（按平均 TF-IDF 权重排序）:")
print("-" * 70)
for i, (word, weight) in enumerate(zip(top_20_words, top_20_weights), 1):
    print(f"{i:2d}. {word:10s} - 权重：{weight:.6f}")


# -----------------------------
# 6. 保存结果
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 6：保存结果】")
print("=" * 70)

# 保存包含分词结果的数据
output_path = 'Step2_Tokenized_Headphone_Reviews.csv'
df[['content_id', 'content', 'cleaned_content', 'segmented', 'segmented_str']].to_csv(
    output_path, 
    index=False, 
    encoding='utf-8-sig'
)

print(f"\n✓ 分词后的数据已保存至：{output_path}")

# 保存 TF-IDF 特征矩阵（可选，文件可能较大）
save_tfidf = input("\n是否保存 TF-IDF 特征矩阵到文件？(y/n): ").strip().lower()
if save_tfidf == 'y':
    tfidf_output_path = 'Step2_TFIDF_Matrix.npy'
    np.save(tfidf_output_path, tfidf_matrix.toarray())
    
    # 保存特征词名称
    vocab_output_path = 'Step2_TFIDF_Vocabulary.npy'
    np.save(vocab_output_path, feature_names)
    
    print(f"✓ TF-IDF 矩阵已保存至：{tfidf_output_path}")
    print(f"✓ 词汇表已保存至：{vocab_output_path}")


# -----------------------------
# 总结
# -----------------------------
print("\n" + "=" * 70)
print("✅ 第二步：中文分词与特征提取 完成！")
print("=" * 70)
print(f"\n关键成果:")
print(f"  1. ✓ 完成了 {len(df)} 条评论的分词处理")
print(f"  2. ✓ 构建了包含 {len(stop_words)} 个词的停用词表")
print(f"  3. ✓ 生成了 {tfidf_matrix.shape[1]} 维的 TF-IDF 特征矩阵")
print(f"  4. ✓ 识别出 Top 20 重要特征词")
print(f"\n下一步:")
print(f"  - 可以直接使用 tfidf_matrix 进行 LDA 主题建模")
print(f"  - 或者结合情感标签进行情感分类模型训练")
print("=" * 70)
