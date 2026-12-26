import pandas as pd
import numpy as np
# 读取CSV文件
df = pd.read_csv('data.csv')
# 预览数据
df.head()

# 去除‘¥’符号并转换为数字类型
df['价格'] = df['价格'].replace({'¥': ''}, regex=True).astype(float)
df['原价'] = df['原价'].replace({'¥': ''}, regex=True).astype(float)

# 替换评论量中的“条评论”并转换为整数
df['评论量'] = df['评论量'].replace({'条评论': ''}, regex=True)
df['评论量'] = pd.to_numeric(df['评论量'], errors='coerce').fillna(0).astype(int)

# 提取折扣并转换为数值类型
df['折扣'] = df['折扣'].str.extract(r'\((\d+\.\d+|\d+)折\)').astype(float) / 10

# 转换出版时间为日期格式
df['出版时间'] = df['出版时间'].str.replace('/', '').astype('datetime64[ns]')

# 提取书籍链接
df['书籍链接'] = df['书籍链接'].str.extract(r'href="([^"]+)"')

# 检查并处理缺失值
print(df.isnull().sum())
df['价格'] = df['价格'].fillna(df['价格'].mean())
df['原价'] = df['原价'].fillna(df['原价'].mean())
df['折扣'] = df['折扣'].fillna(df['折扣'].mean())

# 将书籍类别转换为数字
df['书籍类别'] = pd.Categorical(df['书籍类别']).codes

# 处理异常值
Q1 = df['价格'].quantile(0.25)
Q3 = df['价格'].quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR
df = df[(df['价格'] >= lower_bound) & (df['价格'] <= upper_bound)]

# 确保数据类型
df['价格'] = df['价格'].astype(float)
df['原价'] = df['原价'].astype(float)
df['折扣'] = df['折扣'].astype(float)
df['评论量'] = df['评论量'].astype(int)
df['出版时间'] = pd.to_datetime(df['出版时间'], errors='coerce')

# 数据标准化或归一化
# scaler = MinMaxScaler()
# df[['价格', '原价', '折扣', '评论量']] = scaler.fit_transform(df[['价格', '原价', '折扣', '评论量']])

# 保存清洗后的数据
df.to_csv('cleaned_data.csv', index=False)

# 预览清洗后的数据
print(df.head())

import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
sns.set(style="whitegrid")
plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体字体
plt.rcParams['axes.unicode_minus'] = False    # 解决负号问题

# 绘制散点图
plt.figure(figsize=(10, 6))
sns.scatterplot(x='折扣', y='价格', data=df, alpha=0.7)
plt.title('折扣与价格的关系')
plt.xlabel('折扣')
plt.ylabel('价格')
plt.show()

# 1. 价格和原价的比较图
data = df.head(10)
plt.figure(figsize=(10, 6))
data[['书名', '价格', '原价']].set_index('书名').plot(kind='bar', figsize=(12, 6))
plt.title('书籍价格与原价对比', fontsize=15)
plt.ylabel('价格 (¥)', fontsize=12)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.show()

plt.figure(figsize=(10, 6))
sns.histplot(df['折扣'], bins=10, kde=True)
plt.title('折扣分布情况', fontsize=15)
plt.xlabel('折扣', fontsize=12)
plt.ylabel('频率', fontsize=12)
plt.tight_layout()
plt.show()

# 绘制散点图
plt.figure(figsize=(10, 6))
sns.scatterplot(x='折扣', y='评论量', data=df, alpha=0.7)
plt.title('折扣与评论量的关系')
plt.xlabel('折扣')
plt.ylabel('评论量')
plt.show()

import numpy as np

# 创建一个折扣和评论量的网格
discount_bins = np.linspace(df['折扣'].min(), df['折扣'].max(), 10)
comment_bins = np.linspace(df['评论量'].min(), df['评论量'].max(), 10)
heatmap, xedges, yedges = np.histogram2d(df['折扣'], df['评论量'], bins=[discount_bins, comment_bins])

plt.figure(figsize=(10, 6))
sns.heatmap(heatmap.T, cmap='viridis', annot=True, fmt=".0f", linewidths=.5)
plt.title('折扣与评论量的热力图')
plt.xlabel('折扣')
plt.ylabel('评论量')
plt.show()

# 绘制散点图
plt.figure(figsize=(10, 6))
sns.scatterplot(x='折扣', y='原价', data=df, alpha=0.7)
plt.title('折扣与原价的关系')
plt.xlabel('折扣')
plt.ylabel('原价')
plt.show()

plt.figure(figsize=(10, 6))
sns.boxplot(x='折扣', y='原价', data=df)
plt.title('折扣与原价的关系')
plt.xlabel('折扣')
plt.ylabel('原价')
plt.show()

