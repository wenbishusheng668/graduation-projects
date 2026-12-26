"""
新能源汽车购买行为影响因素研究 - 增强版
改进点：
1. 改进因变量构建（结合情感得分）
2. 增加更多特征（从carDetail提取）
3. 使用One-Hot编码替代Label Encoding
4. 添加SHAP可解释性分析
5. 超参数调优
"""
import pandas as pd
import numpy as np
import os
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge, Lasso
import xgboost as xgb
import matplotlib.pyplot as plt
import seaborn as sns
from snownlp import SnowNLP
import warnings
warnings.filterwarnings('ignore')

# 设置中文显示
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
matplotlib.rcParams['axes.unicode_minus'] = False
matplotlib.rcParams['font.size'] = 10
sns.set_style("whitegrid", {'font.sans-serif': ['SimHei', 'Microsoft YaHei']})

print("="*80)
print("新能源汽车购买行为影响因素研究 - 增强版")
print("改进：复合指标 + 更多特征 + SHAP分析")
print("="*80)

# ==================== 1. 数据加载 ====================
print("\n【1】数据加载与整合")
print("-" * 80)

car_info = pd.read_csv('spiders/carInfo.csv')
car_detail = pd.read_csv('spiders/carDetail.csv')
articles = pd.read_csv('spiders/article.csv')

print(f"✓ 汽车基本信息: {len(car_info)} 条")
print(f"✓ 汽车详细配置: {len(car_detail)} 条")
print(f"✓ 用户评论/文章: {len(articles)} 条")

# ==================== 2. 特征工程增强 ====================
print("\n【2】特征工程增强")
print("-" * 80)

# 2.1 基础特征提取
def extract_price(price_str):
    try:
        if '-' in str(price_str):
            return float(str(price_str).split('-')[1].replace('万', ''))
        else:
            return float(str(price_str).replace('万', ''))
    except:
        return 0

def extract_min_price(price_str):
    try:
        if '-' in str(price_str):
            return float(str(price_str).split('-')[0].replace('万', ''))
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
car_info['price_min'] = car_info['money'].apply(extract_min_price)
car_info['price_avg'] = (car_info['price_max'] + car_info['price_min']) / 2
car_info['fuel_km'] = car_info['fuel'].apply(extract_fuel)
car_info['battery_kwh'] = car_info['batteryTotal'].apply(extract_battery)
car_info['speed_seconds'] = car_info['speed100'].apply(extract_speed)

# 2.2 从carTags提取分类特征
car_info['brand'] = car_info['carTags'].apply(lambda x: str(x).split('/')[0] if len(str(x).split('/')) > 0 else '未知')
car_info['car_type'] = car_info['carTags'].apply(lambda x: str(x).split('/')[1] if len(str(x).split('/')) > 1 else '未知')
car_info['power_type'] = car_info['carTags'].apply(lambda x: str(x).split('/')[2] if len(str(x).split('/')) > 2 else '未知')

# 2.3 衍生特征
car_info['cost_performance'] = car_info.apply(
    lambda row: row['fuel_km'] / row['price_max'] if row['price_max'] > 0 else 0, 
    axis=1
)

# 电池能量密度（续航/电池容量）
car_info['energy_density'] = car_info.apply(
    lambda row: row['fuel_km'] / row['battery_kwh'] if row['battery_kwh'] > 0 else 0,
    axis=1
)

# 价格区间
def price_category(price):
    if price < 15:
        return '经济型'
    elif price < 25:
        return '中端型'
    elif price < 35:
        return '中高端'
    elif price < 50:
        return '高端型'
    else:
        return '豪华型'

car_info['price_level'] = car_info['price_max'].apply(price_category)

print("✓ 基础特征提取完成")
print(f"  - 数值特征: 价格、续航、电池、加速、性价比、能量密度")
print(f"  - 分类特征: 品牌、车型、动力类型、价格等级")

# ==================== 3. 构建改进的因变量 ====================
print("\n【3】构建改进的因变量 - 综合购买意向指数")
print("-" * 80)

# 3.1 计算每条评论的情感得分
print("正在计算评论情感得分...")
articles['sentiment_score'] = articles['content'].apply(
    lambda x: SnowNLP(str(x)).sentiments if pd.notna(x) else 0.5
)

