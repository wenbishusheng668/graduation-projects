"""
基于数据驱动的新能源汽车购买行为影响因素研究
- 建模方案分析与实现建议
"""
import pandas as pd
import numpy as np
from snownlp import SnowNLP
import jieba
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("基于数据驱动的新能源汽车购买行为影响因素研究")
print("建模方案分析")
print("="*80)

# 加载数据
car_info = pd.read_csv('spiders/carInfo.csv')
car_detail = pd.read_csv('spiders/carDetail.csv')
articles = pd.read_csv('spiders/article.csv')

print(f"\n数据集概览:")
print(f"  • 汽车基本信息: {len(car_info)} 条")
print(f"  • 汽车详细配置: {len(car_detail)} 条")
print(f"  • 用户评论/文章: {len(articles)} 条")

# ==================== 核心建模方向 ====================
print("\n" + "="*80)
print("📊 针对'购买行为影响因素'的建模方案")
print("="*80)

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
研究方向一：用户关注度/热度预测模型 ⭐⭐⭐⭐⭐
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【研究问题】
哪些车辆特征会影响用户的关注度（点赞数、评论数）？

【因变量 (Y)】
- likeNum: 点赞数（反映用户喜爱程度）
- commentsLen: 评论数（反映讨论热度）
- 综合热度指数 = 标准化(点赞数) + 标准化(评论数)

【自变量 (X) - 车辆特征】
从 carInfo 和 carDetail 提取：
1. 价格因素: money (最高价、最低价、均价)
2. 性能因素: 
   - fuel: 续航里程
   - speed100: 百公里加速
   - batteryTotal: 电池容量
3. 配置因素:
   - autoPlay: 自动驾驶等级
   - OTA: OTA升级支持
   - quickly: 快充时间
4. 品牌因素: brand (从carTags提取)
5. 车型因素: car_type (轿车/SUV/MPV等)

【推荐算法】
✓ Multiple Linear Regression (多元线性回归) - 基线模型
✓ Random Forest Regressor - 捕捉非线性关系
✓ XGBoost Regressor - 处理特征交互
✓ Lasso/Ridge Regression - 特征选择

【研究价值】
- 识别影响用户关注度的关键因素
- 量化各因素的影响程度
- 为车企营销提供数据支持

【预期输出】
- 特征重要性排名
- 回归系数解释
- 可视化：各因素对热度的影响


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
研究方向二：购买意愿情感分析模型 ⭐⭐⭐⭐⭐
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【研究问题】
用户对不同车型的情感倾向如何？哪些因素影响用户满意度？

【数据处理】
对 article.content 进行情感分析：
- 使用 SnowNLP 计算情感得分 (0-1)
- 分类: 积极 (>=0.6)、中性 (0.4-0.6)、消极 (<0.4)

【因变量 (Y)】
- sentiment_score: 情感得分 (连续变量)
- sentiment_label: 情感类别 (分类变量: 积极/中性/消极)

【自变量 (X)】
1. 车辆特征 (关联 article.title 和 carInfo.carName)
2. 文本特征:
   - 评论长度
   - 关键词频率 (使用jieba分词)
3. 作者特征:
   - 是否活跃用户
   - 历史发文数量

【推荐算法】
✓ SnowNLP 情感分析 (已集成)
✓ Logistic Regression - 情感分类
✓ SVM - 文本分类
✓ BERT微调 (进阶，需要更多数据)

【主题建模辅助】
- LDA主题模型：提取评论中的热门话题
- 关键词提取：TF-IDF、TextRank

【研究价值】
- 分析用户对各品牌的满意度
- 发现用户关注的痛点
- 情感与车辆特征的关联分析

【预期输出】
- 各车型情感分布图
- 情感影响因素分析
- 热门话题词云


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
研究方向三：市场细分与用户群体聚类 ⭐⭐⭐⭐
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【研究问题】
新能源汽车市场可以分为哪些细分市场？不同群体的偏好是什么？

【方法】
无监督学习 - 聚类分析

【特征选择】
基于 carInfo 和 carDetail：
1. 价格区间
2. 续航能力
3. 性能指标 (加速、电池)
4. 配置水平 (自动驾驶、OTA)
5. 品牌定位

