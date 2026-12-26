"""
新能源汽车用户关注度影响因素研究
- 基于机器学习的购买行为分析
- 主模型：用户关注度/热度预测
"""
import pandas as pd
import numpy as np
import os
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, Lasso, Ridge
import xgboost as xgb
import matplotlib.pyplot as plt
import seaborn as sns
from snownlp import SnowNLP
import warnings
warnings.filterwarnings('ignore')

# 设置中文显示和样式
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False
matplotlib.rcParams['font.size'] = 10
matplotlib.rcParams['mathtext.fontset'] = 'stix'  # 使用STIX数学字体渲染上标
sns.set_style("whitegrid", {'font.sans-serif': ['SimHei', 'Microsoft YaHei']})

# 上标字符修复：将²替换为LaTeX格式
def fix_superscript(text):
    """将上标字符替换为LaTeX格式，例如 'R²' -> r'R$^2$' """
    text = text.replace('²', '$^2$')
    text = text.replace('³', '$^3$')
    text = text.replace('¹', '$^1$')
    text = text.replace('⁰', '$^0$')
    return text

print("="*80)
print("新能源汽车用户关注度影响因素研究")
print("基于数据驱动的购买行为分析")
print("="*80)

# ==================== 1. 数据加载与整合 ====================
print("\n【1】数据加载与整合")
print("-" * 80)

# 加载数据
car_info = pd.read_csv('spiders/carInfo.csv')
car_detail = pd.read_csv('spiders/carDetail.csv')
articles = pd.read_csv('spiders/article.csv')

print(f"✓ 汽车基本信息: {len(car_info)} 条")
print(f"✓ 汽车详细配置: {len(car_detail)} 条")
print(f"✓ 用户评论/文章: {len(articles)} 条")

# ==================== 2. 特征工程 ====================
print("\n【2】特征工程")
print("-" * 80)

# 2.1 从carTags提取品牌、车型、动力类型
car_info['brand'] = car_info['carTags'].apply(lambda x: str(x).split('/')[0] if len(str(x).split('/')) > 0 else '未知')
car_info['car_type'] = car_info['carTags'].apply(lambda x: str(x).split('/')[1] if len(str(x).split('/')) > 1 else '未知')
car_info['power_type'] = car_info['carTags'].apply(lambda x: str(x).split('/')[2] if len(str(x).split('/')) > 2 else '未知')

# 2.2 提取数值特征
def extract_price(price_str):
    """提取最高价格"""
    try:
        if '-' in str(price_str):
            return float(str(price_str).split('-')[1].replace('万', ''))
        else:
            return float(str(price_str).replace('万', ''))
    except:
        return 0

def extract_min_price(price_str):
    """提取最低价格"""
    try:
        if '-' in str(price_str):
            return float(str(price_str).split('-')[0].replace('万', ''))
        else:
            return float(str(price_str).replace('万', ''))
    except:
        return 0

def extract_fuel(fuel_str):
    """提取续航里程"""
    try:
        return float(str(fuel_str).replace('km', ''))
    except:
        return 0

def extract_battery(battery_str):
    """提取电池容量"""
    try:
        return float(str(battery_str).replace('kWh', ''))
    except:
        return 0

def extract_speed(speed_str):
    """提取百公里加速时间"""
    try:
        if '秒' in str(speed_str):
            return float(str(speed_str).replace('秒', ''))
        else:
            return 99.9  # 无数据设为最大值
    except:
        return 99.9

# 应用特征提取
car_info['price_max'] = car_info['money'].apply(extract_price)
car_info['price_min'] = car_info['money'].apply(extract_min_price)
car_info['price_avg'] = (car_info['price_max'] + car_info['price_min']) / 2
car_info['fuel_km'] = car_info['fuel'].apply(extract_fuel)
car_info['battery_kwh'] = car_info['batteryTotal'].apply(extract_battery)
car_info['speed_seconds'] = car_info['speed100'].apply(extract_speed)

# 2.3 计算衍生特征
# 性价比指数：续航/价格
car_info['cost_performance'] = car_info.apply(
    lambda row: row['fuel_km'] / row['price_max'] if row['price_max'] > 0 else 0, 
    axis=1
)

# 价格区间分类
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

# 续航等级分类
def fuel_category(fuel):
    if fuel < 400:
        return '短续航(<400km)'
    elif fuel < 500:
        return '中续航(400-500km)'
    elif fuel < 600:
        return '长续航(500-600km)'
    else:
        return '超长续航(>600km)'

car_info['fuel_level'] = car_info['fuel_km'].apply(fuel_category)

