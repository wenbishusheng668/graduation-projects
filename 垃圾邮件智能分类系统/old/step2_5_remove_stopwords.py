"""
垃圾邮件分类系统 - Step 2.5: 停用词移除（补充处理）
在 step2_clean_data.py 基础上增加停用词移除功能
"""

import os
import pandas as pd
import re
from collections import Counter

print("=" * 70)
print("Step 2.5: 停用词移除（补充处理）")
print("=" * 70)

# ============================================
# 1. 加载停用词表
# ============================================

def load_stopwords():
    """加载停用词表：自定义 + NLTK + 邮件特定停用词"""
    stopwords_file = "stopwords.txt"
    custom_stopwords = set()
    
    if os.path.exists(stopwords_file):
        with open(stopwords_file, 'r', encoding='utf-8') as f:
            for line in f:
                word = line.strip().lower()
                if word:
                    custom_stopwords.add(word)
        print(f"✓ 从文件加载停用词：{len(custom_stopwords)} 个")
    else:
        print("⚠ 停用词文件不存在")
        return set()
    
    # NLTK 停用词
    nltk_stopwords = set()
    try:
        from nltk.corpus import stopwords
        nltk_stopwords = set(stopwords.words('english'))
        print(f"✓ NLTK 停用词：{len(nltk_stopwords)} 个")
    except:
        print("⚠ NLTK 停用词不可用")
    
    # 邮件特定停用词
    email_stopwords = {
        're', 'fw', 'fwd', 'subject', 'from', 'to', 'cc', 'bcc', 
        'date', 'sent', 'enron', 'ect', 'hou', 'na', 'corp', 'www', 'com',
        'http', 'https', 'org', 'net', 'edu', 'html', 'php', 'de'
    }
    print(f"✓ 邮件特定停用词：{len(email_stopwords)} 个")
    
    # 合并所有停用词
    all_stopwords = custom_stopwords.union(nltk_stopwords).union(email_stopwords)
    print(f"✓ 总停用词数量：{len(all_stopwords)} 个")
    
    return all_stopwords

ALL_STOPWORDS = load_stopwords()

# ============================================
# 2. 定义停用词移除函数
# ============================================

def remove_stopwords_from_text(text, stopwords_set):
    """
    从文本中移除停用词
    保留带撇号的词（如 don't, I'll）
    """
    if not text or pd.isna(text):
        return ""
    
    # 分词（保留带撇号的词）
    tokenizer_pattern = r"\b[a-zA-Z]+(?:'[a-zA-Z]+)?\b"
    tokens = re.findall(tokenizer_pattern, str(text).lower())
    
    # 移除停用词和太短的词
    filtered_tokens = []
    for token in tokens:
        if token not in stopwords_set:
            if len(token) >= 2 or token in ['ok', 'id', 'ip', 'ai']:
                filtered_tokens.append(token)
    
    return ' '.join(filtered_tokens)

# ============================================
# 3. 读取清洗后的数据
# ============================================

print("\n" + "=" * 70)
print("步骤 1: 读取清洗后的数据")
print("=" * 70)

input_file = "data/email_for_modeling.csv"
df = pd.read_csv(input_file, encoding='utf-8')
print(f"✓ 加载数据：{len(df)} 条记录")
print(f"列名：{list(df.columns)}")

# 查看标签分布
print(f"\n标签分布:")
print(df['label'].value_counts())

# ============================================
# 4. 应用停用词移除
# ============================================

print("\n" + "=" * 70)
print("步骤 2: 移除停用词")
print("=" * 70)

print("正在处理 subject_clean...")
df['subject_no_stop'] = df['subject_clean'].apply(
    lambda x: remove_stopwords_from_text(x, ALL_STOPWORDS)
)

print("正在处理 body_clean...")
df['body_no_stop'] = df['body_clean'].apply(
    lambda x: remove_stopwords_from_text(x, ALL_STOPWORDS)
)