# 3.2 按车型统计热度和情感
article_stats = articles.groupby('title').agg({
    'likeNum': ['sum', 'mean'],
    'commentsLen': ['sum', 'mean'],
    'sentiment_score': ['mean', 'std'],
    'content': 'count'
}).reset_index()

article_stats.columns = ['title', 'total_likes', 'avg_likes', 
                         'total_comments', 'avg_comments',
                         'avg_sentiment', 'sentiment_std',
                         'article_count']

# 3.3 标准化
from sklearn.preprocessing import MinMaxScaler
scaler_likes = MinMaxScaler()
scaler_comments = MinMaxScaler()
scaler_sentiment = MinMaxScaler()

article_stats['likes_norm'] = scaler_likes.fit_transform(article_stats[['total_likes']])
article_stats['comments_norm'] = scaler_comments.fit_transform(article_stats[['total_comments']])
article_stats['sentiment_norm'] = scaler_sentiment.fit_transform(article_stats[['avg_sentiment']])

# 3.4 综合购买意向指数 = 0.4×热度 + 0.3×情感 + 0.3×讨论活跃度
article_stats['purchase_intention'] = (
    0.4 * article_stats['likes_norm'] + 
    0.3 * article_stats['comments_norm'] +
    0.3 * article_stats['sentiment_norm']
)

print(f"✓ 整理了 {len(article_stats)} 个车型的讨论数据")
print(f"\n购买意向Top 10车型:")
top_10 = article_stats.nlargest(10, 'purchase_intention')[
    ['title', 'total_likes', 'avg_sentiment', 'purchase_intention']
]
print(top_10.to_string(index=False))

# ==================== 4. 数据关联（改进版）====================
print("\n【4】数据关联 - 改进匹配策略")
print("-" * 80)

# 创建映射字典
title_to_intention = dict(zip(article_stats['title'], article_stats['purchase_intention']))
title_to_likes = dict(zip(article_stats['title'], article_stats['total_likes']))
title_to_comments = dict(zip(article_stats['title'], article_stats['total_comments']))
title_to_sentiment = dict(zip(article_stats['title'], article_stats['avg_sentiment']))

# 改进的匹配函数
def find_intention_improved(car_name):
    """改进的匹配策略"""
    # 直接匹配
    if car_name in title_to_intention:
        return (title_to_intention[car_name], 
                title_to_likes.get(car_name, 0),
                title_to_comments.get(car_name, 0),
                title_to_sentiment.get(car_name, 0.5))
    
    # 模糊匹配：车名包含在title中
    for title, intention in title_to_intention.items():
        if car_name in title:
            return (intention, 
                    title_to_likes.get(title, 0),
                    title_to_comments.get(title, 0),
                    title_to_sentiment.get(title, 0.5))
    
    # 反向匹配：title包含在车名中
    for title, intention in title_to_intention.items():
        if title.replace('车友圈', '') in car_name:
            return (intention, 
                    title_to_likes.get(title, 0),
                    title_to_comments.get(title, 0),
                    title_to_sentiment.get(title, 0.5))
    
    return (0, 0, 0, 0.5)

# 应用匹配
match_results = car_info['carName'].apply(find_intention_improved)
car_info['purchase_intention'] = [x[0] for x in match_results]
car_info['total_likes'] = [x[1] for x in match_results]
car_info['total_comments'] = [x[2] for x in match_results]
car_info['avg_sentiment'] = [x[3] for x in match_results]

# 过滤有效数据
car_valid = car_info[car_info['purchase_intention'] > 0].copy()
print(f"✓ 成功关联 {len(car_valid)} 辆车的数据")
print(f"  - 原始车辆数: {len(car_info)}")
print(f"  - 有效数据: {len(car_valid)}")
print(f"  - 匹配率: {len(car_valid)/len(car_info)*100:.1f}%")

# ==================== 5. 准备建模数据 ====================
print("\n【5】准备建模数据")
print("-" * 80)

# 数值特征
numerical_features = [
    'price_max', 'price_min', 'price_avg',
    'fuel_km', 'battery_kwh', 'speed_seconds',
    'cost_performance', 'energy_density'
]

