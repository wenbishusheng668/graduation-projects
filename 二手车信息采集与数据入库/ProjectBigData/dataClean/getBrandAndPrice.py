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
# 找出行数小于100的品牌
brands_under_100 = brand_counts[brand_counts < 100].index

# 将这些品牌的厂商列修改为 '其他'
df['基本参数.厂商'] = df['基本参数.厂商'].apply(lambda x: '其他' if x in brands_under_100 else x)

# 选择 '基本参数.厂商' 和 '新车税后价' 列并输出为CSV
df[['基本参数.厂商', '新车含税价']].to_csv('modified_brands_and_price.csv', index=False)

# 输出确认
print("CSV文件已生成，包含 '基本参数.厂商' 和 '新车税后价' 列")
print(df['基本参数.厂商'].value_counts())
# 获取厂商的计数
value_counts = df['基本参数.厂商'].value_counts()

# 将结果写入一个新的 DataFrame
result_df = value_counts.reset_index()
result_df.columns = ['厂商', '数量']  # 为列命名

# 将结果写入 CSV 文件
result_df.to_csv('厂商_counts.csv', index=False)