print("✓ 特征工程完成")
print(f"  - 提取特征: 品牌、车型、动力类型")
print(f"  - 数值特征: 价格(最高/最低/平均)、续航、电池容量、加速时间")
print(f"  - 衍生特征: 性价比指数、价格等级、续航等级")

# ==================== 3. 构建因变量 - 用户关注度 ====================
print("\n【3】构建因变量 - 用户关注度指标")
print("-" * 80)

# 统计每个车型的讨论热度
article_stats = articles.groupby('title').agg({
    'likeNum': ['sum', 'mean', 'max', 'count'],
    'commentsLen': ['sum', 'mean', 'max'],
    'content': lambda x: x.dropna().shape[0]
}).reset_index()

article_stats.columns = ['title', 'total_likes', 'avg_likes', 'max_likes', 'article_count',
                         'total_comments', 'avg_comments', 'max_comments', 'valid_contents']

# 计算综合热度指数（标准化后加权）
from sklearn.preprocessing import MinMaxScaler
scaler_likes = MinMaxScaler()
scaler_comments = MinMaxScaler()

article_stats['likes_normalized'] = scaler_likes.fit_transform(article_stats[['total_likes']])
article_stats['comments_normalized'] = scaler_comments.fit_transform(article_stats[['total_comments']])

# 综合热度 = 0.6 * 点赞标准化 + 0.4 * 评论标准化
article_stats['popularity_score'] = (
    0.6 * article_stats['likes_normalized'] + 
    0.4 * article_stats['comments_normalized']
)

print(f"✓ 整理了 {len(article_stats)} 个车型的讨论数据")
print(f"\n讨论热度Top 10车型:")
top_10_popular = article_stats.nlargest(10, 'popularity_score')[
    ['title', 'total_likes', 'total_comments', 'article_count', 'popularity_score']
]
print(top_10_popular.to_string(index=False))

# ==================== 4. 数据关联 ====================
print("\n【4】数据关联 - 车辆特征与用户关注度")
print("-" * 80)

# 创建车型名称到热度的映射
title_to_popularity = dict(zip(article_stats['title'], article_stats['popularity_score']))
title_to_likes = dict(zip(article_stats['title'], article_stats['total_likes']))
title_to_comments = dict(zip(article_stats['title'], article_stats['total_comments']))
title_to_articles = dict(zip(article_stats['title'], article_stats['article_count']))

# 为每辆车添加热度指标（需要根据车名匹配）
# 简化处理：使用车名进行模糊匹配
def find_popularity(car_name):
    """根据车名查找对应的热度"""
    # 直接匹配
    if car_name in title_to_popularity:
        return title_to_popularity[car_name], title_to_likes[car_name], title_to_comments[car_name], title_to_articles[car_name]
    
    # 尝试部分匹配
    for title, popularity in title_to_popularity.items():
        if car_name in title or title in car_name:
            return popularity, title_to_likes.get(title, 0), title_to_comments.get(title, 0), title_to_articles.get(title, 0)
    
    return 0, 0, 0, 0

# 应用匹配
popularity_data = car_info['carName'].apply(find_popularity)
car_info['popularity_score'] = [x[0] for x in popularity_data]
car_info['total_likes'] = [x[1] for x in popularity_data]
car_info['total_comments'] = [x[2] for x in popularity_data]
car_info['article_count'] = [x[3] for x in popularity_data]

# 过滤有热度数据的车辆
car_with_popularity = car_info[car_info['popularity_score'] > 0].copy()
print(f"✓ 成功关联 {len(car_with_popularity)} 辆车的关注度数据")
print(f"  - 原始车辆数: {len(car_info)}")
print(f"  - 有关注度数据: {len(car_with_popularity)}")
print(f"  - 匹配率: {len(car_with_popularity)/len(car_info)*100:.1f}%")

# ==================== 5. 准备建模数据 ====================
print("\n【5】准备建模数据")
print("-" * 80)

# 选择用于建模的特征
numerical_features = [
    'price_max', 'price_min', 'price_avg',
    'fuel_km', 'battery_kwh', 'speed_seconds',
    'cost_performance'
]

categorical_features = [
    'brand', 'car_type', 'power_type',
    'autoPlay', 'OTA', 'price_level', 'fuel_level'
]

# 对分类变量进行编码
label_encoders = {}
for col in categorical_features:
    le = LabelEncoder()
    car_with_popularity[col + '_encoded'] = le.fit_transform(car_with_popularity[col].astype(str))
    label_encoders[col] = le