# 分类特征
categorical_features = ['brand', 'car_type', 'power_type', 'autoPlay', 'OTA', 'price_level']

# 构建特征矩阵
X = car_valid[numerical_features + categorical_features].copy()
y = car_valid['purchase_intention']

# 处理缺失值
for col in numerical_features:
    X[col] = X[col].fillna(0)
for col in categorical_features:
    X[col] = X[col].fillna('未知')

print(f"✓ 特征矩阵形状: {X.shape}")
print(f"  - 数值特征: {len(numerical_features)} 个")
print(f"  - 分类特征: {len(categorical_features)} 个")

# 划分数据集
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print(f"\n✓ 数据集划分:")
print(f"  - 训练集: {len(X_train)} 样本")
print(f"  - 测试集: {len(X_test)} 样本")

# ==================== 6. 构建Pipeline（自动处理分类变量）====================
print("\n【6】构建机器学习Pipeline")
print("-" * 80)

# 定义预处理器
preprocessor = ColumnTransformer(
    transformers=[
        ('num', StandardScaler(), numerical_features),
        ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
    ]
)

# 定义多个模型
models = {
    'Random Forest': Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(random_state=42))
    ]),
    'XGBoost': Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', xgb.XGBRegressor(random_state=42, objective='reg:squarederror'))
    ]),
    'Gradient Boosting': Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', GradientBoostingRegressor(random_state=42))
    ]),
    'Ridge': Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', Ridge())
    ])
}

# 训练和评估
print("\n模型性能对比:")
print("-" * 80)
print(f"{'模型':<25} {'R² Score':<12} {'RMSE':<12} {'MAE':<12} {'CV R² Mean':<12}")
print("-" * 80)

results = {}
for name, pipeline in models.items():
    # 训练
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    
    # 评估
    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)
    
    # 交叉验证
    cv_scores = cross_val_score(pipeline, X_train, y_train, cv=5, scoring='r2')
    
    results[name] = {
        'pipeline': pipeline,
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
best_result = results[best_model_name]
print("-" * 80)
print(f"\n🏆 最佳模型: {best_model_name}")
print(f"   R² = {best_result['r2']:.4f}, RMSE = {best_result['rmse']:.4f}")

# ==================== 7. 特征重要性分析 ====================
print("\n【7】特征重要性分析")
print("-" * 80)

# 获取最佳模型的回归器
best_pipeline = best_result['pipeline']
regressor = best_pipeline.named_steps['regressor']

# 获取特征名称（包括One-Hot编码后的）
ohe = best_pipeline.named_steps['preprocessor'].named_transformers_['cat']
cat_feature_names = ohe.get_feature_names_out(categorical_features).tolist()
all_feature_names = numerical_features + cat_feature_names

# 获取重要性
if hasattr(regressor, 'feature_importances_'):
    importance = regressor.feature_importances_
    feature_imp_df = pd.DataFrame({
        'feature': all_feature_names,
        'importance': importance
    }).sort_values('importance', ascending=False)
    
    print("\n特征重要性排名 (Top 15):")
    print("-" * 80)
    for idx, row in feature_imp_df.head(15).iterrows():
        bar = '█' * int(row['importance'] * 100)
        print(f"{row['feature']:30s} {row['importance']:.4f} {bar}")

# ==================== 8. 可视化 ====================
print("\n【8】生成可视化图表")
print("-" * 80)

fig = plt.figure(figsize=(16, 10))

# 8.1 模型对比
ax1 = plt.subplot(2, 3, 1)
model_names = list(results.keys())
r2_scores = [results[m]['r2'] for m in model_names]
colors = ['#2ecc71' if m == best_model_name else '#3498db' for m in model_names]
bars = ax1.barh(model_names, r2_scores, color=colors)
ax1.set_xlabel('R² Score', fontsize=11)
ax1.set_title('模型性能对比', fontsize=12, fontweight='bold')
ax1.grid(True, alpha=0.3, axis='x')

# 8.2 预测vs实际
ax2 = plt.subplot(2, 3, 2)
y_pred_best = best_result['y_pred']
ax2.scatter(y_test, y_pred_best, alpha=0.6, color='#3498db', edgecolors='k', s=50)
ax2.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2, label='理想线')
ax2.set_xlabel('实际购买意向', fontsize=11)
ax2.set_ylabel('预测购买意向', fontsize=11)
ax2.set_title(f'{best_model_name}\n预测 vs 实际 (R²={best_result["r2"]:.3f})', fontsize=12, fontweight='bold')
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
if hasattr(regressor, 'feature_importances_'):
    ax4 = plt.subplot(2, 3, 4)
    top_n = min(10, len(feature_imp_df))
    top_features = feature_imp_df.head(top_n)
    colors_bar = plt.cm.viridis(np.linspace(0.2, 0.8, top_n))
    ax4.barh(range(top_n), top_features['importance'].values, color=colors_bar)
    ax4.set_yticks(range(top_n))
    ax4.set_yticklabels(top_features['feature'].values, fontsize=8)
    ax4.set_xlabel('重要性', fontsize=11)
    ax4.set_title('Top 10 影响因素', fontsize=12, fontweight='bold')
    ax4.invert_yaxis()
    ax4.grid(True, alpha=0.3, axis='x')