【推荐算法】
✓ K-Means Clustering - 主流方法
✓ DBSCAN - 发现任意形状的簇
✓ Hierarchical Clustering - 层次聚类
✓ Gaussian Mixture Model (GMM)

【研究步骤】
1. 特征标准化
2. 使用肘部法则确定最佳K值
3. 聚类分析
4. 解读每个簇的特征
5. 命名细分市场 (如: 经济型、豪华型、性能型等)

【研究价值】
- 识别不同的消费群体
- 为精准营销提供依据
- 发现市场空白点

【预期输出】
- 聚类结果可视化 (PCA降维)
- 各细分市场特征描述
- 雷达图对比不同群体


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
研究方向四：价格敏感度与性价比分析 ⭐⭐⭐⭐
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【研究问题】
用户对价格的敏感程度如何？性价比如何影响购买决策？

【构建指标】
性价比指数 = f(续航, 性能, 配置) / 价格

【分析方法】
1. 相关性分析:
   - 价格 vs 点赞数
   - 性价比 vs 评论数
   
2. 回归分析:
   - 价格对关注度的边际效应
   - 是否存在价格阈值

3. 分组比较:
   - 按价格区间分组 (<20万, 20-30万, 30-50万, >50万)
   - 比较各组的用户反馈

【推荐算法】
✓ Pearson/Spearman 相关分析
✓ Segmented Regression (分段回归)
✓ ANOVA (方差分析)

【研究价值】
- 确定最优价格区间
- 分析价格弹性
- 为定价策略提供参考


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
研究方向五：品牌竞争力综合评价模型 ⭐⭐⭐
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【研究问题】
如何综合评价各品牌的竞争力？

【评价指标体系】
1. 产品力指标:
   - 平均续航
   - 平均性能
   - 配置丰富度
   
2. 市场表现:
   - 车型数量
   - 价格覆盖范围
   
3. 用户口碑:
   - 平均情感得分
   - 平均点赞数
   - 评论活跃度

【推荐方法】
✓ AHP层次分析法 (确定权重)
✓ TOPSIS (技术排序)
✓ Entropy Weight Method (熵权法)
✓ Factor Analysis (因子分析)

【研究价值】
- 建立品牌评价模型
- 横向对比各品牌
- 发现竞争优势和劣势


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
研究方向六：购买决策影响因素的结构方程模型 (SEM) ⭐⭐⭐⭐⭐
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【研究问题】
构建购买行为的理论模型，验证假设关系

【理论框架示例】
车辆特征 → 感知价值 → 购买意愿
         ↓
      用户口碑

【变量设计】
- 外生变量: 价格、续航、性能、配置
- 中介变量: 感知价值、用户评价
- 内生变量: 购买意愿 (用热度代理)

【推荐工具】
✓ Python: statsmodels (路径分析)
✓ R: lavaan 包
✓ AMOS / SmartPLS (专业SEM软件)

【研究价值】
- 验证理论假设
- 揭示影响机制
- 学术论文常用方法

""")

# ==================== 数据准备示例 ====================
print("\n" + "="*80)
print("📝 数据准备示例 - 以研究方向一为例")
print("="*80)

# 整合数据
print("\n正在整合数据...")

# 从carTags提取品牌和车型
car_info['brand'] = car_info['carTags'].apply(lambda x: str(x).split('/')[0])
car_info['car_type'] = car_info['carTags'].apply(lambda x: str(x).split('/')[1] if len(str(x).split('/')) > 1 else '未知')

# 提取数值特征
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
            return 99.9
    except:
        return 99.9

car_info['price_max'] = car_info['money'].apply(extract_price)
car_info['fuel_km'] = car_info['fuel'].apply(extract_fuel)
car_info['battery_kwh'] = car_info['batteryTotal'].apply(extract_battery)
car_info['speed_seconds'] = car_info['speed100'].apply(extract_speed)

# 计算性价比
car_info['cost_performance'] = car_info.apply(
    lambda row: row['fuel_km'] / row['price_max'] if row['price_max'] > 0 else 0, 
    axis=1
)

print("✓ 特征工程完成")

# 关联文章数据和车辆数据
# 注意：这里需要根据title和carName进行模糊匹配
print("\n尝试关联文章和车辆数据...")

# 简化示例：统计每个车型的讨论热度
article_by_title = articles.groupby('title').agg({
    'likeNum': ['sum', 'mean', 'count'],
    'commentsLen': ['sum', 'mean'],
    'content': lambda x: x.dropna().shape[0]  # 有效评论数
}).reset_index()

article_by_title.columns = ['title', 'total_likes', 'avg_likes', 'article_count', 
                            'total_comments', 'avg_comments', 'valid_contents']

print(f"✓ 整理了 {len(article_by_title)} 个车型/车友圈的讨论数据")
print(f"\n讨论最热烈的Top 10车型:")
top_hot = article_by_title.nlargest(10, 'total_likes')[['title', 'total_likes', 'avg_likes', 'article_count']]
print(top_hot.to_string(index=False))

# ==================== 具体实现建议 ====================
print("\n" + "="*80)
print("🎯 推荐的毕业设计实施路线")
print("="*80)

print("""
阶段一：数据预处理与探索性分析 (1-2周)
├─ 数据清洗和整合
├─ 特征工程
├─ 描述性统计分析
└─ 可视化展示数据分布

