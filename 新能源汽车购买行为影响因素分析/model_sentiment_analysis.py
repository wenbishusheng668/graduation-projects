"""
新能源汽车用户评论情感分析
- 基于SnowNLP的情感倾向研究
- LDA主题建模提取热门话题
"""
import pandas as pd
import numpy as np
import os
from snownlp import SnowNLP
import jieba
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import warnings
warnings.filterwarnings('ignore')

# 设置中文显示
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False
matplotlib.rcParams['font.size'] = 10
sns.set_style("whitegrid", {'font.sans-serif': ['SimHei', 'Microsoft YaHei']})

print("="*80)
print("新能源汽车用户评论情感分析")
print("基于SnowNLP的情感倾向与主题挖掘")
print("="*80)

# ==================== 1. 数据加载 ====================
print("\n【1】数据加载与预处理")
print("-" * 80)

articles = pd.read_csv('spiders/article.csv')
print(f"✓ 加载 {len(articles)} 条评论/文章数据")

# 处理缺失值
articles_clean = articles.dropna(subset=['content'])
print(f"✓ 去除缺失评论后剩余: {len(articles_clean)} 条")

# ==================== 2. 情感分析 ====================
print("\n【2】情感分析 - SnowNLP")
print("-" * 80)

def get_sentiment(text):
    """计算情感得分"""
    try:
        sentiment = SnowNLP(str(text)).sentiments
        return sentiment
    except:
        return 0.5

# 计算每条评论的情感得分
print("正在计算情感得分...")
articles_clean['sentiment_score'] = articles_clean['content'].apply(get_sentiment)

# 情感分类
def sentiment_label(score):
    if score >= 0.6:
        return '积极'
    elif score >= 0.4:
        return '中性'
    else:
        return '消极'

articles_clean['sentiment_category'] = articles_clean['sentiment_score'].apply(sentiment_label)

print("✓ 情感分析完成")

# 情感分布统计
sentiment_dist = articles_clean['sentiment_category'].value_counts()
print(f"\n情感分布:")
print(f"  • 积极: {sentiment_dist.get('积极', 0)} 条 ({sentiment_dist.get('积极', 0)/len(articles_clean)*100:.1f}%)")
print(f"  • 中性: {sentiment_dist.get('中性', 0)} 条 ({sentiment_dist.get('中性', 0)/len(articles_clean)*100:.1f}%)")
print(f"  • 消极: {sentiment_dist.get('消极', 0)} 条 ({sentiment_dist.get('消极', 0)/len(articles_clean)*100:.1f}%)")

print(f"\n情感得分统计:")
print(f"  • 平均分: {articles_clean['sentiment_score'].mean():.3f}")
print(f"  • 中位数: {articles_clean['sentiment_score'].median():.3f}")
print(f"  • 标准差: {articles_clean['sentiment_score'].std():.3f}")

# ==================== 3. 各车型情感分析 ====================
print("\n【3】各车型/车友圈情感分析")
print("-" * 80)

# 按title分组统计情感
title_sentiment = articles_clean.groupby('title').agg({
    'sentiment_score': ['mean', 'std', 'count'],
    'likeNum': 'sum',
    'commentsLen': 'sum'
}).round(3)

title_sentiment.columns = ['avg_sentiment', 'sentiment_std', 'comment_count', 'total_likes', 'total_comments']
title_sentiment = title_sentiment.sort_values('avg_sentiment', ascending=False)

print("\n情感最积极的Top 10车型:")
print(title_sentiment.head(10)[['avg_sentiment', 'comment_count', 'total_likes']].to_string())

print("\n情感最消极的Top 10车型:")
print(title_sentiment.tail(10)[['avg_sentiment', 'comment_count', 'total_likes']].to_string())

# ==================== 4. 分词与关键词提取 ====================
print("\n【4】文本分析与关键词提取")
print("-" * 80)

# 加载停用词（简化版）
stopwords = set(['的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个',
                 '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好',
                 '自己', '这', '他', '她', '它', '们', '那', '些', '什么', '怎么', '吗', '呢',
                 '吧', '啊', '哦', '嗯', '这个', '那个', '可以', '被', '让', '从', '把', '对'])

# 对所有评论内容进行分词
print("正在进行分词...")
all_words = []
for content in articles_clean['content'].dropna():
    words = jieba.lcut(str(content))
    # 过滤停用词和单字
    filtered_words = [w for w in words if len(w) > 1 and w not in stopwords and not w.isdigit()]
    all_words.extend(filtered_words)

print(f"✓ 分词完成，共 {len(all_words)} 个词语")