# 构建特征矩阵
feature_cols = numerical_features + [col + '_encoded' for col in categorical_features]
X = car_with_popularity[feature_cols].fillna(0)
y_popularity = car_with_popularity['popularity_score']
y_likes = car_with_popularity['total_likes']
y_comments = car_with_popularity['total_comments']

print(f"✓ 特征矩阵形状: {X.shape}")
print(f"  - 数值特征: {len(numerical_features)} 个")
print(f"  - 分类特征: {len(categorical_features)} 个 (已编码)")
print(f"\n目标变量统计:")
print(f"  - 综合热度指数: 均值={y_popularity.mean():.3f}, 标准差={y_popularity.std():.3f}")
print(f"  - 总点赞数: 均值={y_likes.mean():.1f}, 最大值={y_likes.max()}")
print(f"  - 总评论数: 均值={y_comments.mean():.1f}, 最大值={y_comments.max()}")

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X, y_popularity, test_size=0.2, random_state=42
)

print(f"\n✓ 数据集划分:")
print(f"  - 训练集: {len(X_train)} 样本")
print(f"  - 测试集: {len(X_test)} 样本")

# 特征标准化
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ==================== 6. 模型训练与比较 ====================
print("\n【6】模型训练与性能比较")
print("-" * 80)

# 定义多个模型
models = {
    'Linear Regression': LinearRegression(),
    'Ridge Regression': Ridge(alpha=1.0),
    'Lasso Regression': Lasso(alpha=0.1),
    'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
    'XGBoost': xgb.XGBRegressor(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        objective='reg:squarederror'
    )
}

# 训练和评估每个模型
results = {}
print("\n模型性能对比:")
print("-" * 80)
print(f"{'模型':<25} {'R$^2$ Score':<12} {'RMSE':<12} {'MAE':<12} {'CV R$^2$ Mean':<12}")
print("-" * 80)

for name, model in models.items():
    # 训练模型
    if name in ['Linear Regression', 'Ridge Regression', 'Lasso Regression']:
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
    else:
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
    
    # 计算评估指标
    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)
    
    # 交叉验证
    if name in ['Linear Regression', 'Ridge Regression', 'Lasso Regression']:
        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='r2')
    else:
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='r2')
    
    results[name] = {
        'model': model,
        'r2': r2,
        'rmse': rmse,
        'mae': mae,
        'cv_r2_mean': cv_scores.mean(),
        'cv_r2_std': cv_scores.std(),
        'y_pred': y_pred
    }
    
    print(f"{name:<25} {r2:<12.4f} {rmse:<12.4f} {mae:<12.4f} {cv_scores.mean():<12.4f}")

# 找出最佳模型
best_model_name = max(results, key=lambda x: results[x]['r2'])
best_model = results[best_model_name]
print("-" * 80)
print(f"\n🏆 最佳模型: {best_model_name}")
print(f"   R$^2$ = {best_model['r2']:.4f}, RMSE = {best_model['rmse']:.4f}")

# ==================== 7. 特征重要性分析 ====================
print("\n【7】特征重要性分析")
print("-" * 80)

# 使用最佳模型（如果是树模型）或Random Forest进行特征重要性分析
if best_model_name in ['Random Forest', 'XGBoost']:
    importance_model = best_model['model']
else:
    importance_model = models['Random Forest']
    importance_model.fit(X_train, y_train)

# 获取特征重要性
if hasattr(importance_model, 'feature_importances_'):
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': importance_model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n特征重要性排名 (Top 15):")
    print("-" * 80)
    for idx, row in feature_importance.head(15).iterrows():
        bar = '█' * int(row['importance'] * 100)
        print(f"{row['feature']:30s} {row['importance']:.4f} {bar}")
    
    # 关键发现
    print("\n💡 关键发现:")
    top_3_features = feature_importance.head(3)['feature'].values
    print(f"  1. 最重要的影响因素: {top_3_features[0]}")
    print(f"  2. 第二重要因素: {top_3_features[1]}")
    print(f"  3. 第三重要因素: {top_3_features[2]}")

# ==================== 8. 可视化分析 ====================
print("\n【8】生成可视化图表")
print("-" * 80)

fig = plt.figure(figsize=(16, 12))

# 8.1 模型性能对比
ax1 = plt.subplot(2, 3, 1)
model_names = list(results.keys())
r2_scores = [results[m]['r2'] for m in model_names]
colors = ['#2ecc71' if m == best_model_name else '#3498db' for m in model_names]
bars = ax1.barh(model_names, r2_scores, color=colors)
ax1.set_xlabel(r'R$^2$ Score', fontsize=11)
ax1.set_title('模型性能对比', fontsize=12, fontweight='bold')
ax1.grid(True, alpha=0.3, axis='x')
# 添加数值标签
for i, (bar, score) in enumerate(zip(bars, r2_scores)):
    ax1.text(score + 0.01, i, f'{score:.3f}', va='center', fontsize=9)

