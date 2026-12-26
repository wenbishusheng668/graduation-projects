import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import mean_squared_error, r2_score

file_path = "FT.csv"  # 替换为你的文件路径

df = pd.read_csv(file_path,dtype=str)

# 2. 检查数据基本信息
print(df.head())  # 查看前几行数据
print(df.info())  # 查看列类型、空值等信息
# 查看所有保留的列名
print("保留的列名:")
print(df.columns.tolist())
pd.set_option('display.max_columns', None)
print(df.head())
print(df['基本参数.厂商'].value_counts())
# 筛选出行数小于 100 的品牌
brand_counts = df['基本参数.厂商'].value_counts()
brands_under_100 = brand_counts[brand_counts < 100]

# 查看这些品牌的数量
print("厂商行数小于100的品牌个数:", len(brands_under_100))
# 计算这些品牌的总行数
total_rows_under_100 = brands_under_100.sum()

# 输出结果
print("厂商行数小于100的品牌的总行数:", total_rows_under_100)
# 删除 '车身颜色' 为 '-' 的行
# 删除指定列
drop_columns = [
    '_id', '现价格', '车源地', '发动机.进气形式',
    '母品牌', '变速箱.变速器描述'
]
df = df.drop(columns=drop_columns)
# 定义需要 One-Hot 编码的列
onehot_columns = [
    '车身颜色', '级别', '驱动方式', '变速箱.变速箱类型',
    '基本参数.厂商', '基本参数.生产方式', '底盘转向.驱动方式', '底盘转向.前悬架类型',
    '底盘转向.后悬架类型', '底盘转向.前制动器类型', '底盘转向.后制动器类型',
    '底盘转向.转向助力类型', '底盘转向.车体结构', '辅助操控配置.倒车雷达',
    '辅助操控配置.上坡辅助', '内部配置.多功能方向盘', '内部配置.行车电脑显示屏',
    '座椅配置.座椅材质', '空调/冰箱.空调控制方式', '外部配置.发动机电子防盗',
    '座椅配置.主座椅高低调节'
]

# 使用 OneHotEncoder
encoder = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
encoded_features = encoder.fit_transform(df[onehot_columns])

# 创建编码后的 DataFrame
encoded_df = pd.DataFrame(encoded_features, columns=encoder.get_feature_names_out(onehot_columns))

# 合并编码结果到原始数据
df = pd.concat([df.drop(columns=onehot_columns), encoded_df], axis=1)
# 目标变量
y = df['掉价比率']

# 特征变量
X = df.drop(columns=['掉价比率'])

# 划分数据集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
# 初始化随机森林模型
model = RandomForestRegressor(n_estimators=100, random_state=42)

# 训练模型
model.fit(X_train, y_train)

# 预测
y_pred = model.predict(X_test)
# 均方误差
mse = mean_squared_error(y_test, y_pred)

# R^2 分数
r2 = r2_score(y_test, y_pred)

print(f"均方误差 (MSE): {mse}")
print(f"R^2 分数: {r2}")
# 获取特征重要性
feature_importances = pd.DataFrame({
    'Feature': X.columns,
    'Importance': model.feature_importances_
}).sort_values(by='Importance', ascending=False)

print(feature_importances.head(10))


print(df['掉价比率'].dtype)

# 尝试将 '掉价比率' 转为数值类型，非数值会变成 NaN
df['掉价比率'] = pd.to_numeric(df['掉价比率'], errors='coerce')
df['首次上牌'] = pd.to_numeric(df['首次上牌'], errors='coerce')
# 假设 df 是你的原始数据
# 确保 '首次上牌时间' 和 '掉价比率' 列存在
if '首次上牌' in df.columns and '掉价比率' in df.columns:
    # 按 '首次上牌时间' 分组并计算 '掉价比率' 的平均值
    avg_price_drop = df.groupby('首次上牌')['掉价比率'].mean().reset_index()

    # 重命名列，便于理解
    avg_price_drop.columns = ['首次上牌', '平均掉价比率']
    # 按 '首次上牌时间' 升序排序
    avg_price_drop = avg_price_drop.sort_values(by='首次上牌')
    # 输出到 CSV 文件
    avg_price_drop.to_csv('首次上牌时间_掉价比率平均值.csv', index=False, encoding='utf-8-sig')

    print("结果已保存为 CSV 文件：首次上牌时间_掉价比率平均值.csv")
else:
    print("列 '首次上牌时间' 或 '掉价比率' 不存在，请检查输入数据。")