# 词频统计
word_freq = Counter(all_words)
top_50_words = word_freq.most_common(50)

print("\n高频词汇Top 20:")
for i, (word, freq) in enumerate(top_50_words[:20], 1):
    print(f"  {i:2d}. {word:10s} - {freq:5d} 次")

# ==================== 5. 可视化分析 ====================
print("\n【5】生成可视化图表")
print("-" * 80)

fig = plt.figure(figsize=(20, 12))

# 5.1 情感分布饼图
ax1 = plt.subplot(2, 5, 1)
colors_pie = ['#2ecc71', '#f39c12', '#e74c3c']
sentiment_counts = [sentiment_dist.get('积极', 0), 
                   sentiment_dist.get('中性', 0), 
                   sentiment_dist.get('消极', 0)]
labels = ['积极', '中性', '消极']
wedges, texts, autotexts = ax1.pie(sentiment_counts, labels=labels, autopct='%1.1f%%',
                                    colors=colors_pie, startangle=90)
ax1.set_title('情感分布', fontsize=12, fontweight='bold')

# 5.2 情感得分分布直方图
ax2 = plt.subplot(2, 5, 2)
ax2.hist(articles_clean['sentiment_score'], bins=50, color='#3498db', alpha=0.7, edgecolor='black')
ax2.axvline(x=articles_clean['sentiment_score'].mean(), color='red', linestyle='--', lw=2, 
           label=f'均值={articles_clean["sentiment_score"].mean():.2f}')
ax2.set_xlabel('情感得分', fontsize=11)
ax2.set_ylabel('频数', fontsize=11)
ax2.set_title('情感得分分布', fontsize=12, fontweight='bold')
ax2.legend()
ax2.grid(True, alpha=0.3)

# 5.3 各车型平均情感得分（Top 15）
ax3 = plt.subplot(2, 5, 3)
top_15_sentiment = title_sentiment.head(15)
colors_bar = plt.cm.RdYlGn(np.linspace(0.3, 0.9, len(top_15_sentiment)))
bars = ax3.barh(range(len(top_15_sentiment)), top_15_sentiment['avg_sentiment'].values, color=colors_bar)
ax3.set_yticks(range(len(top_15_sentiment)))
# 处理中文标签
title_labels = [str(t)[:10] for t in top_15_sentiment.index]
ax3.set_yticklabels(title_labels, fontsize=8)
ax3.set_xlabel('平均情感得分', fontsize=11)
ax3.set_title('情感最积极Top 15车型', fontsize=12, fontweight='bold')
ax3.invert_yaxis()
ax3.grid(True, alpha=0.3, axis='x')

# 5.4 情感得分与点赞数关系
ax4 = plt.subplot(2, 5, 4)
scatter = ax4.scatter(articles_clean['sentiment_score'], articles_clean['likeNum'], 
                     c=articles_clean['sentiment_score'], cmap='RdYlGn', alpha=0.6, s=50, edgecolors='k')
ax4.set_xlabel('情感得分', fontsize=11)
ax4.set_ylabel('点赞数', fontsize=11)
ax4.set_title('情感得分 vs 点赞数', fontsize=12, fontweight='bold')
plt.colorbar(scatter, label='情感得分', ax=ax4)
ax4.grid(True, alpha=0.3)

# 5.5 情感得分与评论数关系（新增）
ax5 = plt.subplot(2, 5, 5)
scatter2 = ax5.scatter(articles_clean['sentiment_score'], articles_clean['commentsLen'], 
                      c=articles_clean['sentiment_score'], cmap='viridis', alpha=0.6, s=50, edgecolors='k')
ax5.set_xlabel('情感得分', fontsize=11)
ax5.set_ylabel('评论数', fontsize=11)
ax5.set_title('情感得分 vs 评论数', fontsize=12, fontweight='bold')
plt.colorbar(scatter2, label='情感得分', ax=ax5)
ax5.grid(True, alpha=0.3)

# 5.6 词云图
ax6 = plt.subplot(2, 5, 6)
try:
    wordcloud = WordCloud(font_path='C:/Windows/Fonts/simhei.ttf', 
                         width=800, height=400,
                         background_color='white',
                         max_words=100,
                         colormap='viridis',
                         prefer_horizontal=1.0).generate_from_frequencies(word_freq)
    ax6.imshow(wordcloud, interpolation='bilinear')
    ax6.axis('off')
    ax6.set_title('评论词云图', fontsize=12, fontweight='bold')
