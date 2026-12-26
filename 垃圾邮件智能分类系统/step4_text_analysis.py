"""
垃圾邮件分类系统 - Step 4: 文本特征分析
基于已处理的文本数据进行词频统计和可视化
"""

import pandas as pd
import numpy as np
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

print("=" * 70)
print("Step 4: 文本特征分析")
print("=" * 70)

# ============================================
# 1. 读取增强数据
# ============================================

print("\n步骤 1: 读取增强数据")
print("-" * 70)

data_file = "data/email_features_enhanced.csv"

if not os.path.exists(data_file):
    print(f"❌ 数据文件不存在：{data_file}")
    exit(1)

df = pd.read_csv(data_file, encoding='utf-8-sig')
print(f"✓ 加载数据：{len(df)} 条记录")
print(f"列名：{list(df.columns)}")

# 查看标签分布
print(f"\n标签分布:")
print(df['label'].value_counts())

# ============================================
# 2. 词频统计分析
# ============================================

print("\n" + "=" * 70)
print("步骤 2: 词频统计分析")
print("=" * 70)

def extract_words(text):
    """从文本中提取单词"""
    if pd.isna(text) or text == '':
        return []
    return str(text).split()

# 分别统计垃圾邮件和正常邮件的词频
spam_words = []
ham_words = []

for idx, row in df.iterrows():
    words = extract_words(row['processed_text'])
    if row['label'] == 1:
        spam_words.extend(words)
    else:
        ham_words.extend(words)

spam_freq = Counter(spam_words)
ham_freq = Counter(ham_words)

print(f"\n词频统计完成:")
print(f"  垃圾邮件总词数：{len(spam_words):,}, 唯一词：{len(spam_freq):,}")
print(f"  非垃圾邮件总词数：{len(ham_words):,}, 唯一词：{len(ham_freq):,}")

# Top 20 高频词
spam_top20 = spam_freq.most_common(20)
ham_top20 = ham_freq.most_common(20)

print(f"\n垃圾邮件 Top 5 高频词:")
for word, count in spam_top20[:5]:
    print(f"  {word:15s}: {count:6,} 次")

print(f"\n非垃圾邮件 Top 5 高频词:")
for word, count in ham_top20[:5]:
    print(f"  {word:15s}: {count:6,} 次")

# ============================================
# 3. 可视化：词频对比条形图
# ============================================

print("\n" + "=" * 70)
print("步骤 3: 生成词频对比图")
print("=" * 70)

fig, axes = plt.subplots(1, 2, figsize=(16, 10))

# 垃圾邮件词频
spam_words_list = [item[0] for item in spam_top20]
spam_counts_list = [item[1] for item in spam_top20]
axes[0].barh(range(len(spam_words_list)), spam_counts_list, color='#e74c3c', alpha=0.8)
axes[0].set_yticks(range(len(spam_words_list)))
axes[0].set_yticklabels(spam_words_list, fontsize=11)
axes[0].invert_yaxis()
axes[0].set_xlabel('Frequency', fontsize=12)
axes[0].set_title('Spam: Top 20 Word Frequency', fontsize=14, fontweight='bold')
for i, v in enumerate(spam_counts_list):
    axes[0].text(v + max(spam_counts_list)*0.01, i, str(v), va='center', fontsize=10)

# 非垃圾邮件词频
ham_words_list = [item[0] for item in ham_top20]
ham_counts_list = [item[1] for item in ham_top20]
axes[1].barh(range(len(ham_words_list)), ham_counts_list, color='#2ecc71', alpha=0.8)
axes[1].set_yticks(range(len(ham_words_list)))
axes[1].set_yticklabels(ham_words_list, fontsize=11)
axes[1].invert_yaxis()
axes[1].set_xlabel('Frequency', fontsize=12)
axes[1].set_title('Non-Spam: Top 20 Word Frequency', fontsize=14, fontweight='bold')
for i, v in enumerate(ham_counts_list):
    axes[1].text(v + max(ham_counts_list)*0.01, i, str(v), va='center', fontsize=10)

plt.tight_layout()
os.makedirs("results", exist_ok=True)
plt.savefig("results/word_frequency_comparison.png", dpi=300, bbox_inches='tight')
print(f"✓ 词频对比图已保存：results/word_frequency_comparison.png")

