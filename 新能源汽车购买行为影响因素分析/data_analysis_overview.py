"""
新能源汽车数据探索性分析 (EDA)
展示数据结构、特征分布和可用的模型分析方向
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import jieba
from snownlp import SnowNLP
import warnings
warnings.filterwarnings('ignore')

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

print("="*80)
print("新能源汽车数据集探索性分析报告")
print("="*80)

# ==================== 1. 加载数据 ====================
print("\n【1】数据加载与概览")
print("-" * 80)

car_info = pd.read_csv('spiders/carInfo.csv')
car_detail = pd.read_csv('spiders/carDetail.csv')
articles = pd.read_csv('spiders/article.csv')

print(f"✓ 汽车基本信息: {car_info.shape[0]} 条记录, {car_info.shape[1]} 个特征")
print(f"✓ 汽车详细配置: {car_detail.shape[0]} 条记录, {car_detail.shape[1]} 个特征")
print(f"✓ 文章/评论数据: {articles.shape[0]} 条记录, {articles.shape[1]} 个特征")

# ==================== 2. 数据特征分析 ====================
print("\n【2】数据特征详解")
print("-" * 80)

print("\n2.1 汽车基本信息特征 (carInfo):")
print("   - carName: 汽车名称")
print("   - carTags: 标签 (品牌/车型/动力类型)")
print("   - totalTags: 总标签 (智能汽车/在售等)")
print("   - money: 价格范围 (如: 30.80-40.80万)")
print("   - quickly: 快充时间")
print("   - speed100: 百公里加速时间")
print("   - OTA: OTA升级支持")
print("   - batteryTotal: 电池容量")
print("   - autoPlay: 自动驾驶等级")
print("   - fuel: 续航里程")

print("\n2.2 汽车详细配置特征 (carDetail):")
print("   - carName: 具体车型配置名称")
print("   - fuel: 续航里程")
print("   - batteryTotal: 电池容量")
print("   - money: 价格")
print("   - configuration: 配置信息 (电机类型/驱动方式)")
print("   - tags: 标签")
print("   - c_id: 车系ID")

print("\n2.3 文章/评论数据特征 (article):")
print("   - title: 文章标题/车友圈名称")
print("   - content: 文章内容/评论")
print("   - likeNum: 点赞数")
print("   - commentsLen: 评论数")
print("   - authorName: 作者名称")

# ==================== 3. 数据质量检查 ====================
print("\n【3】数据质量检查")
print("-" * 80)

print(f"\n缺失值统计:")
print(f"  carInfo: {car_info.isnull().sum().sum()} 个缺失值")
print(f"  carDetail: {car_detail.isnull().sum().sum()} 个缺失值")
print(f"  article: {articles.isnull().sum().sum()} 个缺失值 (content有{articles['content'].isnull().sum()}个)")

# ==================== 4. 关键特征统计分析 ====================
print("\n【4】关键特征统计分析")
print("-" * 80)

# 4.1 价格分析
print("\n4.1 价格分布分析:")
def extract_price(price_str):
    """从价格字符串中提取数值"""
    try:
        if '-' in str(price_str):
            return float(str(price_str).split('-')[1].replace('万', ''))
        else:
            return float(str(price_str).replace('万', ''))
    except:
        return 0

car_info['price_max'] = car_info['money'].apply(extract_price)
print(f"  最高价格: {car_info['price_max'].max():.2f} 万")
print(f"  最低价格: {car_info['price_max'].min():.2f} 万")
print(f"  平均价格: {car_info['price_max'].mean():.2f} 万")
print(f"  中位数价格: {car_info['price_max'].median():.2f} 万")

# 4.2 续航分析
print("\n4.2 续航里程分析:")
def extract_fuel(fuel_str):
    """提取续航里程"""
    try:
        return float(str(fuel_str).replace('km', ''))
    except:
        return 0

car_info['fuel_km'] = car_info['fuel'].apply(extract_fuel)
print(f"  最长续航: {car_info['fuel_km'].max():.0f} km")
print(f"  最短续航: {car_info['fuel_km'].min():.0f} km")
print(f"  平均续航: {car_info['fuel_km'].mean():.0f} km")

# 4.3 电池容量分析
print("\n4.3 电池容量分析:")
def extract_battery(battery_str):
    """提取电池容量"""
    try:
        return float(str(battery_str).replace('kWh', ''))
    except:
        return 0

car_info['battery_kwh'] = car_info['batteryTotal'].apply(extract_battery)
print(f"  最大电池: {car_info['battery_kwh'].max():.1f} kWh")
print(f"  最小电池: {car_info['battery_kwh'].min():.1f} kWh")
print(f"  平均电池: {car_info['battery_kwh'].mean():.1f} kWh")

# 4.4 加速性能分析
print("\n4.4 百公里加速分析:")
def extract_speed(speed_str):
    """提取加速时间"""
    try:
        if '秒' in str(speed_str):
            return float(str(speed_str).replace('秒', ''))
        else:
            return 99.9  # 无数据设为最大值
    except:
        return 99.9

car_info['speed_seconds'] = car_info['speed100'].apply(extract_speed)
valid_speed = car_info[car_info['speed_seconds'] < 50]
print(f"  最快加速: {valid_speed['speed_seconds'].min():.1f} 秒")
print(f"  最慢加速: {valid_speed['speed_seconds'].max():.1f} 秒")
print(f"  平均加速: {valid_speed['speed_seconds'].mean():.1f} 秒")

# 4.5 品牌/车型分布
print("\n4.5 品牌分布 (Top 10):")
brands = car_info['carTags'].apply(lambda x: str(x).split('/')[0]).value_counts().head(10)
for brand, count in brands.items():
    print(f"  {brand}: {count} 款")

# 4.6 动力类型分布
print("\n4.6 动力类型分布:")
power_types = car_info['carTags'].apply(lambda x: str(x).split('/')[2] if len(str(x).split('/')) > 2 else '未知').value_counts()
for ptype, count in power_types.items():
    print(f"  {ptype}: {count} 款")

# 4.7 自动驾驶等级分布
print("\n4.7 自动驾驶等级分布:")
auto_levels = car_info['autoPlay'].value_counts()
for level, count in auto_levels.items():
    print(f"  {level}: {count} 款")

# ==================== 5. 文本数据分析 ====================
print("\n【5】文本数据分析")
print("-" * 80)

# 5.1 情感分析示例
print("\n5.1 评论情感分析示例:")
valid_articles = articles.dropna(subset=['content'])
sample_comments = valid_articles['content'].head(10)

positive_count = 0
negative_count = 0

for comment in sample_comments:
    try:
        sentiment = SnowNLP(str(comment)).sentiments
        if sentiment >= 0.5:
            positive_count += 1
            print(f"  ✓ 积极 ({sentiment:.2f}): {str(comment)[:30]}...")
        else:
            negative_count += 1
            print(f"  ✗ 消极 ({sentiment:.2f}): {str(comment)[:30]}...")
    except:
        continue

print(f"\n  样本统计: 积极 {positive_count} 条, 消极 {negative_count} 条")

# 5.2 热门话题
print("\n5.2 热门车友圈 (按文章数量):")
title_counts = articles['title'].value_counts().head(10)
for title, count in title_counts.items():
    print(f"  {title}: {count} 篇文章")

# ==================== 6. 推荐的模型分析方向 ====================
print("\n" + "="*80)
print("【6】推荐的模型分析方向")
print("="*80)

print("""
📊 一、回归预测类模型

