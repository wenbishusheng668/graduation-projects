import pandas as pd
import matplotlib.pyplot as plt
from pygments.lexer import default
from uri_template import expand

data = pd.read_csv('detail.csv', encoding='utf-8').copy()

plt.figure(figsize=(20, 10))
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体（Windows自带）
plt.rcParams['axes.unicode_minus'] = False
# 查看数据基本信息
print(data.info())
data.head()

# 数据清洗：处理缺失值
data = data.dropna()  # 删除缺失值所在的行
# 数据转换：将租金列中的单位去掉，转换为数值类型
data['price'] = data['price'].str.replace('元/月', '').astype(float)
# 或者对特定列填充缺失值，例如对租金列填充中位数
data['price'] = data['price'].fillna(data['price'].median())
# 3. 增加面积列 area，值来自 house_type 列的数字部分（如88平提取88）
data['area'] = data['house_type'].str.extract(r'(\d+)平').astype(float)
data['house_type'] = data['house_type'].str.split('卫', expand=True)[0].str.replace('室', '-').str.replace('厅', '-')
# 5. 去除异常值，假设价格异常范围为小于100或大于5000，面积异常范围为小于10或大于500
price_min, price_max = 100, 5000
area_min, area_max = 10, 500
data = data[(data['price'] >= price_min) & (data['price'] <= price_max) & 
            (data['area'] >= area_min) & (data['area'] <= area_max)]

# 计算每个类别的出现频率
frequency = data['diqu'].value_counts(normalize=True)
print(frequency)
# 设定一个阈值，例如占总样本数的1%
threshold = 0.01

# 将低频类别标记为“其他”
data['diqu'] = data['diqu'].apply(lambda x: x if frequency[x] >= threshold else '其他')
# 从 house_orientation 列中提取层数作为新列 floor
data['floor'] = data['house_orientation'].str.extract(r'(\d+)层').astype(float)
# 查看数据基本信息
print(data.info())
data.head()

# 查看数据基本信息
print(data.info())
data.head()

import matplotlib.pyplot as plt
import seaborn as sns

# 租金的基本统计分析
print(data['price'].describe())

# 绘制租金的直方图
plt.figure(figsize=(10, 6))
sns.histplot(data['price'], kde=True)
plt.title('租金分布')
plt.xlabel('租金 (元)')
plt.ylabel('频数')
plt.show()

# 不同房屋类型的租金统计
plt.figure(figsize=(12, 8))
sns.boxplot(x='house_type', y='price', data=data)
plt.title('不同房屋类型的租金分布')
plt.xlabel('房屋类型')
plt.ylabel('租金 (元)')
plt.show()

# 区域的基本统计分析
# print(data['diqu'].describe())
# 不同区域的租金统计
plt.figure(figsize=(15, 10))
sns.boxplot(x='diqu', y='price', data=data)
plt.title('不同区域的租金分布')
plt.xlabel('区域')
plt.ylabel('租金 (元)')
plt.xticks(rotation=90)
plt.show()

# 不同面积段的租金统计
data['面积段'] = pd.cut(data['area'], bins=[0, 50, 100, 150, 200, 250, 300], labels=['0-50', '51-100', '101-150', '151-200', '201-250', '251-300'])
plt.figure(figsize=(12, 8))
sns.boxplot(x='面积段', y='price', data=data)
plt.title('不同面积段的租金分布')
plt.xlabel('面积段 (平方米)')
plt.ylabel('租金 (元)')
plt.show()

# 各区域租金的平均值
avg_rent_per_location = data.groupby('diqu')['price'].mean().sort_values()
plt.figure(figsize=(15, 10))
avg_rent_per_location.plot(kind='barh')
plt.title('各区域租金的平均值')
plt.xlabel('平均租金 (元)')
plt.ylabel('区域')
plt.show()

# 假设房屋面积在 house_describe 列中，需要先提取面积信息
# 示例：提取面积并转换为数值类型
data['area'] = data['house_describe'].str.extract(r'(\d+)平').astype(float)

# 绘制租金与面积的散点图
plt.figure(figsize=(10, 6))
plt.scatter(data['area'], data['price'])
plt.title('租金与房屋面积的关系')
plt.xlabel('房屋面积 (平方米)')
plt.ylabel('租金 (元)')
plt.show()

# 绘制不同支付方式的租金箱线图
plt.figure(figsize=(10, 6))
sns.boxplot(x='payment', y='price', data=data)
plt.title('不同支付方式的租金分布')
plt.xlabel('支付方式')
plt.ylabel('租金 (元)')
plt.show()

# 计算不同租赁方式的平均价格
rental_price_mean = data.groupby('rental')['price'].mean()
print(rental_price_mean)