# 绘制折线图
plt.figure(figsize=(10, 6))
sns.lineplot(x='出版时间', y='折扣', data=df, marker='o')
plt.title('折扣与出版时间的关系')
plt.xlabel('出版时间')
plt.ylabel('折扣')
plt.xticks(rotation=45)
plt.show()

# 绘制箱线图
plt.figure(figsize=(12, 6))
sns.boxplot(x='书籍类别', y='折扣', data=df)
plt.title('不同类别书籍的折扣分布')
plt.xlabel('书籍类别')
plt.ylabel('折扣')
plt.xticks(rotation=45)
plt.show()

# 绘制散点图
plt.figure(figsize=(10, 6))
sns.scatterplot(x='折扣', y='评论量', data=df, alpha=0.7)
plt.title('折扣与评论量的关系')
plt.xlabel('折扣')
plt.ylabel('评论量')
plt.show()

# 计算价格变化
df['价格变化'] = df['原价'] - df['价格']

# 绘制散点图
plt.figure(figsize=(10, 6))
sns.scatterplot(x='折扣', y='价格变化', data=df, alpha=0.7)
plt.title('折扣与价格变化的关系')
plt.xlabel('折扣')
plt.ylabel('价格变化')
plt.show()

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
sns.set(style="whitegrid")
plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体字体
plt.rcParams['axes.unicode_minus'] = False    # 解决负号问题

# 按书籍类别分组并计算评论量的总和
category_comments = df.groupby('书籍类别')['评论量'].sum().reset_index()

# 绘制柱状图
plt.figure(figsize=(10, 6))
sns.barplot(x='书籍类别', y='评论量', data=category_comments, palette='viridis')
plt.title('不同书籍类别的评论量')
plt.xlabel('书籍类别')
plt.ylabel('评论量')
plt.xticks(rotation=45)
plt.show()

# 按书籍类别分组并计算价格的平均值
category_prices = df.groupby('书籍类别')['价格'].mean().reset_index()

# 绘制折线图
plt.figure(figsize=(10, 6))
sns.lineplot(x='书籍类别', y='价格', data=category_prices, marker='o', color='blue')
plt.title('不同书籍类别的平均价格')
plt.xlabel('书籍类别')
plt.ylabel('平均价格')
plt.xticks(rotation=45)
plt.show()

# 按出版时间分组并计算每月的评论量总和
df['出版时间'] = pd.to_datetime(df['出版时间'])
monthly_comments = df.groupby(df['出版时间'].dt.to_period('M'))['评论量'].sum().reset_index()
monthly_comments['出版时间'] = monthly_comments['出版时间'].dt.to_timestamp()

# 绘制折线图
plt.figure(figsize=(10, 6))
sns.lineplot(x='出版时间', y='评论量', data=monthly_comments, marker='o', color='blue')
plt.title('每月评论量变化趋势')
plt.xlabel('出版时间')
plt.ylabel('评论量')
plt.xticks(rotation=45)
plt.show()

# 绘制散点图
plt.figure(figsize=(10, 6))
sns.scatterplot(x='价格', y='评论量', data=df, hue='书籍类别', palette='viridis')
plt.title('书籍价格与评论量的关系')
plt.xlabel('价格')
plt.ylabel('评论量')
plt.legend(title='书籍类别')
plt.show()

# 绘制箱线图
plt.figure(figsize=(10, 6))
sns.boxplot(x='书籍类别', y='价格', data=df, palette='viridis')
plt.title('不同书籍类别的价格分布')
plt.xlabel('书籍类别')
plt.ylabel('价格')
plt.xticks(rotation=45)
plt.show()

# 绘制气泡图
plt.figure(figsize=(10, 6))
sns.scatterplot(x='价格', y='评论量', size='折扣', data=df, hue='书籍类别', palette='viridis', sizes=(20, 200))
plt.title('书籍价格、评论量和折扣的关系')
plt.xlabel('价格')
plt.ylabel('评论量')
plt.legend(title='书籍类别')
plt.show()

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 设置全局字体为支持中文的字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 或者使用 'Microsoft YaHei'
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 假设 df 是你的 DataFrame
# 创建一个包含多个变量的 DataFrame
heatmap_data = df[['书籍类别', '价格', '评论量', '作者','折扣']]

# 将书籍类别转换为数值
heatmap_data['书籍类别'] = pd.Categorical(heatmap_data['书籍类别']).codes

heatmap_data['作者'] = pd.Categorical(heatmap_data['作者']).codes
# 计算相关性矩阵
corr_matrix = heatmap_data.corr()

# 绘制热力图
plt.figure(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap='coolwarm', linewidths=0.5, cbar_kws={'label': '相关系数'}, vmin=-1, vmax=1)
plt.title('价格、评论量和折扣的相关性热力图')
plt.show()

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, MinMaxScaler