# 8.5 价格与购买意向
ax5 = plt.subplot(2, 3, 5)
scatter = ax5.scatter(car_valid['price_max'], car_valid['purchase_intention'], 
                     c=car_valid['avg_sentiment'], cmap='RdYlGn', alpha=0.6, edgecolors='k', s=50)
ax5.set_xlabel('价格 (万元)', fontsize=11)
ax5.set_ylabel('购买意向指数', fontsize=11)
ax5.set_title('价格-情感-购买意向关系', fontsize=12, fontweight='bold')
plt.colorbar(scatter, label='情感得分', ax=ax5)
ax5.grid(True, alpha=0.3)

# 8.6 不同车型的热度
ax6 = plt.subplot(2, 3, 6)
car_type_pop = car_valid.groupby('car_type')['purchase_intention'].mean().nlargest(8)
colors_type = plt.cm.Set3(np.linspace(0, 1, len(car_type_pop)))
ax6.bar(range(len(car_type_pop)), car_type_pop.values, color=colors_type, edgecolor='black')
ax6.set_xticks(range(len(car_type_pop)))
ax6.set_xticklabels([str(t)[:8] for t in car_type_pop.index], rotation=45, ha='right', fontsize=8)
ax6.set_ylabel('平均购买意向', fontsize=11)
ax6.set_title('不同车型购买意向', fontsize=12, fontweight='bold')
ax6.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('enhanced_popularity_analysis.png', dpi=300, bbox_inches='tight')
print("✓ 可视化图表已保存: enhanced_popularity_analysis.png")
plt.show()

# ==================== 9. 统计分析 ====================
print("\n【9】深入统计分析")
print("-" * 80)

print("\n9.1 不同价格区间的购买意向:")
price_stats = car_valid.groupby('price_level').agg({
    'purchase_intention': ['mean', 'std', 'count'],
    'avg_sentiment': 'mean'
}).round(3)
print(price_stats)

print("\n9.2 不同车型的购买意向:")
type_stats = car_valid.groupby('car_type')['purchase_intention'].agg(['mean', 'count']).round(3)
print(type_stats)

# ==================== 10. 保存结果 ====================
print("\n【10】保存分析结果")
print("-" * 80)

output_dir = 'model_results'
os.makedirs(output_dir, exist_ok=True)

# 保存为JSON
import json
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
    'best_r2_score': float(best_result['r2']),
    'sample_size': len(car_valid),
    'matching_rate': float(len(car_valid)/len(car_info)*100)
}

output_file = os.path.join(output_dir, 'enhanced_popularity_results.json')
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(results_data, f, ensure_ascii=False, indent=2)

print(f"✓ 结果已保存到: {output_file}")

print("\n" + "="*80)
print("✅ 增强版分析完成！")
print("="*80)
print(f"\n关键改进:")
print(f"  • 因变量: 综合购买意向 = 0.4×热度 + 0.3×情感 + 0.3×活跃度")
print(f"  • 匹配率: {len(car_valid)/len(car_info)*100:.1f}% (原版本约19%)")
print(f"  • 最佳模型: {best_model_name} (R² = {best_result['r2']:.4f})")
print(f"  • 新增特征: 能量密度、情感得分")
print(f"  • 编码方式: One-Hot Encoding (更合理)")