1. 新能源汽车价格预测模型
   - 目标: 根据车辆特征预测价格
   - 特征: 品牌、续航、电池容量、加速性能、自动驾驶等级等
   - 算法推荐: 
     * Linear Regression (基线)
     * Random Forest Regressor
     * XGBoost Regressor
     * Gradient Boosting
   
2. 续航里程预测模型
   - 目标: 根据电池容量等特征预测续航
   - 特征: 电池容量、车型、车重(如有)、电机类型等
   - 算法推荐:
     * Linear Regression
     * SVR (Support Vector Regression)
     * Random Forest

3. 充电时间预测模型
   - 目标: 预测快充时间
   - 特征: 电池容量、充电功率等


📈 二、分类模型

4. 自动驾驶等级分类
   - 目标: 根据价格和配置预测自动驾驶等级
   - 算法推荐:
     * Logistic Regression
     * Decision Tree
     * Random Forest Classifier
     * SVM

5. 车型分类 (轿车/SUV/MPV等)
   - 目标: 根据特征自动分类车型
   - 算法推荐:
     * Naive Bayes
     * Random Forest
     * XGBoost


🎯 三、聚类分析

6. 新能源汽车市场细分
   - 目标: 将车型分为不同档次/类别
   - 特征: 价格、续航、性能等
   - 算法推荐:
     * K-Means Clustering
     * DBSCAN
     * Hierarchical Clustering

7. 用户群体聚类
   - 目标: 根据评论行为聚类用户
   - 特征: 点赞数、评论数、活跃度等


💬 四、自然语言处理 (NLP)

8. 评论情感分析
   - 目标: 分析用户对不同车型的情感倾向
   - 方法:
     * SnowNLP (已集成)
     * jieba分词 + 情感词典
     * BERT情感分类 (进阶)
   
9. 主题建模
   - 目标: 从评论中提取热门话题
   - 算法推荐:
     * LDA (Latent Dirichlet Allocation)
     * NMF (Non-negative Matrix Factorization)

10. 关键词提取
    - 目标: 提取每款车型的关键词
    - 方法:
      * TF-IDF
      * TextRank
      * jieba关键词提取


🔍 五、推荐系统

11. 基于内容的推荐
    - 目标: 根据用户浏览历史推荐相似车型
    - 方法:
      * 余弦相似度
      * 协同过滤
    
12. 混合推荐系统
    - 结合内容推荐和协同过滤
    - 已有model/index.py中的推荐逻辑


📊 六、可视化分析

13. 价格-性能关系图
    - 散点图展示价格与续航/加速的关系
    
14. 品牌竞争力雷达图
    - 多维度对比各品牌
    
15. 市场趋势时间序列分析
    - 如果有时间数据，可分析趋势


🎓 七、毕业设计建议方向

⭐ 强烈推荐组合:
1. 价格预测模型 (XGBoost) + 特征重要性分析
2. 评论情感分析 + 主题建模 (LDA)
3. 车型聚类分析 + 可视化展示
4. 个性化推荐系统优化

这些方向既有技术深度，又有实际应用价值，非常适合毕业设计！
""")

# ==================== 7. 数据导出建议 ====================
print("\n【7】数据预处理建议")
print("-" * 80)
print("""
进行模型分析前需要:

1. 数据清洗:
   - 处理缺失值 (article.content有179个缺失)
   - 统一数据格式 (价格、续航等单位)
   - 去除异常值

2. 特征工程:
   - 从carTags提取: 品牌、车型、动力类型
   - 从configuration提取: 电机数量、驱动方式
   - 计算性价比指标 (续航/价格)
   - 编码分类变量 (One-Hot Encoding)

3. 数据整合:
   - 合并carInfo和carDetail
   - 关联文章数据和车型数据

4. 保存为建模格式:
   - 导出为CSV或Excel
   - 或直接使用DataFrame进行建模
""")

print("\n" + "="*80)
print("分析完成！如需生成可视化图表或进行具体建模，请告诉我。")
print("="*80)
