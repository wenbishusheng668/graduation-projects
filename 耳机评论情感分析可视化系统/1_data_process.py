"""
第一步：数据获取与清洗 (Data Preparation)

这是最基础也是最关键的一步，决定了后续模型的效果（Garbage in, garbage out）。

数据来源：天池平台的耳机评论数据（约 1.7 万条）
清洗流程：
  1. 去噪：使用正则表达式剔除特殊符号、表情代码、链接等非文本信息
  2. 去重：删除完全重复的评论记录
  3. 纠错与标准化：处理错别字，统一同义词
工具：Python pandas 库进行数据框操作
"""

import pandas as pd
import re
import warnings

warnings.filterwarnings('ignore')

print("=" * 70)
print("第一步：数据获取与清洗 (Data Preparation)")
print("=" * 70)

# -----------------------------
# 1. 数据加载 (Load Data)
# -----------------------------
print("\n【步骤 1：数据加载】")

# 读取数据，注意：数据文件为逗号分隔的 CSV 格式
# 数据文件位于 data 文件夹中
file_path = 'data/earphone_sentiment.csv'

# 使用逗号分隔符读取数据
df_raw = pd.read_csv(file_path, sep=',', encoding='utf-8', on_bad_lines='skip')

print(f"原始数据形状：{df_raw.shape}")
print(f"列名列表：{list(df_raw.columns)}")
print(f"\n前 3 行原始数据预览:")
print(df_raw[['content_id', 'content']].head(3))
print()


# -----------------------------
# 2. 数据清洗 (Data Cleaning)
# -----------------------------
print("\n【步骤 2：数据清洗】")

# 2.1 去除特殊字符和多余空格 (正则表达式)
def clean_text(text):
    """
    文本清洗函数：去除网址、特殊符号、多余空格
    
    Args:
        text: 原始文本
        
    Returns:
        清洗后的文本
    """
    if pd.isna(text):
        return ""
    # 去除网址、邮箱等
    text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
    # 去除特殊符号，只保留中文、英文、数字和空格
    text = re.sub(r'[^\w\s]', '', text)
    # 去除多余空白字符
    text = re.sub(r'\s+', ' ', text).strip()
    return text


print("正在去除特殊字符和多余空格...")
df_raw['cleaned_content'] = df_raw['content'].apply(clean_text)

# 2.2 去除极短文本 (空值或无效文本)
print("正在去除极短文本...")
df_raw = df_raw[df_raw['cleaned_content'].str.len() > 1]

# 2.3 去重 (去除完全相同的评论内容)
print("正在去重...")
before_dedup = len(df_raw)
df_raw.drop_duplicates(subset=['cleaned_content'], keep='first', inplace=True)
after_dedup = len(df_raw)

print(f"\n清洗结果统计:")
print(f"  - 去重前评论数：{before_dedup}")
print(f"  - 去重后评论数：{after_dedup}")
print(f"  - 去除重复数：{before_dedup - after_dedup} 条")


# -----------------------------
# 3. 结果展示与保存 (Output)
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 3：结果展示与保存】")
print("=" * 70)

# 展示前 5 条评论的清洗效果对比
print(f"\n清洗效果对比（前 5 条）:")
print("-" * 70)
for idx in range(min(5, len(df_raw))):
    original = df_raw.iloc[idx]['content']
    cleaned = df_raw.iloc[idx]['cleaned_content']
    print(f"\n原文：{original}")
    print(f"清洗后：{cleaned}")
    print("-" * 70)

# 保存清洗后的中间结果 (非常重要，方便后续 LDA 和 SVM 直接读取)
output_path = 'Step1_Cleaned_Headphone_Reviews.csv'
df_raw[['content_id', 'content', 'cleaned_content']].to_csv(output_path, index=False,
                                                           encoding='utf-8-sig')

print(f"\n" + "=" * 70)
print("✅ 第一步：数据获取与清洗 完成！")
print("=" * 70)
print(f"\n关键成果:")
print(f"  1. ✓ 加载原始数据：{before_dedup} 条评论")
print(f"  2. ✓ 去除特殊字符和空格")
print(f"  3. ✓ 去除极短文本")
print(f"  4. ✓ 去重处理：去除 {before_dedup - after_dedup} 条重复数据")
print(f"  5. ✓ 最终有效数据：{after_dedup} 条评论")
print(f"\n输出文件:")
print(f"  - {output_path}")
print(f"  - 包含列：content_id, content, cleaned_content")
print(f"\n下一步:")
print(f"  - 运行 2_text_processing.py 进行中文分词与特征提取")
print("=" * 70)