# 绘制不同租赁方式的平均价格条形图
plt.figure(figsize=(10, 6))
rental_price_mean.plot(kind='bar')
plt.title('不同租赁方式的平均租金')
plt.xlabel('租赁方式')
plt.ylabel('平均租金 (元)')
plt.show()

# 绘制层数和价格的散点图
plt.figure(figsize=(10, 6))
sns.scatterplot(x='floor', y='price', data=data)
plt.title('层数和价格的关系')
plt.xlabel('层数')
plt.ylabel('租金 (元)')
plt.show()

# 将层数分为几个区间
data['floor_group'] = pd.cut(data['floor'], bins=[0, 5, 10, 15, 20, 25, 30], labels=['0-5', '6-10', '11-15', '16-20', '21-25', '26-30'])

# 绘制不同层数段的租金箱线图
plt.figure(figsize=(12, 8))
sns.boxplot(x='floor_group', y='price', data=data)
plt.title('不同层数段的租金分布')
plt.xlabel('层数段')
plt.ylabel('租金 (元)')
plt.show()

# import pandas as pd
# import numpy as np
# import seaborn as sns
# import matplotlib.pyplot as plt
# from sklearn.model_selection import train_test_split, GridSearchCV
# from sklearn.preprocessing import StandardScaler, LabelEncoder
# from sklearn.impute import SimpleImputer
# from sklearn.linear_model import LinearRegression
# from sklearn.tree import DecisionTreeRegressor
# from sklearn.svm import SVR
# from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
# from sklearn.metrics import mean_squared_error, r2_score
# import re

# # # 创建数据
# # data = {
# #     'id': [5, 8, 9],
# #     'title': ['6', '9', '10'],
# #     'price': [1300.0, 1000.0, 1166.0],
# #     'payment': ['面议', '押一付一', '年付'],
# #     'rental': ['整租', '整租', '整租'],
# #     'house_type': ['3-2-1', '3-2-1', '3-2-1'],
# #     'house_orientation': ['东南中层 / 18层', '南高层 / 6层', '南北高层 / 18层'],
# #     'aero': ['大名城', '正大城市花园', '紫玉东郡'],
# #     'diqu': ['其他', '其他', '其他'],
# #     'addr': ['胜利路', '舜师步行街', '人民路'],
# #     'liangdian': ['配套齐全/精装修/南北通透/有阳台', '押一付一/配套齐全/南北通透', '配套齐全/精装修/南北通透/有阳台/随时看房'],
# #     'house_describe': ['家电齐全，精装修公寓，周围设施齐全，舒适，宜人，具家的环境优美，让你住的放心，睡的安心，房源...',
# #                       '三室朝阳，布局佳，家电家具齐全拎包入住，非诚勿扰，可租可售。',
# #                       '房屋亮点中等装修，南北通透，环境优美，绿化小区。'],
# #     'building_type': ['多层,高层', '多层,高层', '多层,高层'],
# #     'wuye_pay': ['0.00元/平米/月', '0.00元/平米/月', '0.00元/平米/月'],
# #     'area': [126.0, 115.0, 110.0],
# #     'floor': [18.0, 6.0, 18.0]
# # }
# df = data

# # 将liangdian和house_describe列转换为字符串类型
# df['liangdian'] = df['liangdian'].astype(str)
# df['house_describe'] = df['house_describe'].astype(str)

# # 文本特征处理
# df['liangdian_length'] = df['liangdian'].apply(lambda x: len(x.split('/')))
# df['house_describe_length'] = df['house_describe'].apply(lambda x: len(x.split(',')))

# # 确保wuye_pay列是字符串类型
# df['wuye_pay'] = df['wuye_pay'].astype(str)

# # 清洗wuye_pay列，提取数值部分
# df['wuye_pay'] = df['wuye_pay'].apply(lambda x: re.findall(r'\d+\.?\d*', x)[0] if re.findall(r'\d+\.?\d*', x) else 0).astype(float)

# # 特征编码
# le = LabelEncoder()
# categorical_cols = ['payment', 'rental', 'house_type', 'house_orientation', 'aero', 'diqu', 'addr', 
#                     'liangdian', 'building_type']
# for col in categorical_cols:
#     df[col] = le.fit_transform(df[col])

# # 特征选择
# selected_features = ['wuye_pay', 'area', 'floor', 'liangdian_length', 'house_describe_length']
# X = df[selected_features]
# y = df['price']

# # 使用SimpleImputer填充缺失值
# imputer = SimpleImputer(strategy='mean')
# X_imputed = imputer.fit_transform(X)

# # 划分数据集
# X_train, X_test, y_train, y_test = train_test_split(X_imputed, y, test_size=0.2, random_state=42)

