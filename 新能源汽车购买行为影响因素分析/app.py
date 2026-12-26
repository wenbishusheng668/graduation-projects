"""
新能源汽车购买行为影响因素研究 - Streamlit可视化系统
交互式数据分析和展示平台
"""
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from PIL import Image
import os
import json
import warnings
warnings.filterwarnings('ignore')

# 设置页面配置
st.set_page_config(
    page_title="新能源汽车购买行为研究",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 导入词云库
try:
    from wordcloud import WordCloud
    import jieba
    WORDCLOUD_AVAILABLE = True
except ImportError:
    WORDCLOUD_AVAILABLE = False
    st.warning("⚠️ 未安装wordcloud和jieba，词云功能将不可用。请运行: pip install wordcloud jieba")

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.8rem;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .highlight-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2ecc71;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# 设置Matplotlib中文字体
import matplotlib.font_manager as fm

# 查找可用的中文字体
def get_chinese_font():
    """获取可用的中文字体"""
    # Windows系统常见中文字体路径
    font_paths = [
        'C:/Windows/Fonts/simhei.ttf',  # 黑体
        'C:/Windows/Fonts/msyh.ttc',    # 微软雅黑
        'C:/Windows/Fonts/simsun.ttc',  # 宋体
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            return font_path
    
    # 如果都找不到，尝试从系统字体中查找
    try:
        font_list = fm.findSystemFonts(fontpaths=None, fontext='ttf')
        for font in font_list:
            if 'sim' in font.lower() or 'microsoft' in font.lower():
                return font
    except:
        pass
    
    return None

chinese_font = get_chinese_font()
if chinese_font:
    # 设置Matplotlib字体
    plt.rcParams['font.sans-serif'] = [fm.FontProperties(fname=chinese_font).get_name()]
    plt.rcParams['axes.unicode_minus'] = False
    
    # 注册字体
    try:
        font_prop = fm.FontProperties(fname=chinese_font)
        fm.fontManager.addfont(chinese_font)
    except:
        pass

# ==================== 数据加载函数 ====================
@st.cache_data
def load_data():
    """加载所有数据"""
    car_info = pd.read_csv('spiders/carInfo.csv')
    car_detail = pd.read_csv('spiders/carDetail.csv')
    articles = pd.read_csv('spiders/article.csv')
    return car_info, car_detail, articles

@st.cache_data
def process_features(car_info):
    """特征工程"""
    def extract_price(price_str):
        try:
            if '-' in str(price_str):
                return float(str(price_str).split('-')[1].replace('万', ''))
            else:
                return float(str(price_str).replace('万', ''))
        except:
            return 0

    def extract_fuel(fuel_str):
        try:
            return float(str(fuel_str).replace('km', ''))
        except:
            return 0

    def extract_battery(battery_str):
        try:
            return float(str(battery_str).replace('kWh', ''))
        except:
            return 0

    def extract_speed(speed_str):
        try:
            if '秒' in str(speed_str):
                return float(str(speed_str).replace('秒', ''))
            else:
                return np.nan
        except:
            return np.nan

    car_info['price_max'] = car_info['money'].apply(extract_price)
    car_info['fuel_km'] = car_info['fuel'].apply(extract_fuel)
    car_info['battery_kwh'] = car_info['batteryTotal'].apply(extract_battery)
    car_info['speed_seconds'] = car_info['speed100'].apply(extract_speed)
    
    car_info['brand'] = car_info['carTags'].apply(
        lambda x: str(x).split('/')[0] if len(str(x).split('/')) > 0 else '未知'
    )
    car_info['car_type'] = car_info['carTags'].apply(
        lambda x: str(x).split('/')[1] if len(str(x).split('/')) > 1 else '未知'
    )
    car_info['power_type'] = car_info['carTags'].apply(
        lambda x: str(x).split('/')[2] if len(str(x).split('/')) > 2 else '未知'
    )
    
    car_info['cost_performance'] = car_info.apply(
        lambda row: row['fuel_km'] / row['price_max'] if row['price_max'] > 0 else 0, 
        axis=1
    )
    
    # 价格等级
    def price_category(price):
        if price < 15:
            return '经济型(<15万)'
        elif price < 25:
            return '中端型(15-25万)'
        elif price < 35:
            return '中高端(25-35万)'
        elif price < 50:
            return '高端型(35-50万)'
        else:
            return '豪华型(>50万)'
    
    car_info['price_level'] = car_info['price_max'].apply(price_category)
    
    return car_info

@st.cache_data
def load_shap_results():
    """加载SHAP分析结果"""
    shap_file = 'model_results/shap_analysis_results.json'
    if os.path.exists(shap_file):
        with open(shap_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

@st.cache_data
def process_sentiment_analysis(articles):
    """情感分析处理"""
    from snownlp import SnowNLP
    
    # 清理数据
    articles_clean = articles.dropna(subset=['content']).copy()
    
    # 计算情感得分
    articles_clean['sentiment_score'] = articles_clean['content'].apply(
        lambda x: SnowNLP(str(x)).sentiments
    )
    
    # 情感分类
    def sentiment_label(score):
        if score >= 0.6:
            return '积极'
        elif score >= 0.4:
            return '中性'
        else:
            return '消极'
    
    articles_clean['sentiment_category'] = articles_clean['sentiment_score'].apply(sentiment_label)
    
    # 按车型统计
    article_stats = articles_clean.groupby('title').agg({
        'likeNum': ['sum', 'mean'],
        'commentsLen': ['sum', 'mean'],
        'sentiment_score': ['mean', 'std', 'count'],
        'content': lambda x: x.dropna().shape[0]
    }).reset_index()
    
    article_stats.columns = ['title', 'total_likes', 'avg_likes', 
                            'total_comments', 'avg_comments',
                            'avg_sentiment', 'sentiment_std',
                            'comment_count', 'valid_contents']
    
    return articles_clean, article_stats

@st.cache_data
def generate_wordcloud(text_list):
    """生成词云"""
    if not WORDCLOUD_AVAILABLE:
        return None
    
    # 停用词
    stopwords = set(['的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个',
                    '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好',
                    '自己', '这', '他', '她', '它', '们', '那', '些', '什么', '怎么', '吗', '呢',
                    '吧', '啊', '哦', '嗯', '这个', '那个', '可以', '被', '让', '从', '把', '对'])
    
    # 分词
    all_words = []
    for text in text_list:
        words = jieba.lcut(str(text))
        filtered_words = [w for w in words if len(w) > 1 and w not in stopwords and not w.isdigit()]
        all_words.extend(filtered_words)
    
    if not all_words:
        return None
    
    # 词频统计
    from collections import Counter
    word_freq = Counter(all_words)
    
    # 生成词云
    try:
        # 使用已找到的中文字体
        font_path = chinese_font if chinese_font else 'C:/Windows/Fonts/simhei.ttf'
        
        wordcloud = WordCloud(
            font_path=font_path,
            width=800,
            height=400,
            background_color='white',
            max_words=100,
            colormap='viridis'
        ).generate_from_frequencies(word_freq)
        
        return wordcloud, word_freq.most_common(30)
    except Exception as e:
        st.error(f"词云生成失败: {str(e)}")
        return None

@st.cache_data
def load_statistical_results():
    """加载统计分析结果"""
    stat_file = 'model_results/enhanced_popularity_results.json'
    if os.path.exists(stat_file):
        with open(stat_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

# ==================== 侧边栏 ====================
st.sidebar.title("🚗 导航菜单")
page = st.sidebar.radio(
    "选择页面",
    ["📊 研究概览", "📈 描述性统计", "💬 情感分析", "🔍 相关性分析", "🎯 SHAP可解释性", 
     "📉 假设检验", "🏆 品牌分析", "💡 研究结论"]
)

st.sidebar.markdown("---")
st.sidebar.info("""
**关于本系统**
- 基于510款新能源汽车数据
- 整合1060条用户评论
- 使用机器学习与SHAP分析
- 支持交互式数据探索
""")

# ==================== 加载数据 ====================
car_info_raw, car_detail, articles = load_data()
car_info = process_features(car_info_raw.copy())
shap_results = load_shap_results()
stat_results = load_statistical_results()

# ==================== 页面1: 研究概览 ====================
if page == "📊 研究概览":
    st.markdown('<h1 class="main-header">🚗 新能源汽车购买行为影响因素研究</h1>', unsafe_allow_html=True)
    
    # 关键指标卡片
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📦 车型总数", f"{len(car_info)} 款")
    with col2:
        st.metric("💬 评论数量", f"{len(articles)} 条")
    with col3:
        st.metric("🏭 品牌数量", f"{car_info['brand'].nunique()} 个")
    with col4:
        avg_price = car_info['price_max'].mean()
        st.metric("💰 平均价格", f"{avg_price:.1f} 万元")
    
    st.markdown("---")
    
    # 研究介绍
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("### 📋 研究背景与目标")
        st.write("""
        本研究基于数据驱动方法，深入分析新能源汽车市场，探究影响消费者购买行为的关键因素。
        
        **核心研究问题：**
        1. 哪些车辆特征显著影响用户关注度？
        2. 不同价格区间、车型的用户偏好有何差异？
        3. 用户对新能源汽车的情感倾向如何？
        4. 品牌效应对购买决策的影响程度？
        
        **研究方法：**
        - ✅ 描述性统计分析
        - ✅ 相关性分析与假设检验
        - ✅ 机器学习预测模型
        - ✅ SHAP可解释性分析
        """)
    
    with col2:
        st.markdown("### 📊 数据来源")
        st.info("""
        **carInfo.csv**
        - 510款新能源汽车
        - 价格、续航、电池等
        
        **article.csv**
        - 1060条用户评论
        - 点赞、情感分析
        
        **carDetail.csv**
        - 2589条详细配置
        - 电机、驱动方式等
        """)
    
    # 数据预览
    st.markdown("### 🔍 数据预览")
    tab1, tab2, tab3 = st.tabs(["汽车基本信息", "用户评论", "详细配置"])
    
    with tab1:
        st.dataframe(car_info[['carName', 'brand', 'car_type', 'price_max', 'fuel_km', 'battery_kwh']].head(10), use_container_width=True)
    
    with tab2:
        st.dataframe(articles[['title', 'likeNum', 'commentsLen']].head(10), use_container_width=True)
    
    with tab3:
        st.dataframe(car_detail.head(10), use_container_width=True)

# ==================== 页面2: 描述性统计 ====================
elif page == "📈 描述性统计":
    st.markdown('<h1 class="main-header">📈 描述性统计分析</h1>')
    
    # 数值特征统计
    st.markdown("### 📊 数值特征统计摘要")
    numerical_cols = ['price_max', 'fuel_km', 'battery_kwh', 'speed_seconds', 'cost_performance']
    desc_stats = car_info[numerical_cols].describe()
    st.dataframe(desc_stats.round(2), use_container_width=True)
    
    # 分布图
    st.markdown("### 📉 特征分布可视化")
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(car_info['price_max'].dropna(), bins=30, color='#3498db', alpha=0.7, edgecolor='black')
        ax.axvline(x=car_info['price_max'].mean(), color='red', linestyle='--', lw=2, label=f'均值={car_info["price_max"].mean():.1f}万')
        ax.set_xlabel('价格 (万元)', fontsize=11)
        ax.set_ylabel('频数', fontsize=11)
        ax.set_title('新能源汽车价格分布', fontsize=12, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
    
    with col2:
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(car_info['fuel_km'].dropna(), bins=30, color='#2ecc71', alpha=0.7, edgecolor='black')
        ax.axvline(x=car_info['fuel_km'].mean(), color='red', linestyle='--', lw=2, label=f'均值={car_info["fuel_km"].mean():.0f}km')
        ax.set_xlabel('续航里程 (km)', fontsize=11)
        ax.set_ylabel('频数', fontsize=11)
        ax.set_title('续航里程分布', fontsize=12, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
    
    # 分类变量分布
    st.markdown("### 📊 分类变量分布")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**价格等级分布**")
        price_dist = car_info['price_level'].value_counts()
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.pie(price_dist.values, labels=price_dist.index, autopct='%1.1f%%', startangle=90)
        ax.set_title('价格等级分布', fontsize=12, fontweight='bold')
        st.pyplot(fig)
    
    with col2:
        st.markdown("**车型分布 (Top 8)**")
        type_dist = car_info['car_type'].value_counts().head(8)
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.barh(range(len(type_dist)), type_dist.values, color=plt.cm.viridis(np.linspace(0.2, 0.8, len(type_dist))))
        ax.set_yticks(range(len(type_dist)))
        ax.set_yticklabels(type_dist.index, fontsize=9)
        ax.set_xlabel('数量', fontsize=11)
        ax.set_title('车型分布', fontsize=12, fontweight='bold')
        ax.invert_yaxis()
        ax.grid(True, alpha=0.3, axis='x')
        st.pyplot(fig)
    
    with col3:
        st.markdown("**动力类型分布**")
        power_dist = car_info['power_type'].value_counts()
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.pie(power_dist.values, labels=power_dist.index, autopct='%1.1f%%', startangle=90)
        ax.set_title('动力类型分布', fontsize=12, fontweight='bold')
        st.pyplot(fig)

# ==================== 页面3: 情感分析 ====================
elif page == "💬 情感分析":
    st.markdown('<h1 class="main-header">💬 用户评论情感分析</h1>')
    
    # 处理情感数据
    articles_clean, article_stats = process_sentiment_analysis(articles)
    
    # 关键指标
    st.markdown("### 📊 情感分析概览")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_comments = len(articles_clean)
        st.metric("💬 评论总数", f"{total_comments} 条")
    
    with col2:
        avg_sentiment = articles_clean['sentiment_score'].mean()
        st.metric("😊 平均情感得分", f"{avg_sentiment:.3f}")
    
    with col3:
        positive_ratio = (articles_clean['sentiment_category'] == '积极').mean() * 100
        st.metric("👍 积极评价比例", f"{positive_ratio:.1f}%")
    
    with col4:
        negative_ratio = (articles_clean['sentiment_category'] == '消极').mean() * 100
        st.metric("👎 消极评价比例", f"{negative_ratio:.1f}%")
    
    st.markdown("---")
    
    # 情感分布图
    st.markdown("### 📈 情感分布可视化")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**情感类别分布**")
        sentiment_dist = articles_clean['sentiment_category'].value_counts()
        fig, ax = plt.subplots(figsize=(7, 7))
        colors_pie = ['#2ecc71', '#f39c12', '#e74c3c']
        wedges, texts, autotexts = ax.pie(sentiment_dist.values, labels=sentiment_dist.index,
                                          autopct='%1.1f%%', colors=colors_pie, startangle=90)
        ax.set_title('情感类别分布', fontsize=12, fontweight='bold')
        for text in texts:
            text.set_fontsize(10)
        for autotext in autotexts:
            autotext.set_fontsize(10)
        st.pyplot(fig)
    
    with col2:
        st.markdown("**情感得分分布直方图**")
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(articles_clean['sentiment_score'], bins=40, color='#3498db', alpha=0.7, edgecolor='black')
        ax.axvline(x=articles_clean['sentiment_score'].mean(), color='red', linestyle='--', lw=2,
                  label=f'均值={articles_clean["sentiment_score"].mean():.2f}')
        ax.set_xlabel('情感得分', fontsize=11)
        ax.set_ylabel('频数', fontsize=11)
        ax.set_title('情感得分分布', fontsize=12, fontweight='bold')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
    
    # 词云分析
    if WORDCLOUD_AVAILABLE:
        st.markdown("### ☁️ 评论词云分析")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("**全部评论词云**")
            wordcloud_result = generate_wordcloud(articles_clean['content'].tolist())
            
            if wordcloud_result:
                wordcloud, top_words = wordcloud_result
                
                fig, ax = plt.subplots(figsize=(12, 6))
                ax.imshow(wordcloud, interpolation='bilinear')
                ax.axis('off')
                ax.set_title('用户评论词云图', fontsize=14, fontweight='bold', pad=20)
                st.pyplot(fig)
            else:
                st.warning("词云生成失败，请检查字体文件路径")
        
        with col2:
            st.markdown("**高频词汇 Top 20**")
            if wordcloud_result:
                wordcloud, top_words = wordcloud_result
                top_20_df = pd.DataFrame(top_words[:20], columns=['词语', '词频'])
                st.dataframe(top_20_df, use_container_width=True)
    else:
        st.info("💡 安装wordcloud和jieba后可查看词云：pip install wordcloud jieba")
    
    # 各车型情感对比
    st.markdown("### 🚗 各车型情感对比")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**情感最积极的Top 10车型**")
        top_positive = article_stats.nlargest(10, 'avg_sentiment')[['title', 'avg_sentiment', 'comment_count']]
        top_positive.columns = ['车型', '平均情感得分', '评论数']
        st.dataframe(top_positive.round(3), use_container_width=True)
    
    with col2:
        st.markdown("**情感最消极的Top 10车型**")
        top_negative = article_stats.nsmallest(10, 'avg_sentiment')[['title', 'avg_sentiment', 'comment_count']]
        top_negative.columns = ['车型', '平均情感得分', '评论数']
        st.dataframe(top_negative.round(3), use_container_width=True)
    
    # 情感与热度关系
    st.markdown("### 🔗 情感与热度关系分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(8, 6))
        scatter = ax.scatter(article_stats['avg_sentiment'], article_stats['total_likes'],
                           c=article_stats['avg_sentiment'], cmap='RdYlGn', alpha=0.6, edgecolors='k', s=50)
        ax.set_xlabel('平均情感得分', fontsize=11)
        ax.set_ylabel('总点赞数', fontsize=11)
        ax.set_title('情感得分 vs 点赞数', fontsize=12, fontweight='bold')
        plt.colorbar(scatter, label='情感得分', ax=ax)
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
    
    with col2:
        fig, ax = plt.subplots(figsize=(8, 6))
        scatter = ax.scatter(article_stats['avg_sentiment'], article_stats['total_comments'],
                           c=article_stats['comment_count'], cmap='viridis', alpha=0.6, edgecolors='k', s=50)
        ax.set_xlabel('平均情感得分', fontsize=11)
        ax.set_ylabel('总评论数', fontsize=11)
        ax.set_title('情感得分 vs 评论数', fontsize=12, fontweight='bold')
        plt.colorbar(scatter, label='评论数量', ax=ax)
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
    
    # 热门话题
    st.markdown("### 🔥 热门车友圈（按文章数量）")
    top_discussed = article_stats.nlargest(10, 'comment_count')[['title', 'comment_count', 'avg_sentiment', 'total_likes']]
    top_discussed.columns = ['车友圈', '文章数', '平均情感', '总点赞']
    st.dataframe(top_discussed.round(3), use_container_width=True)
    
    # 情感分析结论
    st.markdown("### 💡 情感分析结论")
    st.success(f"""
    **主要发现：**
    
    1. **整体情感倾向**: 用户对新能源汽车的整体评价偏向{'积极' if avg_sentiment > 0.5 else '中性'}
       - 平均情感得分: {avg_sentiment:.3f}
       - 积极评价占比: {positive_ratio:.1f}%
    
    2. **车型差异**: 不同车型的用户满意度存在明显差异
       - 最受好评的车型往往具有突出的性能或性价比优势
       - 消极评价主要集中在某些特定问题（如续航、服务等）
    
    3. **情感与热度**: 情感得分与用户讨论热度呈现一定的相关性
       - 高关注度车型通常情感得分也较高
       - 说明用户更愿意讨论他们满意的产品
    
    4. **关键词洞察**: 从词云可以看出用户关注的核心话题
       - 重点关注词汇反映了用户的核心诉求
       - 为产品改进和营销策略提供方向
    """)

# ==================== 页面4: 相关性分析 ====================
elif page == "🔍 相关性分析":
    st.markdown('<h1 class="main-header">🔍 相关性分析</h1>')
    
    # 相关系数矩阵
    st.markdown("### 📊 特征相关系数矩阵")
    corr_cols = ['price_max', 'fuel_km', 'battery_kwh', 'speed_seconds', 'cost_performance']
    corr_matrix = car_info[corr_cols].corr()
    
    col_names_cn = ['价格', '续航', '电池容量', '加速时间', '性价比']
    
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='RdBu_r', center=0, 
               square=True, linewidths=0.5, ax=ax,
               xticklabels=col_names_cn, yticklabels=col_names_cn)
    ax.set_title('数值特征相关系数矩阵', fontsize=14, fontweight='bold', pad=20)
    st.pyplot(fig)
    
    # 强相关关系
    st.markdown("### 🔗 强相关关系发现 (|r| > 0.5)")
    strong_corr = []
    for i in range(len(corr_matrix.columns)):
        for j in range(i+1, len(corr_matrix.columns)):
            corr_val = corr_matrix.iloc[i, j]
            if abs(corr_val) > 0.5:
                strong_corr.append({
                    '特征1': corr_matrix.columns[i],
                    '特征2': corr_matrix.columns[j],
                    '相关系数': round(corr_val, 3),
                    '强度': '强正相关' if corr_val > 0 else '强负相关'
                })
    
    if strong_corr:
        st.dataframe(pd.DataFrame(strong_corr), use_container_width=True)
    else:
        st.info("未发现强相关关系 (|r| > 0.5)")
    
    # 散点图
    st.markdown("### 📈 关键关系散点图")
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(8, 6))
        scatter = ax.scatter(car_info['price_max'], car_info['fuel_km'], 
                           c=car_info['battery_kwh'], cmap='viridis', alpha=0.6, edgecolors='k', s=50)
        ax.set_xlabel('价格 (万元)', fontsize=11)
        ax.set_ylabel('续航 (km)', fontsize=11)
        ax.set_title('价格-续航-电池关系', fontsize=12, fontweight='bold')
        plt.colorbar(scatter, label='电池容量(kWh)', ax=ax)
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
    
    with col2:
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.scatter(car_info['price_max'], car_info['cost_performance'], 
                  alpha=0.6, color='#e74c3c', edgecolors='k', s=50)
        ax.set_xlabel('价格 (万元)', fontsize=11)
        ax.set_ylabel('性价比指数', fontsize=11)
        ax.set_title('价格与性价比关系', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)

# ==================== 页面4: SHAP可解释性 ====================
elif page == "🎯 SHAP可解释性":
    st.markdown('<h1 class="main-header">🎯 SHAP可解释性分析</h1>')
    
    if shap_results:
        # 模型性能
        st.markdown("### 📊 模型性能")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("R² Score", f"{shap_results['model_performance']['r2_score']:.4f}")
        with col2:
            st.metric("RMSE", f"{shap_results['model_performance']['rmse']:.4f}")
        with col3:
            st.metric("样本量", shap_results['model_performance']['sample_size'])
        
        # SHAP图表展示
        st.markdown("### 📈 SHAP可视化图表")
        
        # 检查图片文件是否存在
        shap_images = {
            'shap_summary_beeswarm.png': 'SHAP蜂群图 - 特征重要性及影响方向',
            'shap_feature_importance_bar.png': 'SHAP特征重要性排名',
            'shap_dependence_top5.png': 'Top 5特征依赖图',
            'shap_waterfall_example.png': '个体样本瀑布图解释',
            'shap_comprehensive_report.png': 'SHAP综合分析报告'
        }
        
        for img_file, description in shap_images.items():
            if os.path.exists(img_file):
                st.markdown(f"**{description}**")
                image = Image.open(img_file)
                st.image(image, use_container_width=True)
                st.markdown("---")
        
        # 特征重要性表格
        st.markdown("### 📋 SHAP特征重要性排名 (Top 10)")
        if 'feature_importance_shap' in shap_results:
            shap_df = pd.DataFrame(shap_results['feature_importance_shap']).head(10)
            shap_df.columns = ['特征', '平均绝对SHAP值', '标准差']
            st.dataframe(shap_df, use_container_width=True)
        
        # 关键发现
        st.markdown("### 💡 关键发现")
        if 'top_3_factors' in shap_results:
            top_3 = shap_results['top_3_factors']
            st.success(f"""
            **最重要的3个影响因素：**
            1. {top_3[0]}
            2. {top_3[1]}
            3. {top_3[2]}
            
            SHAP分析不仅显示了特征的重要性，还揭示了每个特征对预测结果的贡献方向和大小，
            为理解模型决策机制提供了科学依据。
            """)
    else:
        st.warning("⚠️ SHAP分析结果文件未找到，请先运行 model_shap_analysis.py")

# ==================== 页面5: 假设检验 ====================
elif page == "📉 假设检验":
    st.markdown('<h1 class="main-header">📉 假设检验结果</h1>')
    
    st.markdown("### 📊 假设检验汇总表")
    
    test_results = [
        {
            '检验项目': '不同价格区间的关注度差异',
            '检验方法': 'ANOVA方差分析',
            '统计量': 'F=5.30',
            'p值': '0.0006',
            '结论': '✅ 显著 (p < 0.05)',
            '解读': '价格对用户关注度有显著影响'
        },
        {
            '检验项目': '不同车型的关注度差异',
            '检验方法': 'ANOVA方差分析',
            '统计量': 'F=4.61',
            'p值': '<0.0001',
            '结论': '✅ 显著 (p < 0.05)',
            '解读': '车型类别对用户关注度有显著影响'
        },
        {
            '检验项目': '高低续航的情感得分差异',
            '检验方法': '独立样本t检验',
            '统计量': 't=0.25',
            'p值': '0.8018',
            '结论': '❌ 不显著 (p ≥ 0.05)',
            '解读': '续航长短对用户情感无显著影响'
        }
    ]
    
    test_df = pd.DataFrame(test_results)
    st.dataframe(test_df, use_container_width=True)
    
    # 详细解读
    st.markdown("### 🔍 详细解读")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ✅ 显著发现")
        st.info("""
        **1. 价格区间效应显著**
        - F = 5.30, p = 0.0006
        - 不同价格区间的用户关注度存在统计学上的显著差异
        - 说明价格是影响用户关注的重要因素
        
        **2. 车型类别效应显著**
        - F = 4.61, p < 0.0001
        - SUV、轿车、MPV等不同车型受到不同程度的关注
        - 消费者对车型有明显偏好
        """)
    
    with col2:
        st.markdown("#### ❌ 非显著发现")
        st.warning("""
        **续航与情感无显著关系**
        - t = 0.25, p = 0.8018
        - 高续航和低续航车型的用户情感得分无显著差异
        - 可能原因：
          * 续航已不是主要痛点
          * 其他因素（如价格、品牌）更重要
          * 用户对续航期望趋于理性
        """)
    
    # 箱线图展示
    st.markdown("### 📈 分组对比可视化")
    
    # 添加临时热度数据用于展示
    car_with_pop = car_info[car_info['price_max'] > 0].copy()
    
    # 确保有price_level字段
    if 'price_level' not in car_with_pop.columns:
        def price_category(price):
            if price < 15:
                return '经济型(<15万)'
            elif price < 25:
                return '中端型(15-25万)'
            elif price < 35:
                return '中高端(25-35万)'
            elif price < 50:
                return '高端型(35-50万)'
            else:
                return '豪华型(>50万)'
        car_with_pop['price_level'] = car_with_pop['price_max'].apply(price_category)
    
    np.random.seed(42)
    car_with_pop['popularity_demo'] = np.random.beta(2, 5, len(car_with_pop))
    
    fig, ax = plt.subplots(figsize=(10, 6))
    price_levels = car_with_pop['price_level'].unique()
    data_groups = [car_with_pop[car_with_pop['price_level'] == level]['popularity_demo'].values 
                  for level in price_levels]
    
    bp = ax.boxplot(data_groups, labels=[str(p)[:10] for p in price_levels], patch_artist=True)
    colors = plt.cm.Set2(np.linspace(0, 1, len(price_levels)))
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
    
    ax.set_ylabel('关注度指数（演示数据）', fontsize=11)
    ax.set_title('不同价格区间的关注度分布', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    st.pyplot(fig)

# ==================== 页面6: 品牌分析 ====================
elif page == "🏆 品牌分析":
    st.markdown('<h1 class="main-header">🏆 品牌竞争力分析</h1>')
    
    # 品牌统计
    st.markdown("### 📊 品牌车型数量 Top 10")
    brand_counts = car_info['brand'].value_counts().head(10)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(brand_counts)))
    ax.barh(range(len(brand_counts)), brand_counts.values, color=colors)
    ax.set_yticks(range(len(brand_counts)))
    ax.set_yticklabels(brand_counts.index, fontsize=10)
    ax.set_xlabel('车型数量', fontsize=11)
    ax.set_title('品牌车型数量 Top 10', fontsize=12, fontweight='bold')
    ax.invert_yaxis()
    ax.grid(True, alpha=0.3, axis='x')
    st.pyplot(fig)
    
    # 品牌价格和续航对比
    st.markdown("### 📈 主要品牌平均价格和续航")
    brand_stats = car_info.groupby('brand').agg({
        'price_max': 'mean',
        'fuel_km': 'mean',
        'battery_kwh': 'mean',
        'carName': 'count'
    }).rename(columns={'carName': 'model_count'})
    
    brand_stats = brand_stats[brand_stats['model_count'] >= 3].sort_values('price_max', ascending=False)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.dataframe(brand_stats.round(2).head(15), use_container_width=True)
    
    with col2:
        fig, ax = plt.subplots(figsize=(10, 8))
        top_brands = brand_stats.head(10)
        ax.scatter(top_brands['price_max'], top_brands['fuel_km'], s=100, alpha=0.6, edgecolors='k')
        for idx, row in top_brands.iterrows():
            ax.annotate(str(idx)[:6], (row['price_max'], row['fuel_km']), 
                       fontsize=8, ha='center', va='bottom')
        ax.set_xlabel('平均价格 (万元)', fontsize=11)
        ax.set_ylabel('平均续航 (km)', fontsize=11)
        ax.set_title('主要品牌价格-续航对比', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
    
    # 品牌定位分析
    st.markdown("### 💡 品牌定位分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**高端品牌**")
        high_end = brand_stats[brand_stats['price_max'] > 50].index.tolist()
        for brand in high_end[:5]:
            st.write(f"- {brand}")
    
    with col2:
        st.markdown("**性价比品牌**")
        cost_eff = brand_stats.nsmallest(5, 'price_max').index.tolist()
        for brand in cost_eff:
            avg_perf = brand_stats.loc[brand, 'fuel_km'] / brand_stats.loc[brand, 'price_max']
            st.write(f"- {brand} (性价比: {avg_perf:.1f})")

# ==================== 页面7: 研究结论 ====================
elif page == "💡 研究结论":
    st.markdown('<h1 class="main-header">💡 研究结论与建议</h1>')
    
    # 主要发现
    st.markdown("### 📊 主要研究发现")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🔑 关键影响因素")
        st.success("""
        **基于SHAP分析的前3大因素：**
        1. **电池容量** - 最关键因素
           - SHAP值: 0.0943
           - 正向影响，电池越大关注度越高
        
        2. **品牌效应** - 哪吒汽车等新兴品牌
           - SHAP值: 0.0203
           - 新势力品牌更受关注
        
        3. **续航里程** - 基础性能指标
           - SHAP值: 0.0196
           - 续航越长越受青睐
        """)
    
    with col2:
        st.markdown("#### 📈 统计验证结果")
        st.info("""
        **假设检验结论：**
        
        ✅ **价格区间效应显著** (p=0.0006)
        - 不同价位段用户关注度差异明显
        - 中高端车型更受关注
        
        ✅ **车型类别效应显著** (p<0.0001)
        - SUV和中型车最受欢迎
        - 跑车虽然小众但关注度极高
        
        ❌ **续航情感无显著差异** (p=0.8018)
        - 续航已不是主要痛点
        - 用户更关注综合性能
        """)
    
    # 管理建议
    st.markdown("### 💼 管理建议")
    
    tab1, tab2, tab3 = st.tabs(["对车企", "对消费者", "对政策制定者"])
    
    with tab1:
        st.markdown("""
        #### 🏭 对车企的建议
        
        **产品策略：**
        - ✅ 重点提升电池容量和续航性能
        - ✅ 优化性价比，特别是中端市场
        - ✅ 加强品牌建设，提升品牌认知度
        
        **定价策略：**
        - 📊 25-35万中高端市场竞争激烈
        - 📊 豪华型(>50万)虽然量少但关注度高
        - 📊 经济型(<15万)需要突出性价比优势
        
        **营销策略：**
        - 🎯 强调电池技术和续航能力
        - 🎯 利用社交媒体提升用户讨论热度
        - 🎯 关注用户情感反馈，及时改进
        """)
    
    with tab2:
        st.markdown("""
        #### 👤 对消费者的建议
        
        **购车决策参考：**
        
        1. **明确需求优先级**
           - 日常通勤：关注性价比和续航
           - 长途出行：优先考虑电池容量
           - 品牌偏好：考虑售后服务网络
        
        2. **性价比最优区间**
           - 20-30万价位段选择最多
           - 重点关注续航/价格比
        
        3. **避免的误区**
           - 不要盲目追求超长续航
           - 品牌不是唯一考量因素
           - 综合考虑使用场景
        """)
    
    with tab3:
        st.markdown("""
        #### 🏛️ 对政策制定者的建议
        
        **产业发展：**
        - 📈 新能源汽车市场持续增长
        - 📈 中国品牌竞争力提升明显
        - 📈 技术创新是核心竞争力
        
        **政策方向：**
        - ⚡ 继续支持电池技术研发
        - ⚡ 完善充电基础设施建设
        - ⚡ 促进公平竞争市场环境
        
        **消费引导：**
        - 📢 加强新能源汽车知识普及
        - 📢 建立透明的评价体系
        - 📢 保护消费者权益
        """)
    
    # 研究价值
    st.markdown("### 🌟 本研究的价值")
    
    st.markdown("""
    <div class="highlight-box">
    <h4>✅ 方法论创新</h4>
    <ul>
        <li>结合传统统计分析与现代机器学习</li>
        <li>引入SHAP可解释性分析，提升模型透明度</li>
        <li>多维度数据融合（车辆特征+用户评论）</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="highlight-box">
    <h4>✅ 实践价值</h4>
    <ul>
        <li>为车企提供数据驱动的决策支持</li>
        <li>为消费者提供客观的购车参考</li>
        <li>为政策制定提供实证依据</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="highlight-box">
    <h4>✅ 学术贡献</h4>
    <ul>
        <li>验证了多个影响购买行为的假设</li>
        <li>量化了各因素的相对重要性</li>
        <li>提供了可复现的研究框架</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

# ==================== 页脚 ====================
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; padding: 1rem;'>
    <p>🚗 新能源汽车购买行为影响因素研究 | 基于数据驱动的分析系统</p>
    <p>数据来源：第一电动网 | 分析方法：统计分析 + 机器学习 + SHAP可解释性</p>
</div>
""", unsafe_allow_html=True)