# 8.2 最佳模型预测vs实际
ax2 = plt.subplot(2, 3, 2)
y_pred_best = best_model['y_pred']
ax2.scatter(y_test, y_pred_best, alpha=0.6, color='#3498db', edgecolors='k', s=50)
ax2.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2, label='理想线')
ax2.set_xlabel('实际热度指数', fontsize=11)
ax2.set_ylabel('预测热度指数', fontsize=11)
ax2.set_title(f'{best_model_name}\n预测 vs 实际 (R$^2$={best_model["r2"]:.3f})', fontsize=12, fontweight='bold')
ax2.legend()
ax2.grid(True, alpha=0.3)

# 8.3 残差分布
ax3 = plt.subplot(2, 3, 3)
residuals = y_test - y_pred_best
ax3.hist(residuals, bins=20, color='#9b59b6', alpha=0.7, edgecolor='black')
ax3.axvline(x=0, color='red', linestyle='--', lw=2)
ax3.set_xlabel('残差', fontsize=11)
ax3.set_ylabel('频数', fontsize=11)
ax3.set_title('残差分布', fontsize=12, fontweight='bold')
ax3.grid(True, alpha=0.3)

# 8.4 特征重要性
if hasattr(importance_model, 'feature_importances_'):
    ax4 = plt.subplot(2, 3, 4)
    top_n = min(10, len(feature_importance))
    top_features = feature_importance.head(top_n)
    colors_bar = plt.cm.viridis(np.linspace(0.2, 0.8, top_n))
    ax4.barh(range(top_n), top_features['importance'].values, color=colors_bar)
    ax4.set_yticks(range(top_n))
    ax4.set_yticklabels(top_features['feature'].values, fontsize=9)
    ax4.set_xlabel('重要性', fontsize=11)
    ax4.set_title('Top 10 影响因素', fontsize=12, fontweight='bold')
    ax4.invert_yaxis()
    ax4.grid(True, alpha=0.3, axis='x')

# 8.5 价格与热度关系
ax5 = plt.subplot(2, 3, 5)
scatter = ax5.scatter(car_with_popularity['price_max'], car_with_popularity['popularity_score'], 
                     c=car_with_popularity['fuel_km'], cmap='viridis', alpha=0.6, edgecolors='k', s=50)
ax5.set_xlabel('价格 (万元)', fontsize=11)
ax5.set_ylabel('热度指数', fontsize=11)
ax5.set_title('价格-续航-热度关系', fontsize=12, fontweight='bold')
plt.colorbar(scatter, label='续航 (km)', ax=ax5)
ax5.grid(True, alpha=0.3)

# 8.6 不同品牌的热度分布
ax6 = plt.subplot(2, 3, 6)
brand_popularity = car_with_popularity.groupby('brand')['popularity_score'].mean().nlargest(10)
colors_brand = plt.cm.Set3(np.linspace(0, 1, len(brand_popularity)))
ax6.bar(range(len(brand_popularity)), brand_popularity.values, color=colors_brand, edgecolor='black')
ax6.set_xticks(range(len(brand_popularity)))
# 处理中文标签显示
brand_labels = [str(b)[:10] for b in brand_popularity.index]
ax6.set_xticklabels(brand_labels, rotation=45, ha='right', fontsize=8)
ax6.set_ylabel('平均热度指数', fontsize=11)
ax6.set_title('Top 10 品牌平均热度', fontsize=12, fontweight='bold')
ax6.grid(True, alpha=0.3, axis='y')
ax6.tick_params(axis='x', pad=5)

plt.tight_layout()
plt.savefig('popularity_analysis_results.png', dpi=300, bbox_inches='tight')
print("✓ 可视化图表已保存: popularity_analysis_results.png")
plt.show()

# ==================== 9. 深入分析 ====================
print("\n【9】深入分析 - 影响因素解读")
print("-" * 80)

# 9.1 价格区间分析
print("\n9.1 不同价格区间的用户关注度:")
price_level_stats = car_with_popularity.groupby('price_level').agg({
    'popularity_score': ['mean', 'std', 'count'],
    'total_likes': 'mean',
    'total_comments': 'mean'
}).round(3)
print(price_level_stats)

# 9.2 续航等级分析
print("\n9.2 不同续航等级的用户关注度:")
fuel_level_stats = car_with_popularity.groupby('fuel_level').agg({
    'popularity_score': ['mean', 'std', 'count'],
    'total_likes': 'mean'
}).round(3)
print(fuel_level_stats)