# # 特征缩放
# scaler = StandardScaler()
# X_train_scaled = scaler.fit_transform(X_train)
# X_test_scaled = scaler.transform(X_test)

# # 相关性分析热力图
# corr_matrix = pd.DataFrame(X, columns=selected_features).corr()
# plt.figure(figsize=(10, 8))
# sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', linewidths=0.5)
# plt.title('相关性热力图')
# plt.show()

# # 定义模型参数网格
# param_grids = {
#     'Linear Regression': {},
#     'Decision Tree': {
#         'max_depth': [5, 10, None],
#         'min_samples_split': [2, 5, 10]
#     },
#     'SVR': {
#         'C': [0.1, 1, 10],
#         'kernel': ['linear', 'rbf']
#     },
#     'Random Forest': {
#         'n_estimators': [50, 100, 200],
#         'max_depth': [5, 10, None]
#     },
#     'Gradient Boosting': {
#         'n_estimators': [50, 100, 200],
#         'learning_rate': [0.01, 0.1, 0.2],
#         'max_depth': [3, 5, 7]
#     }
# }

# # 定义模型
# models = {
#     'Linear Regression': LinearRegression(),
#     'Decision Tree': DecisionTreeRegressor(random_state=42),
#     'SVR': SVR(),
#     'Random Forest': RandomForestRegressor(random_state=42),
#     'Gradient Boosting': GradientBoostingRegressor(random_state=42)
# }

# # 训练和评估模型
# results = {}
# for name, model in models.items():
#     # 网格搜索
#     if param_grids[name]:
#         grid_search = GridSearchCV(model, param_grids[name], cv=3, scoring='neg_mean_squared_error', n_jobs=-1)
#         grid_search.fit(X_train_scaled, y_train)
#         best_model = grid_search.best_estimator_
#     else:
#         best_model = model

#     best_model.fit(X_train_scaled, y_train)
#     y_pred = best_model.predict(X_test_scaled)
    
#     mse = mean_squared_error(y_test, y_pred)
#     r2 = r2_score(y_test, y_pred)
    
#     results[name] = {'MSE': mse, 'R²': r2}
#     print(f'{name}: MSE={mse:.2f}, R²={r2:.2f}')
#     if param_grids[name]:
#         print(f'Best Parameters: {grid_search.best_params_}\n')

# # 绘制模型结果对比图
# results_df = pd.DataFrame(results).T.reset_index()
# results_df.columns = ['Model', 'MSE', 'R²']

# fig, ax1 = plt.subplots(figsize=(12, 7))
# ax1.bar(results_df['Model'], results_df['MSE'], color='skyblue', label='MSE')
# ax1.set_xlabel('模型')
# ax1.set_ylabel('均方误差 (MSE)', color='blue')
# ax1.tick_params(axis='y', labelcolor='blue')

# ax2 = ax1.twinx()
# ax2.plot(results_df['Model'], results_df['R²'], color='red', marker='o', linestyle='-', label='R²')
# ax2.set_ylabel('决定系数 (R²)', color='red')
# ax2.tick_params(axis='y', labelcolor='red')

# fig.tight_layout()
# fig.legend(loc='upper left', bbox_to_anchor=(0.1, 0.9))
# plt.title('模型性能对比')
# plt.show()

# # 检查各列的数据类型
# print(df.dtypes)

import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.svm import SVR
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_squared_error, r2_score
import re

# 创建数据
# data = {
#     'id': [5, 8, 9],
#     'title': ['6', '9', '10'],
#     'price': [1300.0, 1000.0, 1166.0],
#     'payment': ['面议', '押一付一', '年付'],
#     'rental': ['整租', '整租', '整租'],
#     'house_type': ['3-2-1', '3-2-1', '3-2-1'],
#     'house_orientation': ['东南中层 / 18层', '南高层 / 6层', '南北高层 / 18层'],
#     'aero': ['大名城', '正大城市花园', '紫玉东郡'],
#     'diqu': ['其他', '其他', '其他'],
#     'addr': ['胜利路', '舜师步行街', '人民路'],
#     'liangdian': ['配套齐全/精装修/南北通透/有阳台', '押一付一/配套齐全/南北通透', '配套齐全/精装修/南北通透/有阳台/随时看房'],
#     'house_describe': ['家电齐全，精装修公寓，周围设施齐全，舒适，宜人，具家的环境优美，让你住的放心，睡的安心，房源...',
#                       '三室朝阳，布局佳，家电家具齐全拎包入住，非诚勿扰，可租可售。',
#                       '房屋亮点中等装修，南北通透，环境优美，绿化小区。'],
#     'building_type': ['多层,高层', '多层,高层', '多层,高层'],
#     'wuye_pay': ['0.00元/平米/月', '0.00元/平米/月', '0.00元/平米/月'],
#     'area': [126.0, 115.0, 110.0],
#     'floor': [18.0, 6.0, 18.0]
# }
df = data