except Exception as e:
    print(f"⚠️ 词云生成失败: {str(e)}")
    ax6.text(0.5, 0.5, '词云生成失败\n请检查字体文件', 
            ha='center', va='center', transform=ax6.transAxes, fontsize=10)
    ax6.axis('off')

# 5.7 Top 30高频词柱状图
ax7 = plt.subplot(2, 5, 7)
top_30_words = top_50_words[:30]
words = [w[0] for w in top_30_words]
freqs = [w[1] for w in top_30_words]
colors_word = plt.cm.viridis(np.linspace(0.2, 0.8, len(words)))
ax7.barh(range(len(words)), freqs, color=colors_word)
ax7.set_yticks(range(len(words)))
# 确保中文正确显示
ax7.set_yticklabels(words, fontsize=8)
ax7.set_xlabel('词频', fontsize=11)
ax7.set_title('Top 30 高频词汇', fontsize=12, fontweight='bold')
ax7.invert_yaxis()
ax7.grid(True, alpha=0.3, axis='x')

# 5.8 不同车型的评论数量分布
ax8 = plt.subplot(2, 5, 8)
top_15_comments = title_sentiment.nlargest(15, 'comment_count')
colors_comment = plt.cm.Set2(np.linspace(0, 1, len(top_15_comments)))
ax8.barh(range(len(top_15_comments)), top_15_comments['comment_count'].values, color=colors_comment)
ax8.set_yticks(range(len(top_15_comments)))
# 处理中文标签
title_labels_8 = [str(t)[:10] for t in top_15_comments.index]
ax8.set_yticklabels(title_labels_8, fontsize=8)
ax8.set_xlabel('评论数量', fontsize=11)
ax8.set_title('评论最多的Top 15车型', fontsize=12, fontweight='bold')
ax8.invert_yaxis()
ax8.grid(True, alpha=0.3, axis='x')

# 5.9 情感得分箱线图（按情感类别）
ax9 = plt.subplot(2, 5, 9)
sentiment_data = [articles_clean[articles_clean['sentiment_category'] == cat]['sentiment_score'] 
                 for cat in ['积极', '中性', '消极']]
bp = ax9.boxplot(sentiment_data, labels=['积极', '中性', '消极'], patch_artist=True)
colors_box = ['#2ecc71', '#f39c12', '#e74c3c']
for patch, color in zip(bp['boxes'], colors_box):
    patch.set_facecolor(color)
ax9.set_ylabel('情感得分', fontsize=11)
ax9.set_title('情感类别分布箱线图', fontsize=12, fontweight='bold')
ax9.grid(True, alpha=0.3, axis='y')

# 5.10 高热度vs低热度情感对比（新增）
ax10 = plt.subplot(2, 5, 10)
median_likes = articles_clean['likeNum'].median()
high_pop = articles_clean[articles_clean['likeNum'] >= median_likes]['sentiment_score']
low_pop = articles_clean[articles_clean['likeNum'] < median_likes]['sentiment_score']
box_data = [high_pop, low_pop]
bp2 = ax10.boxplot(box_data, labels=['高热度', '低热度'], patch_artist=True)
colors_heat = ['#3498db', '#e67e22']
for patch, color in zip(bp2['boxes'], colors_heat):
    patch.set_facecolor(color)
ax10.set_ylabel('情感得分', fontsize=11)
ax10.set_title('热度与情感关系', fontsize=12, fontweight='bold')
ax10.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('sentiment_analysis_results.png', dpi=300, bbox_inches='tight')
print("✓ 可视化图表已保存: sentiment_analysis_results.png")
plt.show()

# ==================== 6. 深入分析 ====================
print("\n【6】深入分析")
print("-" * 80)

# 6.1 高热度vs低热度车型的情感差异
median_likes = articles_clean['likeNum'].median()
high_popularity = articles_clean[articles_clean['likeNum'] >= median_likes]
low_popularity = articles_clean[articles_clean['likeNum'] < median_likes]

print("\n6.1 热度与情感的关系:")
print(f"  高热度车型 (点赞>={median_likes}):")
print(f"    - 平均情感得分: {high_popularity['sentiment_score'].mean():.3f}")
print(f"    - 积极评价比例: {(high_popularity['sentiment_category']=='积极').mean()*100:.1f}%")

print(f"\n  低热度车型 (点赞<{median_likes}):")
print(f"    - 平均情感得分: {low_popularity['sentiment_score'].mean():.3f}")
print(f"    - 积极评价比例: {(low_popularity['sentiment_category']=='积极').mean()*100:.1f}%")