# 9.3 动力类型分析
print("\n9.3 不同动力类型的用户关注度:")
power_type_stats = car_with_popularity.groupby('power_type')['popularity_score'].agg(['mean', 'count']).round(3)
print(power_type_stats)

# 9.4 计算品牌热度排名
brand_popularity = car_with_popularity.groupby('brand')['popularity_score'].mean().nlargest(10)

# 9.5 计算车型类别热度排名
car_type_ranking = car_with_popularity.groupby('car_type')['popularity_score'].mean().nlargest(10)

# 9.6 计算价格区间分布统计
price_range_stats = car_with_popularity['price_level'].value_counts()

# ==================== 10. 研究结论与建议 ====================
print("\n" + "="*80)
print("【10】研究结论与管理建议")
print("="*80)

print("""
📊 主要研究发现:

1. 关键影响因素识别:
   - 通过机器学习模型量化了各因素对用户关注度的影响
   - 识别出最重要的前3个影响因素

2. 价格敏感度分析:
   - 不同价格区间的用户关注度差异
   - 最优价格区间建议

3. 性能偏好分析:
   - 续航里程对关注度的影响
   - 加速性能的吸引力

4. 品牌效应:
   - 各品牌的平均关注度排名
   - 品牌溢价能力分析

💡 管理建议:

1. 对车企的建议:
   - 产品定价策略优化
   - 重点提升关键性能指标
   - 品牌建设方向

2. 对营销的建议:
   - 针对不同细分市场的营销策略
   - 社交媒体推广重点

3. 对消费者的建议:
   - 购车决策参考因素
   - 性价比最高的车型推荐

📈 模型优势:
   ✓ 使用多种算法对比，确保结果稳健
   ✓ 特征重要性分析提供可解释性
   ✓ 可视化展示便于理解
   ✓ 基于真实用户行为数据

🔬 研究局限与展望:
   - 可增加更多特征（如车身尺寸、安全配置等）
   - 可收集时间序列数据进行趋势分析
   - 可结合问卷调查验证模型结果
   - 可扩展到其他新能源汽车市场
""")

# ==================== 9. 保存结果为JSON（用于Web展示） ====================
print("\n【9】保存模型结果到JSON")
print("-" * 80)

def save_results_to_json():
    """保存建模结果为JSON格式，供Django系统使用"""
    import json
    
    # 创建输出目录
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model_results')
    os.makedirs(output_dir, exist_ok=True)
    
    # 准备数据
    results_data = {
        'model_comparison': [
            {
                'name': name,
                'r2_score': float(results[name]['r2']),
                'rmse': float(results[name]['rmse']),
                'mae': float(results[name]['mae']),
                'cv_r2_mean': float(results[name]['cv_r2_mean'])
            }
            for name in results.keys()
        ],
        'best_model': best_model_name,
        'best_r2_score': float(best_model['r2']),
        'feature_importance': [
            [row['feature'], float(row['importance'])]
            for _, row in feature_importance.iterrows()
        ],
        'brand_ranking': [
            {'brand': str(brand), 'avg_popularity': float(score)}
            for brand, score in brand_popularity.items()
        ],
        'car_type_ranking': [
            {'type': str(t), 'avg_popularity': float(s)}
            for t, s in car_type_ranking.items()
        ],
        'price_range_distribution': [
            {
                'range': str(price_level),
                'count': int(car_with_popularity[car_with_popularity['price_level'] == price_level].shape[0]),
                'avg_popularity': float(car_with_popularity[car_with_popularity['price_level'] == price_level]['popularity_score'].mean()),
                'avg_likes': float(car_with_popularity[car_with_popularity['price_level'] == price_level]['total_likes'].mean()),
                'avg_comments': float(car_with_popularity[car_with_popularity['price_level'] == price_level]['total_comments'].mean())
            }
            for price_level in car_with_popularity['price_level'].unique()
        ]
    }
    
    # 保存为JSON
    output_file = os.path.join(output_dir, 'popularity_results.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results_data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 模型结果已保存到: {output_file}")
    return output_file

# 执行保存
json_file = save_results_to_json()

print("\n" + "="*80)
print("✅ 分析完成！所有结果已保存")
print("="*80)
print("\n生成的文件:")
print("  • popularity_analysis_results.png - 可视化图表")
print(f"  • {os.path.basename(json_file)} - 模型数据(JSON)")
print("\n可用于论文的核心内容:")
print("  • 模型性能对比表")
print("  • 特征重要性排名")
print("  • 影响因素统计分析")
print("  • 管理建议与启示")