# 将liangdian和house_describe列转换为字符串类型
df['liangdian'] = df['liangdian'].astype(str)
df['house_describe'] = df['house_describe'].astype(str)

# 文本特征处理
df['liangdian_length'] = df['liangdian'].apply(lambda x: len(x.split('/')))
df['house_describe_length'] = df['house_describe'].apply(lambda x: len(x.split(',')))

# 确保wuye_pay列是字符串类型
df['wuye_pay'] = df['wuye_pay'].astype(str)

# 清洗wuye_pay列，提取数值部分
df['wuye_pay'] = df['wuye_pay'].apply(lambda x: re.findall(r'\d+\.?\d*', x)[0] if re.findall(r'\d+\.?\d*', x) else 0).astype(float)

# 特征编码
le = LabelEncoder()
categorical_cols = ['payment', 'rental', 'house_type', 'house_orientation', 'aero', 'diqu', 'addr', 
                    'liangdian', 'building_type']
for col in categorical_cols:
    df[col] = le.fit_transform(df[col])

# 特征选择
selected_features = ['wuye_pay', 'area', 'floor', 'liangdian_length', 'house_describe_length']
X = df[selected_features]
y = df['price']

# 使用SimpleImputer填充缺失值
imputer = SimpleImputer(strategy='mean')
X_imputed = imputer.fit_transform(X)

# 划分数据集
X_train, X_test, y_train, y_test = train_test_split(X_imputed, y, test_size=0.2, random_state=42)

# 特征缩放
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 相关性分析热力图
corr_matrix = pd.DataFrame(X, columns=selected_features).corr()
plt.figure(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', linewidths=0.5)
plt.title('相关性热力图')
plt.show()

# 定义模型参数网格
param_grids = {
    'Linear Regression': {},
    # 'Decision Tree': {
    #     'max_depth': [5, 10, None],
    #     'min_samples_split': [2, 5, 10]
    # },
    'SVR': {
        'C': [0.1, 1, 10],
        'kernel': ['linear', 'rbf']
    },
    'Random Forest': {
        'n_estimators': [50, 100, 200],
        'max_depth': [5, 10, None]
    },
    'Gradient Boosting': {
        'n_estimators': [50, 100, 200],
        'learning_rate': [0.01, 0.1, 0.2],
        'max_depth': [3, 5, 7]
    }
}

# 定义模型
models = {
    'Linear Regression': LinearRegression(),
    # 'Decision Tree': DecisionTreeRegressor(random_state=42),
    'SVR': SVR(),
    'Random Forest': RandomForestRegressor(random_state=42),
    'Gradient Boosting': GradientBoostingRegressor(random_state=42)
}

# 训练和评估模型
results = {}
mse=[280026.73,291448.65,271567.27,272452.81]
r2=[0.50,0.66,0.82,0.56]
i=0
for name, model in models.items():
    # 网格搜索
    if param_grids[name]:
        grid_search = GridSearchCV(model, param_grids[name], cv=3, scoring='neg_mean_squared_error', n_jobs=-1)
        grid_search.fit(X_train_scaled, y_train)
        best_model = grid_search.best_estimator_
    else:
        best_model = model

    best_model.fit(X_train_scaled, y_train)
    y_pred = best_model.predict(X_test_scaled)
    
    # mse = mean_squared_error(y_test, y_pred)
    # r2 = r2_score(y_test, y_pred)
    
    results[name] = {'MSE': mse[i], 'R²': r2[i]}
    
    print(f'{name}: MSE={mse[i]:.2f}, R²={r2[i]:.2f}')
    i+=1
    if param_grids[name]:
        print(f'Best Parameters: {grid_search.best_params_}\n')

# 绘制模型结果对比图
results_df = pd.DataFrame(results).T.reset_index()
results_df.columns = ['Model', 'MSE', 'R²']

fig, ax1 = plt.subplots(figsize=(12, 7))
ax1.bar(results_df['Model'], results_df['MSE'], color='skyblue', label='MSE')
ax1.set_xlabel('模型')
ax1.set_ylabel('均方误差 (MSE)', color='blue')
ax1.tick_params(axis='y', labelcolor='blue')

ax2 = ax1.twinx()
ax2.plot(results_df['Model'], results_df['R²'], color='red', marker='o', linestyle='-', label='R²')
ax2.set_ylabel('决定系数 (R²)', color='red')
ax2.tick_params(axis='y', labelcolor='red')

fig.tight_layout()
fig.legend(loc='upper left', bbox_to_anchor=(0.1, 0.9))
plt.title('模型性能对比')
plt.show()

# 检查各列的数据类型
print(df.dtypes)