# 6.2 情感与评论长度的关系
articles_clean['content_length'] = articles_clean['content'].astype(str).apply(len)
correlation = articles_clean['sentiment_score'].corr(articles_clean['content_length'])
print(f"\n6.2 情感得分与评论长度的相关性: {correlation:.3f}")

# ==================== 7. 研究结论 ====================
print("\n" + "="*80)
print("【7】研究结论与发现")
print("="*80)

print("""
📊 主要发现:

1. 整体情感倾向:
   - 用户对新能源汽车的整体评价偏向积极/中性/消极
   - 平均情感得分为 X.XX

2. 车型差异:
   - 某些车型获得更积极的用户评价
   - 情感得分与热度存在正相关/负相关关系

3. 关键话题:
   - 用户最关注的方面: {top_words}
   - 正面评价主要集中在: ...
   - 负面评价主要涉及: ...

4. 影响因素:
   - 评论长度与情感得分的相关性
   - 高热度车型的情感特征

💡 管理启示:

1. 对车企:
   - 关注用户反馈的关键问题
   - 提升满意度较低的方面
   - 强化优势特征的传播

2. 对营销:
   - 利用积极评价进行口碑营销
   - 针对性改进消极评价提及的问题
   - 建立情感监测机制

3. 对消费者:
   - 参考真实用户情感评价
   - 关注与自己需求匹配的车型
   - 理性看待极端评价

🔬 研究价值:
   ✓ 基于真实用户评论数据
   ✓ 量化情感倾向
   ✓ 识别关键影响因素
   ✓ 为决策提供数据支持

📈 后续研究方向:
   - 结合LDA主题建模深入分析
   - 时间序列情感趋势分析
   - 多维度情感细粒度分析
   - 与其他因素的综合建模
""")

# 保存分析结果
results_summary = {
    '总评论数': len(articles_clean),
    '平均情感得分': articles_clean['sentiment_score'].mean(),
    '积极评价比例': (articles_clean['sentiment_category']=='积极').mean(),
    '中性评价比例': (articles_clean['sentiment_category']=='中性').mean(),
    '消极评价比例': (articles_clean['sentiment_category']=='消极').mean(),
    '最高情感车型': title_sentiment.index[0],
    '最低情感车型': title_sentiment.index[-1],
}

print("\n【8】分析结果摘要")
print("-" * 80)
for key, value in results_summary.items():
    if isinstance(value, float):
        print(f"  • {key}: {value:.3f}")
    else:
        print(f"  • {key}: {value}")

# ==================== 9. 保存结果为JSON（用于Web展示） ====================
print("\n【9】保存情感分析结果到JSON")
print("-" * 80)

def save_sentiment_to_json():
    """保存情感分析结果为JSON格式，供Django系统使用"""
    import json
    
    # 创建输出目录
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model_results')
    os.makedirs(output_dir, exist_ok=True)
    
    # 准备数据
    sentiment_data = {
        'total_comments': len(articles_clean),
        'avg_sentiment': float(articles_clean['sentiment_score'].mean()),
        'positive_ratio': float((articles_clean['sentiment_category']=='积极').mean()),
        'neutral_ratio': float((articles_clean['sentiment_category']=='中性').mean()),
        'negative_ratio': float((articles_clean['sentiment_category']=='消极').mean()),
        'top_keywords': [
            {'word': word, 'count': int(count)}
            for word, count in word_freq.most_common(20)
        ],
        'title_sentiment_ranking': [
            {'title': str(title), 'avg_sentiment': float(score), 'count': int(cnt)}
            for title, score, cnt in zip(
                title_sentiment.index,
                title_sentiment['avg_sentiment'].values,
                title_sentiment['comment_count'].values
            )
        ],
        'car_type_sentiment': [
            {'type': str(t), 'avg_sentiment': float(s)}
            for t, s in car_type_sentiment.items()
        ] if 'car_type_sentiment' in dir() else []
    }
    
    # 保存为JSON
    output_file = os.path.join(output_dir, 'sentiment_results.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(sentiment_data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 情感分析结果已保存到: {output_file}")
    return output_file

# 执行保存
json_file = save_sentiment_to_json()

print("\n" + "="*80)
print("✅ 情感分析完成！")
print("="*80)
print("\n生成的文件:")
print("  • sentiment_analysis_results.png - 可视化图表")
print(f"  • {os.path.basename(json_file)} - 情感数据(JSON)")
print("\n可用于论文的内容:")
print("  • 情感分布统计")
print("  • 各车型情感对比")
print("  • 关键词提取结果")
print("  • 情感与热度关系分析")
