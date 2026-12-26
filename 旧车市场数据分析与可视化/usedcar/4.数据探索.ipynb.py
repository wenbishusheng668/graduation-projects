import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import mean_squared_error, r2_score

# 设置 Matplotlib 使用支持中文的字体
import matplotlib.pyplot as plt
import seaborn as sns
# 设置字体为支持中文的字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 或 'Microsoft YaHei'
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

file_path = "FT.csv"  # 替换为你的文件路径
df = pd.read_csv(file_path, dtype=str)

# 查看前几行数据
display(df.head())

# 查看列类型、空值等信息
display(df.info())

# 查看所有保留的列名
print("保留的列名:")
print(df.columns.tolist())

# 查看前几行数据
display(df.head())

# 查看厂商的频率分布
print(df['基本参数.厂商'].value_counts())

# 筛选出行数小于100的品牌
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

# 输出确认
print(df['基本参数.厂商'].value_counts())

# 选择 '基本参数.厂商' 和 '新车含税价' 列并输出为CSV
df[['基本参数.厂商', '新车含税价']].to_csv('modified_brands_and_price.csv', index=False)

# 输出确认
print("CSV文件已生成，包含 '基本参数.厂商' 和 '新车含税价' 列")

# 获取厂商的计数
value_counts = df['基本参数.厂商'].value_counts()

# 将结果写入一个新的 DataFrame
result_df = value_counts.reset_index()
result_df.columns = ['厂商', '数量']  # 为列命名

# 将结果写入 CSV 文件
result_df.to_csv('厂商_counts.csv', index=False)

# 输出确认
display(result_df)

# 强制将 '新车含税价' 和 '现价格' 转换为数值型，并处理无法转换的值
df['新车含税价'] = pd.to_numeric(df['新车含税价'], errors='coerce')
df['现价格'] = pd.to_numeric(df['现价格'], errors='coerce')

# 计算折价率
df['折价率'] = (df['新车含税价'] - df['现价格']) / df['新车含税价']

# 查看折价率的描述性统计信息
display(df['折价率'].describe())

# 绘制箱型图查看品牌与折价率的关系
plt.figure(figsize=(14, 8))
sns.boxplot(x='基本参数.厂商', y='折价率', data=df)
plt.title('品牌与折价率的关系', fontsize=16)
plt.xlabel('品牌', fontsize=12)
plt.ylabel('折价率', fontsize=12)
plt.xticks(rotation=90)  # 如果品牌名称较长，可以旋转X轴标签
plt.show()

# 计算每个品牌的平均折价率
brand_depreciation = df.groupby('基本参数.厂商')['折价率'].mean().reset_index()
brand_depreciation.columns = ['品牌', '平均折价率']

# 绘制条形图
plt.figure(figsize=(14, 8))
sns.barplot(x='品牌', y='平均折价率', data=brand_depreciation, palette='viridis')
plt.title('品牌与平均折价率的关系', fontsize=16)
plt.xlabel('品牌', fontsize=12)
plt.ylabel('平均折价率', fontsize=12)
plt.xticks(rotation=90)  # 如果品牌名称较长，可以旋转X轴标签
plt.show()

# 绘制品牌与现价格的箱型图
plt.figure(figsize=(50, 10))
sns.boxplot(x='基本参数.厂商', y='现价格', data=df)
plt.xticks(rotation=90)  # 使品牌标签可读
plt.title('品牌与现价格的关系')
plt.xlabel('品牌')
plt.ylabel('现价格')
plt.show()

