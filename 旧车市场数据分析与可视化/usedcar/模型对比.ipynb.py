import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import OneHotEncoder
import xgboost as xgb

# -------------------------------
# 1. 读取数据并查看基本信息
# -------------------------------
file_path = "FT.csv"  # 替换为你的文件路径
df = pd.read_csv(file_path, dtype=str)

print("原始数据预览:")
print(df.head())
print(df.info())
print("保留的列名:")
print(df.columns.tolist())

# 查看“基本参数.厂商”的频率分布
print("厂商频率分布:")
print(df['基本参数.厂商'].value_counts())

# 筛选出行数小于100的品牌
brand_counts = df['基本参数.厂商'].value_counts()
brands_under_100 = brand_counts[brand_counts < 100]
print("厂商行数小于100的品牌个数:", len(brands_under_100))
total_rows_under_100 = brands_under_100.sum()
print("厂商行数小于100的品牌总行数:", total_rows_under_100)

# -------------------------------
# 2. 删除不需要的列
# -------------------------------
# 例如：删除 _id, 新车含税价, 表显里程, 首次上牌, 过户次数, 车身颜色, 级别,
# 驱动方式, 变速箱.变速箱类型, 发动机.排量(L), 发动机.最大马力(Ps), 等不用于模型的列
drop_columns = ['_id', '新车含税价', '表显里程', '首次上牌', '过户次数', 
                '车源地', '发动机.进气形式', '母品牌', '变速箱.变速器描述']
df_model = df.drop(columns=drop_columns, errors='ignore')

# -------------------------------
# 3. 类别变量 One-Hot 编码
# -------------------------------
# 定义需要编码的类别变量列表
onehot_columns = [
    '车身颜色', '级别', '驱动方式', '变速箱.变速箱类型',
    '基本参数.厂商', '基本参数.生产方式', '底盘转向.驱动方式', 
    '底盘转向.前悬架类型', '底盘转向.后悬架类型', '底盘转向.前制动器类型',
    '底盘转向.后制动器类型', '底盘转向.转向助力类型', '底盘转向.车体结构', 
    '辅助操控配置.倒车雷达', '辅助操控配置.上坡辅助', 
    '内部配置.多功能方向盘', '内部配置.行车电脑显示屏', 
    '座椅配置.座椅材质', '空调/冰箱.空调控制方式', 
    '外部配置.发动机电子防盗', '座椅配置.主座椅高低调节'
]

# 使用原始数据进行编码
encoder = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
encoded_features = encoder.fit_transform(df[onehot_columns])
encoded_df = pd.DataFrame(encoded_features, columns=encoder.get_feature_names_out(onehot_columns))

# 合并编码后数据到原始数据（删除原来的类别变量）
df_encoded = pd.concat([df.drop(columns=onehot_columns), encoded_df], axis=1)

# -------------------------------
# 4. 目标变量与特征变量处理
# -------------------------------
# 将目标变量“掉价比率”转换为数值类型；若转换失败，则设置为 NaN
df_encoded['掉价比率'] = pd.to_numeric(df_encoded['掉价比率'], errors='coerce')

# 此处将“首次上牌”也转换为数值型供后续分析（如果需要）
if '首次上牌' in df_encoded.columns:
    df_encoded['首次上牌'] = pd.to_numeric(df_encoded['首次上牌'], errors='coerce')

# 删除目标变量缺失的样本
df_encoded = df_encoded.dropna(subset=['掉价比率'])

# 定义特征变量 X 及目标变量 y
# 对于模型训练，只保留数值型特征（若还有非数值型特征，可考虑进一步处理或删除）
X = df_encoded.drop(columns=['掉价比率'])
y = df_encoded['掉价比率']

# 筛选出 X 中的数值型特征
numeric_cols = X.select_dtypes(include=[np.number]).columns.tolist()
X = X[numeric_cols]

# -------------------------------
# 5. 划分训练集与测试集
# -------------------------------
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"训练集大小: {X_train.shape[0]}")
print(f"测试集大小: {X_test.shape[0]}")

# -------------------------------
# 6. 模型训练与评估
# -------------------------------

# 6.1 随机森林回归模型
rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)
rf_pred = rf_model.predict(X_test)
rf_mse = mean_squared_error(y_test, rf_pred)
rf_r2 = r2_score(y_test, rf_pred)
print(f"随机森林 - 均方误差 (MSE): {rf_mse}")
print(f"随机森林 - R^2 分数: {rf_r2}")

# 6.2 线性回归模型
lr_model = LinearRegression()
lr_model.fit(X_train, y_train)
lr_pred = lr_model.predict(X_test)
lr_mse = mean_squared_error(y_test, lr_pred)
lr_r2 = r2_score(y_test, lr_pred)
print(f"线性回归 - 均方误差 (MSE): {lr_mse}")
print(f"线性回归 - R^2 分数: {lr_r2}")

# 6.3 XGBoost 模型
xgb_model = xgb.XGBRegressor(objective='reg:squarederror', n_estimators=100, random_state=42)
xgb_model.fit(X_train, y_train)
xgb_pred = xgb_model.predict(X_test)
xgb_mse = mean_squared_error(y_test, xgb_pred)
xgb_r2 = r2_score(y_test, xgb_pred)
print(f"XGBoost - 均方误差 (MSE): {xgb_mse}")
print(f"XGBoost - R^2 分数: {xgb_r2}")

# -------------------------------
# 7. 特征重要性分析
# -------------------------------
# 随机森林特征重要性
rf_feature_importances = pd.DataFrame({
    'Feature': X.columns,
    'Importance': rf_model.feature_importances_
}).sort_values(by='Importance', ascending=False)
print("随机森林模型前10个特征重要性：")
print(rf_feature_importances.head(10))

# XGBoost 特征重要性
xgb_feature_importances = pd.DataFrame({
    'Feature': X.columns,
    'Importance': xgb_model.feature_importances_
}).sort_values(by='Importance', ascending=False)
print("XGBoost 模型前10个特征重要性：")
print(xgb_feature_importances.head(10))

# -------------------------------
# 8. 分组统计分析
# -------------------------------
# 按 '首次上牌' 分组计算 '掉价比率' 的平均值，并保存为 CSV 文件
if '首次上牌' in df_encoded.columns:
    avg_price_drop = df_encoded.groupby('首次上牌')['掉价比率'].mean().reset_index()
    avg_price_drop.columns = ['首次上牌', '平均掉价比率']
    avg_price_drop = avg_price_drop.sort_values(by='首次上牌')
    avg_price_drop.to_csv('首次上牌时间_掉价比率平均值.csv', index=False, encoding='utf-8-sig')
    print("结果已保存为 CSV 文件：首次上牌时间_掉价比率平均值.csv")
else:
    print("列 '首次上牌' 不存在，请检查输入数据。")