# 合并主题和正文
df['processed_text'] = df['subject_no_stop'] + ' ' + df['body_no_stop']
df['processed_text'] = df['processed_text'].apply(lambda x: ' '.join(x.split()))

# 统计信息
before_words = df['body_clean'].str.split().str.len().mean()
after_words = df['body_no_stop'].str.split().str.len().mean()
reduction = (1 - after_words / before_words) * 100 if before_words > 0 else 0

print(f"\n✓ 停用词移除完成:")
print(f"  移除前平均词数：{before_words:.1f}")
print(f"  移除后平均词数：{after_words:.1f}")
print(f"  词汇量减少：{reduction:.1f}%")

# ============================================
# 5. 去重和数据验证
# ============================================

print("\n" + "=" * 70)
print("步骤 3: 去重和数据验证")
print("=" * 70)

original_count = len(df)
print(f"去重前记录数：{original_count}")

# 删除空文本
empty_text = (df['processed_text'].str.strip() == '').sum()
df = df[df['processed_text'].str.strip() != '']
print(f"删除空文本记录：{empty_text} 条")

# 去重
df = df.drop_duplicates(subset='processed_text', keep='first')
duplicates_removed = original_count - empty_text - len(df)
print(f"删除重复记录：{duplicates_removed} 条")
print(f"最终有效记录：{len(df)} 条")

# ============================================
# 6. 保存结果
# ============================================

print("\n" + "=" * 70)
print("步骤 4: 保存处理结果")
print("=" * 70)

# 选择要保存的列
columns_to_save = [
    'label',
    'subject_clean',
    'subject_no_stop',
    'body_clean',
    'body_no_stop',
    'processed_text'
]

existing_columns = [col for col in columns_to_save if col in df.columns]
final_df = df[existing_columns].copy()

os.makedirs("data", exist_ok=True)

# 保存完整特征数据
final_df.to_csv("data/email_features_enhanced.csv", index=False, encoding='utf-8-sig')
print(f"✓ 特征数据已保存到 data/email_features_enhanced.csv")
print(f"  形状：{final_df.shape}")

# 保存建模用的精简数据
modeling_columns = ['label', 'processed_text']
modeling_df = final_df[modeling_columns].copy()
modeling_df.to_csv("data/email_for_modeling_enhanced.csv", index=False, encoding='utf-8-sig')
print(f"✓ 建模数据已保存到 data/email_for_modeling_enhanced.csv")
print(f"  形状：{modeling_df.shape}")

# ============================================
# 7. 生成处理报告
# ============================================

print("\n" + "=" * 70)
print("停用词处理完整报告")
print("=" * 70)

print(f"\n📊 数量变化:")
print(f"  原始记录数：     {original_count:,}")
print(f"  删除空文本：     -{empty_text}")
print(f"  删除重复记录：   -{duplicates_removed}")
print(f"  最终有效记录：   {len(final_df):,}")

print(f"\n🏷️ 标签分布:")
print(final_df['label'].value_counts())

print(f"\n📈 处理效果:")
print(f"  停用词移除率：   {reduction:.1f}%")

print(f"\n💾 输出文件:")
print(f"  完整特征：      data/email_features_enhanced.csv")
print(f"  建模数据：      data/email_for_modeling_enhanced.csv")

print("\n" + "=" * 70)
print("Step 2.5: 停用词移除 - 完成!")
print("=" * 70)

# 打印示例
print("\n示例对比:")
print("-" * 70)
if len(final_df) > 0:
    sample = final_df.iloc[0]
    print(f"原始主题：{sample.get('subject_clean', 'N/A')[:100]}")
    print(f"去停用词后：{sample.get('subject_no_stop', 'N/A')[:100]}")
    print(f"\n原始正文长度：{len(str(sample.get('body_clean', '')))} 字符")
    print(f"去停用词后长度：{len(str(sample.get('body_no_stop', '')))} 字符")

print("\n提示：请运行 step3_train_model.py 进行模型训练")