# 假设 df 是你的 DataFrame
# 特征选择
features = ['书籍类别', '价格', '评论量', '作者', '出版社']
X = df[features]
y = df['折扣']

# 将类别型特征转换为数值
X['书籍类别'] = pd.Categorical(X['书籍类别']).codes
X['作者'] = pd.Categorical(X['作者']).codes
X['出版社'] = pd.Categorical(X['出版社']).codes

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 使用 StandardScaler 进行标准化
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score

# 训练线性回归模型
lr_model = LinearRegression()
lr_model.fit(X_train, y_train)

# 预测测试集
lr_pred = lr_model.predict(X_test)

# 评估模型性能
lr_mse = mean_squared_error(y_test, lr_pred)
lr_r2 = r2_score(y_test, lr_pred)
print(f'Linear Regression MSE: {lr_mse}, R2: {lr_r2}')

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GridSearchCV

# 随机森林回归
rf_model = RandomForestRegressor(random_state=42)
param_grid_rf = {
    'n_estimators': [100, 200, 300],
    'max_depth': [None, 10, 20, 30]
}
grid_search_rf = GridSearchCV(estimator=rf_model, param_grid=param_grid_rf, cv=5, scoring='neg_mean_squared_error')
grid_search_rf.fit(X_train, y_train)

# 输出最佳参数
print(f'Best Parameters for Random Forest: {grid_search_rf.best_params_}')

# 使用最佳参数训练模型
rf_best_model = grid_search_rf.best_estimator_
rf_pred = rf_best_model.predict(X_test)
rf_mse = mean_squared_error(y_test, rf_pred)
rf_r2 = r2_score(y_test, rf_pred)
print(f'Random Forest MSE: {rf_mse}, R2: {rf_r2}')

from sklearn.neural_network import MLPRegressor

# 神经网络回归
nn_model = MLPRegressor(random_state=42, max_iter=1000)
param_grid_nn = {
    'hidden_layer_sizes': [(50,), (100,), (50, 50)],
    'activation': ['relu', 'tanh']
}
grid_search_nn = GridSearchCV(estimator=nn_model, param_grid=param_grid_nn, cv=5, scoring='neg_mean_squared_error')
grid_search_nn.fit(X_train, y_train)

# 输出最佳参数
print(f'Best Parameters for Neural Network: {grid_search_nn.best_params_}')

# 使用最佳参数训练模型
nn_best_model = grid_search_nn.best_estimator_
nn_pred = nn_best_model.predict(X_test)
nn_mse = mean_squared_error(y_test, nn_pred)
nn_r2 = r2_score(y_test, nn_pred)
print(f'Neural Network MSE: {nn_mse}, R2: {nn_r2}')

from xgboost import XGBRegressor

# XGBoost 回归
xgb_model = XGBRegressor(random_state=42)
param_grid_xgb = {
    'n_estimators': [100, 200, 300],
    'max_depth': [3, 5, 7]
}
grid_search_xgb = GridSearchCV(estimator=xgb_model, param_grid=param_grid_xgb, cv=5, scoring='neg_mean_squared_error')
grid_search_xgb.fit(X_train, y_train)

# 输出最佳参数
print(f'Best Parameters for XGBoost: {grid_search_xgb.best_params_}')

# 使用最佳参数训练模型
xgb_best_model = grid_search_xgb.best_estimator_
xgb_pred = xgb_best_model.predict(X_test)
xgb_mse = mean_squared_error(y_test, xgb_pred)
xgb_r2 = r2_score(y_test, xgb_pred)
print(f'XGBoost MSE: {xgb_mse}, R2: {xgb_r2}')

import matplotlib.pyplot as plt
import seaborn as sns

# 创建一个包含模型性能的 DataFrame
results = pd.DataFrame({
    'Model': ['Linear Regression', 'Random Forest', 'XGBoost', 'Neural Network'],
    'MSE': [lr_mse, rf_mse, xgb_mse, nn_mse],
    'R2': [lr_r2, rf_r2, xgb_r2, nn_r2]
})

# 绘制 MSE 对比图
plt.figure(figsize=(10, 6))
sns.barplot(x='Model', y='MSE', data=results, palette='viridis')
plt.title('Model Comparison: MSE')
plt.xlabel('Model')
plt.ylabel('Mean Squared Error')
plt.xticks(rotation=45)
plt.show()

# 绘制 R2 对比图
plt.figure(figsize=(10, 6))
sns.barplot(x='Model', y='R2', data=results, palette='viridis')
plt.title('Model Comparison: R2 Score')
plt.xlabel('Model')
plt.ylabel('R2 Score')
plt.xticks(rotation=45)
plt.show()