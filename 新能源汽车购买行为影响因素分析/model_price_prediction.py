"""
新能源汽车价格预测模型 - XGBoost实现
这是一个完整的机器学习建模示例
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import xgboost as xgb
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

print("="*80)
print("新能源汽车价格预测模型 (XGBoost)")
print("="*80)

# ==================== 1. 数据加载与预处理 ====================
print("\n【1】数据加载与预处理")
print("-" * 80)

# 加载数据
car_info = pd.read_csv('spiders/carInfo.csv')
print(f"✓ 加载 {len(car_info)} 条汽车数据")

# 特征工程函数
def extract_features(df):
    """从原始数据中提取数值特征"""
    df = df.copy()
    
    # 提取最高价格
    def extract_price(price_str):
        try:
            if '-' in str(price_str):
                return float(str(price_str).split('-')[1].replace('万', ''))
            else:
                return float(str(price_str).replace('万', ''))
        except:
            return 0
    df['price_max'] = df['money'].apply(extract_price)
    
    # 提取续航里程
    def extract_fuel(fuel_str):
        try:
            return float(str(fuel_str).replace('km', ''))
        except:
            return 0
    df['fuel_km'] = df['fuel'].apply(extract_fuel)
    
    # 提取电池容量
    def extract_battery(battery_str):
        try:
            return float(str(battery_str).replace('kWh', ''))
        except:
            return 0
    df['battery_kwh'] = df['batteryTotal'].apply(extract_battery)
    
    # 提取加速时间
    def extract_speed(speed_str):
        try:
            if '秒' in str(speed_str):
                return float(str(speed_str).replace('秒', ''))
            else:
                return 99.9
        except:
            return 99.9
    df['speed_seconds'] = df['speed100'].apply(extract_speed)
    
    # 提取品牌
    df['brand'] = df['carTags'].apply(lambda x: str(x).split('/')[0] if len(str(x).split('/')) > 0 else '未知')
    
    # 提取车型
    df['car_type'] = df['carTags'].apply(lambda x: str(x).split('/')[1] if len(str(x).split('/')) > 1 else '未知')
    
    # 提取动力类型
    df['power_type'] = df['carTags'].apply(lambda x: str(x).split('/')[2] if len(str(x).split('/')) > 2 else '未知')
    
    # 计算性价比 (续航/价格)
    df['cost_performance'] = df.apply(
        lambda row: row['fuel_km'] / row['price_max'] if row['price_max'] > 0 else 0, 
        axis=1
    )
    
    return df

# 应用特征工程
car_processed = extract_features(car_info)
print(f"✓ 特征工程完成")

# 删除价格为0的异常数据
car_processed = car_processed[car_processed['price_max'] > 0]
print(f"✓ 清理后剩余 {len(car_processed)} 条有效数据")

# ==================== 2. 特征编码 ====================
print("\n【2】特征编码")
print("-" * 80)

# 选择用于建模的特征
feature_columns = ['fuel_km', 'battery_kwh', 'speed_seconds', 'cost_performance']
categorical_columns = ['brand', 'car_type', 'power_type', 'autoPlay', 'OTA']

# 对分类变量进行Label Encoding
label_encoders = {}
for col in categorical_columns:
    le = LabelEncoder()
    car_processed[col + '_encoded'] = le.fit_transform(car_processed[col].astype(str))
    label_encoders[col] = le
    feature_columns.append(col + '_encoded')

print(f"✓ 数值特征: {['fuel_km', 'battery_kwh', 'speed_seconds', 'cost_performance']}")
print(f"✓ 分类特征 (已编码): {categorical_columns}")

# ==================== 3. 准备训练数据 ====================
print("\n【3】准备训练数据")
print("-" * 80)

# 定义特征和目标变量
X = car_processed[feature_columns]
y = car_processed['price_max']

# 处理缺失值
X = X.fillna(0)

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print(f"✓ 训练集大小: {len(X_train)}")
print(f"✓ 测试集大小: {len(X_test)}")
print(f"✓ 特征数量: {len(feature_columns)}")

# 特征标准化
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ==================== 4. 模型训练 ====================
print("\n【4】模型训练 (XGBoost)")
print("-" * 80)

# 创建XGBoost回归模型
model = xgb.XGBRegressor(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    objective='reg:squarederror'
)

# 训练模型
model.fit(X_train_scaled, y_train)
print("✓ 模型训练完成")

# ==================== 5. 模型评估 ====================
print("\n【5】模型评估")
print("-" * 80)

# 预测
y_pred = model.predict(X_test_scaled)

# 计算评估指标
mse = mean_squared_error(y_test, y_pred)
rmse = np.sqrt(mse)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"\n📊 评估结果:")
print(f"  • 均方误差 (MSE):  {mse:.2f}")
print(f"  • 均方根误差 (RMSE): {rmse:.2f}")
print(f"  • 平均绝对误差 (MAE): {mae:.2f}")
print(f"  • R² 决定系数:     {r2:.4f}")
print(f"\n💡 R²越接近1表示模型拟合越好，一般>0.7认为效果不错")

# ==================== 6. 特征重要性分析 ====================
print("\n【6】特征重要性分析")
print("-" * 80)

# 获取特征重要性
feature_importance = pd.DataFrame({
    'feature': feature_columns,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)

print("\n特征重要性排名:")
for idx, row in feature_importance.iterrows():
    bar = '█' * int(row['importance'] * 50)
    print(f"  {row['feature']:25s} {row['importance']:.4f} {bar}")

# ==================== 7. 可视化 ====================
print("\n【7】生成可视化图表")
print("-" * 80)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 7.1 预测值 vs 实际值
axes[0, 0].scatter(y_test, y_pred, alpha=0.6, color='blue', edgecolors='k')
axes[0, 0].plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
axes[0, 0].set_xlabel('实际价格 (万元)', fontsize=11)
axes[0, 0].set_ylabel('预测价格 (万元)', fontsize=11)
axes[0, 0].set_title('预测值 vs 实际值', fontsize=12, fontweight='bold')
axes[0, 0].grid(True, alpha=0.3)

# 7.2 残差分布
residuals = y_test - y_pred
axes[0, 1].hist(residuals, bins=30, color='green', alpha=0.7, edgecolor='black')
axes[0, 1].axvline(x=0, color='red', linestyle='--', lw=2)
axes[0, 1].set_xlabel('残差 (万元)', fontsize=11)
axes[0, 1].set_ylabel('频数', fontsize=11)
axes[0, 1].set_title('残差分布', fontsize=12, fontweight='bold')
axes[0, 1].grid(True, alpha=0.3)

# 7.3 特征重要性
top_n = min(10, len(feature_importance))
top_features = feature_importance.head(top_n)
colors = plt.cm.viridis(np.linspace(0.2, 0.8, top_n))
axes[1, 0].barh(range(top_n), top_features['importance'].values, color=colors)
axes[1, 0].set_yticks(range(top_n))
axes[1, 0].set_yticklabels(top_features['feature'].values, fontsize=9)
axes[1, 0].set_xlabel('重要性', fontsize=11)
axes[1, 0].set_title('Top 10 特征重要性', fontsize=12, fontweight='bold')
axes[1, 0].invert_yaxis()
axes[1, 0].grid(True, alpha=0.3, axis='x')

# 7.4 价格分布
axes[1, 1].hist(y, bins=40, color='orange', alpha=0.7, edgecolor='black')
axes[1, 1].axvline(x=y.mean(), color='red', linestyle='--', lw=2, label=f'均值: {y.mean():.1f}万')
axes[1, 1].set_xlabel('价格 (万元)', fontsize=11)
axes[1, 1].set_ylabel('频数', fontsize=11)
axes[1, 1].set_title('新能源汽车价格分布', fontsize=12, fontweight='bold')
axes[1, 1].legend()
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('price_prediction_results.png', dpi=300, bbox_inches='tight')
print("✓ 可视化图表已保存: price_prediction_results.png")
plt.show()

# ==================== 8. 示例预测 ====================
print("\n【8】示例预测")
print("-" * 80)

# 创建一个示例车辆数据进行预测
sample_car = pd.DataFrame({
    'fuel_km': [600],           # 续航600km
    'battery_kwh': [80],        # 电池80kWh
    'speed_seconds': [5.5],     # 加速5.5秒
    'cost_performance': [15],   # 性价比
})

# 添加分类特征的编码值（使用训练集中的常见值）
for col in categorical_columns:
    sample_car[col + '_encoded'] = [0]  # 简化处理

# 选择正确的特征列
sample_features = sample_car[feature_columns]
sample_scaled = scaler.transform(sample_features)

# 预测
predicted_price = model.predict(sample_scaled)[0]
print(f"\n🚗 示例车辆参数:")
print(f"  • 续航里程: 600 km")
print(f"  • 电池容量: 80 kWh")
print(f"  • 百公里加速: 5.5 秒")
print(f"  • 性价比指数: 15")
print(f"\n💰 预测价格: {predicted_price:.2f} 万元")

# ==================== 9. 模型保存建议 ====================
print("\n【9】后续改进建议")
print("-" * 80)
print("""
✨ 模型优化方向:

1. 特征工程优化:
   - 添加更多特征 (车长、车宽、轴距等)
   - 特征交互 (电池×续航)
   - 多项式特征

2. 模型调参:
   - 使用GridSearchCV或RandomizedSearchCV
   - 调整学习率、树深度等超参数

3. 集成学习:
   - 结合多个模型 (Random Forest + XGBoost + LightGBM)
   - Stacking集成

4. 深度学习:
   - 尝试神经网络模型
   - 使用Keras或PyTorch

5. 数据处理:
   - 处理类别不平衡
   - 异常值检测和处理
   - 交叉验证

📁 保存模型:
   import joblib
   joblib.dump(model, 'price_prediction_model.pkl')
   joblib.dump(scaler, 'feature_scaler.pkl')
""")

print("\n" + "="*80)
print("建模完成！")
print("="*80)
