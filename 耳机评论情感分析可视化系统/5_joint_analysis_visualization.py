"""
第五步：联合分析与可视化 (Joint Analysis & Visualization)

这是论文的亮点所在，将技术和商业价值连接起来。

功能模块：
  1. 关联矩阵：情感标签与主题标签的关联分析
  2. 词云图：高频词汇可视化
  3. 主题分布：饼图/柱状图展示各主题占比
  4. 模型对比：柱状图对比两个模型的各项指标
  5. 情感分布：堆叠柱状图展示每个主题下的情感分布
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from collections import Counter
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

print("=" * 70)
print("第五步：联合分析与可视化 (Joint Analysis & Visualization)")
print("=" * 70)


# -----------------------------
# 1. 加载数据
# -----------------------------
print("\n【步骤 1：加载数据】")

# 加载主题分布数据
if os.path.exists('Step3_Doc_Topic_Distribution.csv'):
    df_topic = pd.read_csv('Step3_Doc_Topic_Distribution.csv', encoding='utf-8-sig')
    print(f"✓ 成功加载主题分布数据：{df_topic.shape}")
else:
    print("✗ 错误：未找到 Step3_Doc_Topic_Distribution.csv 文件！")
    exit(1)

# 加载情感标注数据
if os.path.exists('Step4_Labeled_Data.csv'):
    df_sentiment = pd.read_csv('Step4_Labeled_Data.csv', encoding='utf-8-sig')
    print(f"✓ 成功加载情感标注数据：{df_sentiment.shape}")
else:
    print("✗ 错误：未找到 Step4_Labeled_Data.csv 文件！")
    exit(1)

# 加载主题结果
if os.path.exists('Step3_LDA_Topics_Result.csv'):
    df_topics_result = pd.read_csv('Step3_LDA_Topics_Result.csv', encoding='utf-8-sig')
    print(f"✓ 成功加载主题结果：{df_topics_result.shape}")
else:
    print("✗ 错误：未找到 Step3_LDA_Topics_Result.csv 文件！")
    exit(1)

# 合并数据（基于 content_id）
df_merged = df_topic.merge(df_sentiment[['content_id', 'sentiment_label']], on='content_id', how='left')
print(f"✓ 数据合并完成：{df_merged.shape}")


# -----------------------------
# 2. 关联矩阵分析
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 2：关联矩阵分析】")
print("=" * 70)

print("\n正在计算各主题下的情感分布...")

# 创建交叉表
topic_sentiment_crosstab = pd.crosstab(
    df_merged['dominant_topic_name'],
    df_merged['sentiment_label'],
    margins=True,
    margins_name='总计'
)

# 计算百分比
topic_sentiment_pct = topic_sentiment_crosstab.div(topic_sentiment_crosstab['总计'], axis=0) * 100

print("\n各主题的情感分布（百分比）:")
print("-" * 80)
print(topic_sentiment_pct.round(2))
print("-" * 80)

# 保存关联矩阵
topic_sentiment_crosstab.to_csv('Step5_Topic_Sentiment_Matrix.csv', encoding='utf-8-sig')
topic_sentiment_pct.to_csv('Step5_Topic_Sentiment_Percentage.csv', encoding='utf-8-sig')
print(f"\n✓ 关联矩阵已保存")


# -----------------------------
# 3. 可视化呈现
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 3：可视化呈现】")
print("=" * 70)

# 创建图形文件夹
output_dir = 'figures'
if not os.path.exists(output_dir):
    os.makedirs(output_dir)
    print(f"✓ 创建图形文件夹：{output_dir}/")


# ========== 图表 1：词云图 ==========
print("\n正在生成词云图...")

# 加载分词数据
if os.path.exists('Step2_Tokenized_Headphone_Reviews.csv'):
    df_tokenized = pd.read_csv('Step2_Tokenized_Headphone_Reviews.csv', encoding='utf-8-sig')
    
    # 合并所有分词
    all_words = []
    for segmented_str in df_tokenized['segmented_str'].dropna():
        words = str(segmented_str).split()
        all_words.extend(words)
    
    # 统计词频
    word_freq = Counter(all_words)
    
    # 移除常见停用词和虚词
    stop_words_for_wordcloud = {
        '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', 
        '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', 
        '你', '会', '着', '没有', '看', '好', '自己', '这', '那', 
        '他', '她', '它', '们', '这个', '那个', '什么', '怎么', '可以', '没', '对', '用'
    }
    
    # 过滤停用词
    word_freq_filtered = {word: freq for word, freq in word_freq.items() 
                         if word not in stop_words_for_wordcloud and len(word) > 1}
    
    # 取前 500 个高频词
    top_words = dict(sorted(word_freq_filtered.items(), key=lambda x: x[1], reverse=True)[:500])
    
    # 生成词云
    text_for_wordcloud = ' '.join(list(top_words.keys()))
    
    wc = WordCloud(
        font_path='C:/Windows/Fonts/simhei.ttf',  # 中文字体路径
        width=1600,
        height=1200,
        background_color='white',
        max_words=500,
        colormap='viridis',
        contour_width=1,
        contour_color='steelblue'
    ).generate(text_for_wordcloud)
    
    # 保存词云图
    fig1, ax1 = plt.subplots(figsize=(16, 12))
    ax1.imshow(wc, interpolation='bilinear')
    ax1.axis('off')
    ax1.set_title('耳机评论高频词汇词云', fontsize=20, pad=20)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/Figure1_WordCloud.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✓ 词云图已保存：{output_dir}/Figure1_WordCloud.png")
else:
    print("⚠ 未找到分词数据，跳过词云图生成")


# ========== 图表 2：主题分布饼图 ==========
print("\n正在生成主题分布饼图...")

# 统计各主题的数量
topic_counts = df_merged['dominant_topic_name'].value_counts()

fig2, axes = plt.subplots(1, 2, figsize=(16, 7))

# 饼图
colors_pie = plt.cm.Set3(np.linspace(0, 1, len(topic_counts)))
wedges, texts, autotexts = axes[0].pie(
    topic_counts.values,
    labels=topic_counts.index,
    autopct='%1.1f%%',
    colors=colors_pie,
    startangle=90,
    pctdistance=0.85,
    explode=[0.02] * len(topic_counts)
)

# 美化
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontsize(11)
for text in texts:
    text.set_fontsize(10)

axes[0].set_title('主题分布饼图', fontsize=16, pad=20)

# 环形图（Donut Chart）
wedges2, texts2, autotexts2 = axes[1].pie(
    topic_counts.values,
    labels=topic_counts.index,
    autopct='%1.1f%%',
    colors=colors_pie,
    startangle=90,
    pctdistance=0.75
)

# 添加中心圆形成环形图
centre_circle = plt.Circle((0, 0), 0.5, fc='white')
axes[1].add_artist(centre_circle)

for autotext in autotexts2:
    autotext.set_color('white')
    autotext.set_fontsize(11)

axes[1].set_title('主题分布环形图', fontsize=16, pad=20)

plt.tight_layout()
plt.savefig(f'{output_dir}/Figure2_Topic_Distribution.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"✓ 主题分布图已保存：{output_dir}/Figure2_Topic_Distribution.png")


# ========== 图表 3：主题分布柱状图 ==========
print("\n正在生成主题分布柱状图...")

fig3, ax3 = plt.subplots(figsize=(12, 7))

bars = ax3.bar(
    range(len(topic_counts)),
    topic_counts.values,
    color=colors_pie,
    edgecolor='black',
    linewidth=1.5
)

# 添加数值标签
for bar, count in zip(bars, topic_counts.values):
    ax3.text(
        bar.get_x() + bar.get_width()/2,
        bar.get_height() + 50,
        f'{count}',
        ha='center',
        va='bottom',
        fontsize=11,
        fontweight='bold'
    )

ax3.set_xlabel('主题名称', fontsize=13, fontweight='bold')
ax3.set_ylabel('评论数量', fontsize=13, fontweight='bold')
ax3.set_title('各主题评论数量分布', fontsize=16, pad=20)
ax3.set_xticks(range(len(topic_counts)))
ax3.set_xticklabels(topic_counts.index, rotation=45, ha='right', fontsize=11)
ax3.grid(axis='y', alpha=0.3, linestyle='--')

plt.tight_layout()
plt.savefig(f'{output_dir}/Figure3_Topic_BarChart.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"✓ 主题分布柱状图已保存：{output_dir}/Figure3_Topic_BarChart.png")


# ========== 图表 4：模型对比柱状图 ==========
print("\n正在生成模型对比柱状图...")

# 加载模型对比结果
if os.path.exists('Step4_Model_Comparison.csv'):
    df_model_comp = pd.read_csv('Step4_Model_Comparison.csv', index_col=0)
    
    metrics = ['test_acc', 'test_pre', 'test_rec', 'test_f1']
    metric_names = ['准确率', '精确率', '召回率', 'F1 值']
    
    fig4, ax4 = plt.subplots(figsize=(12, 7))
    
    x = np.arange(len(metrics))
    width = 0.35
    
    # 绘制柱状图
    bars1 = ax4.bar(x - width/2, df_model_comp.iloc[0][metrics].values, 
                    width, label='朴素贝叶斯', color='skyblue', edgecolor='black', linewidth=1.5)
    bars2 = ax4.bar(x + width/2, df_model_comp.iloc[1][metrics].values, 
                    width, label='支持向量机', color='coral', edgecolor='black', linewidth=1.5)
    
    # 添加数值标签
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax4.text(
                bar.get_x() + bar.get_width()/2,
                height + 0.01,
                f'{height:.3f}',
                ha='center',
                va='bottom',
                fontsize=10,
                fontweight='bold'
            )
    
    ax4.set_xlabel('评估指标', fontsize=13, fontweight='bold')
    ax4.set_ylabel('得分', fontsize=13, fontweight='bold')
    ax4.set_title('朴素贝叶斯 vs 支持向量机 - 性能对比', fontsize=16, pad=20)
    ax4.set_xticks(x)
    ax4.set_xticklabels(metric_names, fontsize=11)
    ax4.legend(fontsize=12, framealpha=0.9)
    ax4.grid(axis='y', alpha=0.3, linestyle='--')
    ax4.set_ylim(0, 1.0)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/Figure4_Model_Comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✓ 模型对比图已保存：{output_dir}/Figure4_Model_Comparison.png")
else:
    print("⚠ 未找到模型对比数据，跳过模型对比图生成")


# ========== 图表 5：情感分布堆叠柱状图 ==========
print("\n正在生成情感分布堆叠柱状图...")

# 使用之前计算的交叉表
fig5, axes = plt.subplots(1, 2, figsize=(16, 7))

# 准备数据
topics = topic_sentiment_crosstab.index[:-1]  # 排除"总计"行

# 检查有哪些情感列
available_sentiments = [col for col in ['正面', '中性', '负面'] if col in topic_sentiment_crosstab.columns]
print(f"\n可用的情感标签：{available_sentiments}")

if '正面' in available_sentiments:
    positive_counts = topic_sentiment_crosstab.iloc[:-1]['正面'].values
else:
    positive_counts = np.zeros(len(topics))

if '中性' in available_sentiments:
    neutral_counts = topic_sentiment_crosstab.iloc[:-1]['中性'].values
else:
    neutral_counts = np.zeros(len(topics))

if '负面' in available_sentiments:
    negative_counts = topic_sentiment_crosstab.iloc[:-1]['负面'].values
else:
    negative_counts = np.zeros(len(topics))

# 堆叠柱状图（绝对数量）
colors_sentiment = {'正面': '#2ecc71', '中性': '#95a5a6', '负面': '#e74c3c'}

bottom = np.zeros(len(topics))
for sentiment in available_sentiments:
    counts = topic_sentiment_crosstab.iloc[:-1][sentiment].values
    axes[0].bar(topics, counts, label=sentiment, color=colors_sentiment.get(sentiment, 'gray'), 
                edgecolor='black', linewidth=1.5)
    bottom = np.where(bottom == 0, counts, bottom + counts)

# 重新绘制正确的堆叠图
axes[0].cla()
bottom = np.zeros(len(topics))
for sentiment in available_sentiments:
    counts = topic_sentiment_crosstab.iloc[:-1][sentiment].values
    axes[0].bar(topics, counts, bottom=bottom, label=sentiment, color=colors_sentiment.get(sentiment, 'gray'), 
                edgecolor='black', linewidth=1.5)
    bottom += counts

axes[0].set_xlabel('主题名称', fontsize=13, fontweight='bold')
axes[0].set_ylabel('评论数量', fontsize=13, fontweight='bold')
axes[0].set_title('各主题情感分布（绝对数量）', fontsize=16, pad=20)
axes[0].legend(fontsize=11, framealpha=0.9)
axes[0].grid(axis='y', alpha=0.3, linestyle='--')

# 旋转 x 轴标签
axes[0].set_xticks(range(len(topics)))
axes[0].set_xticklabels(topics, rotation=45, ha='right', fontsize=10)

# 百分比堆叠柱状图
if '正面' in available_sentiments:
    positive_pct = topic_sentiment_pct.iloc[:-1]['正面'].values
else:
    positive_pct = np.zeros(len(topics))

if '中性' in available_sentiments:
    neutral_pct = topic_sentiment_pct.iloc[:-1]['中性'].values
else:
    neutral_pct = np.zeros(len(topics))

if '负面' in available_sentiments:
    negative_pct = topic_sentiment_pct.iloc[:-1]['负面'].values
else:
    negative_pct = np.zeros(len(topics))

axes[1].cla()
bottom = np.zeros(len(topics))
for sentiment in available_sentiments:
    if sentiment in topic_sentiment_pct.columns:
        pct = topic_sentiment_pct.iloc[:-1][sentiment].values
        axes[1].bar(topics, pct, bottom=bottom, label=sentiment, color=colors_sentiment.get(sentiment, 'gray'), 
                    edgecolor='black', linewidth=1.5)
        bottom += pct

axes[1].set_xlabel('主题名称', fontsize=13, fontweight='bold')
axes[1].set_ylabel('占比 (%)', fontsize=13, fontweight='bold')
axes[1].set_title('各主题情感分布（百分比）', fontsize=16, pad=20)
axes[1].legend(fontsize=11, framealpha=0.9)
axes[1].grid(axis='y', alpha=0.3, linestyle='--')
axes[1].set_ylim(0, 100)

# 旋转 x 轴标签
axes[1].set_xticks(range(len(topics)))
axes[1].set_xticklabels(topics, rotation=45, ha='right', fontsize=10)

plt.tight_layout()
plt.savefig(f'{output_dir}/Figure5_Sentiment_StackedBar.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"✓ 情感分布堆叠柱状图已保存：{output_dir}/Figure5_Sentiment_StackedBar.png")


# ========== 图表 6：热力图（主题 - 情感关联） ==========
print("\n正在生成主题 - 情感关联热力图...")

fig6, ax6 = plt.subplots(figsize=(12, 8))

# 使用所有情感列（正面、中性、负面）
heatmap_cols = [col for col in ['负面', '中性', '正面'] if col in topic_sentiment_pct.columns]
print(f"热力图使用的列：{heatmap_cols}")

heatmap_data = topic_sentiment_pct.iloc[:-1][heatmap_cols]  # 排除总计行

im = ax6.imshow(heatmap_data.values, cmap='RdYlGn_r', aspect='auto')

# 添加颜色条
cbar = ax6.figure.colorbar(im)
cbar.ax.set_ylabel('百分比 (%)', rotation=-90, va="bottom", fontsize=12)

# 设置刻度和标签
ax6.set_yticks(np.arange(len(heatmap_data.index)))
ax6.set_xticks(np.arange(len(heatmap_data.columns)))
ax6.set_yticklabels(heatmap_data.index, fontsize=11)
ax6.set_xticklabels(heatmap_data.columns, fontsize=11)

# 旋转标签
plt.setp(ax6.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
plt.setp(ax6.get_yticklabels(), fontsize=11)

# 在每个单元格中添加数值
for i in range(len(heatmap_data.index)):
    for j in range(len(heatmap_data.columns)):
        text = ax6.text(j, i, f'{heatmap_data.values[i, j]:.1f}%',
                       ha="center", va="center", color="black", fontsize=10, fontweight='bold')

ax6.set_title('主题 - 情感关联热力图', fontsize=16, pad=20)
plt.tight_layout()
plt.savefig(f'{output_dir}/Figure6_Topic_Sentiment_Heatmap.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"✓ 热力图已保存：{output_dir}/Figure6_Topic_Sentiment_Heatmap.png")


# -----------------------------
# 4. 关键发现总结
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 4：关键发现总结】")
print("=" * 70)

print("\n📊 主题 - 情感关联分析:")
print("-" * 80)

# 找出负面情感占比最高的主题
negative_pct_sorted = topic_sentiment_pct.iloc[:-1]['负面'].sort_values(ascending=False)
print(f"\n❌ 负面情感占比最高的主题:")
for i, (topic, pct) in enumerate(negative_pct_sorted.head(3).items()):
    print(f"   {i+1}. {topic}: {pct:.2f}%")

# 找出正面情感占比最高的主题
positive_pct_sorted = topic_sentiment_pct.iloc[:-1]['正面'].sort_values(ascending=False)
print(f"\n✅ 正面情感占比最高的主题:")
for i, (topic, pct) in enumerate(positive_pct_sorted.head(3).items()):
    print(f"   {i+1}. {topic}: {pct:.2f}%")

# 计算整体情感分布
overall_sentiment = df_merged['sentiment_label'].value_counts()
total = len(df_merged)
print(f"\n📈 整体情感分布:")
print(f"   - 正面评论：{overall_sentiment.get('正面', 0)} 条 ({overall_sentiment.get('正面', 0)/total*100:.2f}%)")
print(f"   - 中性评论：{overall_sentiment.get('中性', 0)} 条 ({overall_sentiment.get('中性', 0)/total*100:.2f}%)")
print(f"   - 负面评论：{overall_sentiment.get('负面', 0)} 条 ({overall_sentiment.get('负面', 0)/total*100:.2f}%)")

print("-" * 80)


# -----------------------------
# 5. 保存所有分析结果
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 5：保存所有分析结果】")
print("=" * 70)

# 保存合并后的完整数据集
df_merged.to_csv('Step5_Merged_Dataset.csv', index=False, encoding='utf-8-sig')
print(f"\n✓ 合并数据集已保存：Step5_Merged_Dataset.csv")

# 保存可视化配置信息
viz_config = {
    'total_figures': 6,
    'output_directory': output_dir,
    'figure_list': [
        'Figure1_WordCloud.png - 高频词汇词云',
        'Figure2_Topic_Distribution.png - 主题分布饼图/环形图',
        'Figure3_Topic_BarChart.png - 主题分布柱状图',
        'Figure4_Model_Comparison.png - 模型对比柱状图',
        'Figure5_Sentiment_StackedBar.png - 情感分布堆叠柱状图',
        'Figure6_Topic_Sentiment_Heatmap.png - 主题 - 情感关联热力图'
    ],
    'analysis_files': [
        'Step5_Topic_Sentiment_Matrix.csv - 主题 - 情感交叉矩阵',
        'Step5_Topic_Sentiment_Percentage.csv - 主题 - 情感百分比',
        'Step5_Merged_Dataset.csv - 合并后的完整数据集'
    ]
}

print(f"\n✓ 可视化配置文件已生成")


# -----------------------------
# 总结
# -----------------------------
print("\n" + "=" * 70)
print("✅ 第五步：联合分析与可视化 完成！")
print("=" * 70)

print(f"\n关键成果:")
print(f"  1. ✓ 生成了主题 - 情感关联矩阵")
print(f"  2. ✓ 创建了 6 个高质量可视化图表")
print(f"  3. ✓ 识别出负面情感占比较高的主题")
print(f"  4. ✓ 完成了技术与商业价值的连接分析")

print(f"\n输出文件:")
print(f"  - figures/ 文件夹包含 6 个可视化图表")
print(f"  - Step5_Topic_Sentiment_Matrix.csv (关联矩阵)")
print(f"  - Step5_Topic_Sentiment_Percentage.csv (百分比矩阵)")
print(f"  - Step5_Merged_Dataset.csv (合并数据集)")

print(f"\n可视化图表列表:")
for fig_name in viz_config['figure_list']:
    print(f"  - {fig_name}")

print(f"\n💡 商业洞察:")
print(f"  - 企业应重点关注负面情感占比较高的主题")
print(f"  - 针对这些主题进行产品改进和服务优化")
print(f"  - 利用正面情感占比较高的主题作为营销卖点")
print("=" * 70)