# ============================================
# 4. 词汇长度分析
# ============================================

print("\n" + "=" * 70)
print("步骤 4: 词汇长度分析")
print("=" * 70)

# 计算平均词长
spam_word_lengths = [len(word) for word in spam_words]
ham_word_lengths = [len(word) for word in ham_words]

spam_avg_length = np.mean(spam_word_lengths)
ham_avg_length = np.mean(ham_word_lengths)

print(f"\n平均词长统计:")
print(f"  垃圾邮件：{spam_avg_length:.2f} 字符")
print(f"  非垃圾邮件：{ham_avg_length:.2f} 字符")

# 词长分布
fig, ax = plt.subplots(figsize=(12, 6))
bins = range(1, 21)
plt.hist(spam_word_lengths, bins=bins, alpha=0.7, color='#e74c3c', label=f'Spam (avg={spam_avg_length:.2f})', density=True)
plt.hist(ham_word_lengths, bins=bins, alpha=0.7, color='#2ecc71', label=f'Ham (avg={ham_avg_length:.2f})', density=True)
plt.xlabel('Word Length (characters)', fontsize=12)
plt.ylabel('Density', fontsize=12)
plt.title('Word Length Distribution: Spam vs Non-Spam', fontsize=14, fontweight='bold')
plt.legend(fontsize=11)
plt.grid(True, alpha=0.3)
plt.savefig("results/word_length_distribution.png", dpi=300, bbox_inches='tight')
print(f"✓ 词长分布图已保存：results/word_length_distribution.png")

# ============================================
# 5. 邮件长度分析
# ============================================

print("\n" + "=" * 70)
print("步骤 5: 邮件长度分析")
print("=" * 70)

# 计算每封邮件的词数
df['word_count'] = df['processed_text'].str.split().str.len()

spam_word_count = df[df['label']==1]['word_count']
ham_word_count = df[df['label']==0]['word_count']

print(f"\n邮件词数统计:")
print(f"  垃圾邮件平均词数：{spam_word_count.mean():.1f}")
print(f"  非垃圾邮件平均词数：{ham_word_count.mean():.1f}")

# 可视化
fig, ax = plt.subplots(figsize=(12, 6))
plt.boxplot([spam_word_count.dropna(), ham_word_count.dropna()], 
            labels=['Spam', 'Non-Spam'],
            patch_artist=True,
            boxprops=dict(alpha=0.7),
            medianprops=dict(color='red', linewidth=2))