阶段二：核心建模 (3-4周)
├─ 主模型：用户关注度预测 (XGBoost)
│  ├─ 特征选择
│  ├─ 模型训练
│  ├─ 模型评估
│  └─ 特征重要性分析
│
├─ 辅助模型1：情感分析 (SnowNLP + LDA)
│  ├─ 评论情感打分
│  ├─ 主题提取
│  └─ 情感与车型关联
│
└─ 辅助模型2：市场细分 (K-Means)
   ├─ 聚类分析
   ├─ 簇特征解读
   └─ 可视化展示

阶段三：深入分析 (2-3周)
├─ 影响因素综合分析
├─ 假设检验
├─ 稳健性检验
└─ 案例研究

阶段四：论文撰写 (2-3周)
├─ 研究背景与意义
├─ 文献综述
├─ 研究方法
├─ 实证分析
├─ 结论与建议
└─ 修改完善

总时长：8-12周
""")

# ==================== 代码实现优先级 ====================
print("\n" + "="*80)
print("💻 建议的代码实现优先级")
print("="*80)

print("""
优先级1 (必须实现):
✓ 1. 用户关注度预测模型 (model_popularity_prediction.py)
   - 使用XGBoost
   - 特征重要性分析
   - 完整的建模流程

✓ 2. 情感分析模块 (sentiment_analysis.py)
   - SnowNLP情感打分
   - 各车型情感分布
   - 可视化展示

优先级2 (强烈建议):
✓ 3. 市场细分聚类 (market_segmentation.py)
   - K-Means聚类
   - 肘部法则选K
   - PCA可视化

✓ 4. 数据整合与特征工程 (data_preprocessing.py)
   - 清洗数据
   - 提取特征
   - 保存处理后的数据

优先级3 (可选增强):
✓ 5. LDA主题建模 (topic_modeling.py)
✓ 6. 品牌竞争力评价 (brand_evaluation.py)
✓ 7. 结构方程模型 (sem_analysis.py)
""")

print("\n" + "="*80)
print("📚 理论基础支撑")
print("="*80)

print("""
建议在论文中引用的理论:

1. 消费者行为理论
   - Technology Acceptance Model (TAM)
   - Theory of Planned Behavior (TPB)
   
2. 影响因素框架
   - 产品属性 (价格、性能、配置)
   - 社会影响 (口碑、评价)
   - 个人偏好 (品牌忠诚度)

3. 研究方法
   - 机器学习在消费者行为研究中的应用
   - 数据驱动的决策支持

4. 新能源汽车相关研究
   - 绿色消费行为
   - 可持续交通
""")

print("\n" + "="*80)
print("✨ 创新点建议")
print("="*80)

print("""
1. 方法创新:
   - 结合机器学习和传统统计方法
   - 多模型融合分析
   
2. 数据创新:
   - 爬取真实用户评论数据
   - 多维度特征整合
   
3. 视角创新:
   - 从用户行为角度研究购买决策
   - 情感分析与传统因素结合
   
4. 应用创新:
   - 为车企提供数据驱动的营销建议
   - 建立可复用的分析框架
""")

print("\n" + "="*80)
print("需要我帮你实现哪个具体的模型？")
print("="*80)