plt.ylabel('Word Count', fontsize=12)
plt.title('Email Word Count Distribution: Spam vs Non-Spam', fontsize=14, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.savefig("results/email_word_count_boxplot.png", dpi=300, bbox_inches='tight')
print(f"✓ 邮件词数箱线图已保存：results/email_word_count_boxplot.png")

# ============================================
# 6. 生成分析报告
# ============================================

print("\n" + "=" * 70)
print("步骤 6: 生成分析报告")
print("=" * 70)

report_lines = []
report_lines.append("=" * 70)
report_lines.append("文本特征分析报告")
report_lines.append("=" * 70)
report_lines.append(f"\n分析日期：{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
report_lines.append(f"数据源：{data_file}")
report_lines.append(f"总记录数：{len(df):,}")

report_lines.append(f"\n📊 标签分布:")
report_lines.append(df['label'].value_counts().to_string())

spam_pct = df['label'].sum() / len(df) * 100
report_lines.append(f"\n垃圾邮件占比：{spam_pct:.2f}%")

report_lines.append(f"\n🔤 词频统计:")
report_lines.append(f"  垃圾邮件总词数：{len(spam_words):,}, 唯一词：{len(spam_freq):,}")
report_lines.append(f"  非垃圾邮件总词数：{len(ham_words):,}, 唯一词：{len(ham_freq):,}")

report_lines.append(f"\n📈 垃圾邮件 Top 10 高频词:")
for i, (word, count) in enumerate(spam_top20[:10], 1):
    report_lines.append(f"  {i:2d}. {word:15s}: {count:6,} 次")

report_lines.append(f"\n📈 非垃圾邮件 Top 10 高频词:")
for i, (word, count) in enumerate(ham_top20[:10], 1):
    report_lines.append(f"  {i:2d}. {word:15s}: {count:6,} 次")

report_lines.append(f"\n📏 词长分析:")
report_lines.append(f"  垃圾邮件平均词长：{spam_avg_length:.2f} 字符")
report_lines.append(f"  非垃圾邮件平均词长：{ham_avg_length:.2f} 字符")

report_lines.append(f"\n📝 邮件长度分析:")
report_lines.append(f"  垃圾邮件平均词数：{spam_word_count.mean():.1f} 词")
report_lines.append(f"  非垃圾邮件平均词数：{ham_word_count.mean():.1f} 词")

report_lines.append(f"\n💡 观察结论:")
report_lines.append("-" * 70)

# 自动生成结论
if spam_avg_length > ham_avg_length:
    report_lines.append("1. 垃圾邮件倾向于使用更长的单词")
elif ham_avg_length > spam_avg_length:
    report_lines.append("1. 非垃圾邮件倾向于使用更长的单词")
else:
    report_lines.append("1. 两类邮件的词长相近")

if spam_word_count.mean() > ham_word_count.mean():
    report_lines.append("2. 垃圾邮件通常比非垃圾邮件更长")
else:
    report_lines.append("2. 非垃圾邮件通常比垃圾邮件更长")

# 找出显著差异的词
spam_only = set(spam_freq.keys()) - set(ham_freq.keys())
ham_only = set(ham_freq.keys()) - set(spam_freq.keys())

report_lines.append(f"3. 仅在垃圾邮件中出现的词：{len(spam_only):,} 个")
report_lines.append(f"4. 仅在非垃圾邮件中出现的词：{len(ham_only):,} 个")

report_lines.append("\n建议：在模型训练中，可以重点关注以下特征:")
report_lines.append("  - 高频词的 TF-IDF 权重")
report_lines.append("  - 邮件长度作为数值特征")
report_lines.append("  - 平均词长作为辅助特征")

report_lines.append("\n" + "=" * 70)

# 保存报告
report_text = '\n'.join(report_lines)
with open("results/text_feature_analysis_report.txt", 'w', encoding='utf-8') as f:
    f.write(report_text)

print(report_text)
print(f"\n✓ 分析报告已保存：results/text_feature_analysis_report.txt")

# ============================================
# 7. 保存词频数据
# ============================================

print("\n" + "=" * 70)
print("步骤 7: 保存词频数据")
print("=" * 70)

# 保存为 Excel
word_freq_df = pd.DataFrame({
    'Rank': range(1, 21),
    'Spam_Word': [item[0] for item in spam_top20],
    'Spam_Count': [item[1] for item in spam_top20],
    'Ham_Word': [item[0] for item in ham_top20],
    'Ham_Count': [item[1] for item in ham_top20]
})

word_freq_df.to_excel("results/word_frequency_top20.xlsx", index=False, engine='openpyxl')
print(f"✓ 词频数据已保存：results/word_frequency_top20.xlsx")

# 保存完整词频表
spam_freq_df = pd.DataFrame(spam_freq.most_common(), columns=['word', 'count'])
ham_freq_df = pd.DataFrame(ham_freq.most_common(), columns=['word', 'count'])

spam_freq_df.to_csv("results/spam_word_frequency_full.csv", index=False, encoding='utf-8-sig')
ham_freq_df.to_csv("results/ham_word_frequency_full.csv", index=False, encoding='utf-8-sig')
print(f"✓ 完整词频表已保存")

print("\n" + "=" * 70)
print("Step 4: 文本特征分析 - 完成!")
print("=" * 70)

print(f"\n生成的文件:")
print(f"  📊 results/word_frequency_comparison.png - 词频对比条形图")
print(f"  📊 results/word_length_distribution.png - 词长分布直方图")
print(f"  📊 results/email_word_count_boxplot.png - 邮件词数箱线图")
print(f"  📄 results/word_frequency_top20.xlsx - Top 20 词频表格")
print(f"  📄 results/spam_word_frequency_full.csv - 垃圾邮件完整词频")
print(f"  📄 results/ham_word_frequency_full.csv - 非垃圾邮件完整词频")
print(f"  📄 results/text_feature_analysis_report.txt - 分析报告")

print(f"\n下一步:")
print(f"  1. 查看 results/text_feature_analysis_report.txt 了解详细分析")
print(f"  2. 继续实施阶段 3: 使用 sklearn 训练模型")
print(f"  3. 或使用这些特征优化现有模型")
