import pandas as pd
import matplotlib.pyplot as plt


data = pd.read_csv('detail.csv', encoding='utf-8').copy()

plt.figure(figsize=(20, 10))
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体（Windows自带）
plt.rcParams['axes.unicode_minus'] = False
data.head()

aero = data['diqu'].value_counts()[1:15]
aero.plot(kind='bar', color='blue', alpha=0.5, rot=0)
plt.title('各区域房源数量')
plt.ylabel('数量')
plt.xlabel('地区')
plt.show()

data = pd.read_csv('detail.csv', encoding='utf-8').copy()
house_type = data['house_type'].str.split('卫', expand=True)[0].str.replace('室', '-').str.replace('厅', '-').value_counts()[:15]
house_type.plot(kind='line', color='yellow', alpha=0.5, rot=0)
plt.title('户型数量')
plt.ylabel('数量（套）')
plt.xlabel('户型')
plt.show()

import seaborn as sns
hot_data = pd.read_csv('detail.csv', encoding='utf-8').copy()
address = hot_data[['addr', 'price']].copy()
address['address'] = address['addr'].str.split(',', expand=True)[0]
address['money'] = address['price'].str.split('元', expand=True)[0]
data = address[['address', 'money']].value_counts()[:20].to_dict()
df = pd.DataFrame([
    {"道路": k[0], "数值": k[1], "计数": v}
    for k, v in data.items()
])

# 创建矩阵数据
matrix = df.pivot(index="道路", columns="数值", values="计数").fillna(0).astype(int)
sns.heatmap(
    matrix,
    annot=True,         # 显示数值
    fmt="d",            # 整数格式
    cmap="YlGnBu",      # 颜色方案
    linewidths=0.5,     # 单元格边框
    annot_kws={"size": 10}  # 数值字体大小
)

plt.title("道路租金分布热力图", fontsize=14)
plt.xlabel("租金（元）", fontsize=12)
plt.ylabel("道路名称", fontsize=12)

# 旋转x轴标签
plt.xticks(rotation=45, ha='right')

plt.tight_layout()
plt.show()

data= pd.read_csv('detail.csv', encoding='utf-8').copy()
floor_data = data['house_orientation'].str.split('/', expand=True)[1].value_counts()[:20]
floor_data.plot(kind='pie')
plt.title('各楼层房源数量')
plt.show()

from sklearn.metrics import make_scorer, mean_absolute_error, mean_squared_error, r2_score
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt  # 添加绘图库导入
from sklearn.model_selection import train_test_split, KFold, GridSearchCV
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
import joblib
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.metrics import make_scorer, mean_absolute_error, mean_squared_error, r2_score


data = pd.read_csv('detail.csv', encoding='utf-8')

# 统一列名格式（处理列名中的空格）
data.columns = data.columns.str.strip()
data_set = data[['price', 'payment', 'rental', 'house_type', 'house_orientation', 'aero', 'addr']].copy()

# ========== 价格列处理 ===# ... 省略其他代码 ...


# ==== 修改后代码 ====
# 分割并转换数值类型
data_set['price'] = data_set['price'].str.split('元').str[0]
data_set['price'] = pd.to_numeric(data_set['price'], errors='coerce')

# 删除无效数据（价格<=0的数据）
data_set = data_set[data_set['price'] > 0].reset_index(drop=True)

# ========== 特征工程 ===# ... 省略其他代码 ...


# ==== 修改后代码 ====
# 房屋结构解析
data_set[['室', '厅', '卫', '面积']] = data_set['house_type'].str.extract(
    r'(\d+)室(\d+)厅(\d+)卫(\d+)平').fillna(0).astype(int)

# 朝向和楼层处理
data_set[['朝向', '楼层']] = data_set['house_orientation'].str.split('/', expand=True)
data_set['总楼层'] = data_set['楼层'].str.extract(r'(\d+)层').fillna(0).astype(int)

# 地址解析
data_set['主要道路'] = data_set['addr'].str.split(',').str[0]



# ==== 修改后代码 ====
# 提前保存标签列
y = data_set['price'].copy()

# 删除原始文本列（确保删除price列）
data_clean = data_set.drop(
    ['price', 'house_type', 'house_orientation', 'addr', '楼层'],
    axis=1
)



# 类别型特征编码
categorical_cols = ['payment', 'rental', 'aero', '朝向', '主要道路']
encoder = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
encoded_features = encoder.fit_transform(data_clean[categorical_cols])
encoded_df = pd.DataFrame(
    encoded_features,
    columns=encoder.get_feature_names_out(categorical_cols)
)

# 数值型特征合并
numeric_cols = ['室', '厅', '卫', '面积', '总楼层']
final_data = pd.concat([
    data_clean[numeric_cols].reset_index(drop=True),
    encoded_df.reset_index(drop=True)
], axis=1)

X_train, X_test, y_train, y_test = train_test_split(
    final_data, y,  # 使用清理后的特征和提前保存的标签
    test_size=0.2,
    random_state=42
)

try:
    model = joblib.load('random_forest.pkl')
    print("模型已加载")
except FileNotFoundError:
    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=10,
        random_state=42
    )
    model.fit(X_train, y_train)
    # 定义评估指标集合
    scoring = {
        'MAE': make_scorer(mean_absolute_error, greater_is_better=False),
        'MSE': make_scorer(mean_squared_error, greater_is_better=False),
        'R2': 'r2'
    }

    # 设置十折交叉验证
    kfold = KFold(n_splits=10, shuffle=True, random_state=42)

# 构建超参数搜索空间
    param_grid = {
        'n_estimators': [100, 200, 300],
        'max_depth': [5, 10, 15, None],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4],
        'max_features': ['sqrt', 'log2']
    }

# 初始化带交叉验证的网格搜索
    grid_search = GridSearchCV(
        estimator=RandomForestRegressor(random_state=42),
        param_grid=param_grid,
        cv=kfold,
        scoring=scoring,
        refit='R2',  # 选择R2作为最终优化目标
        n_jobs=-1,   # 使用全部CPU核心
        verbose=2    # 显示详细训练过程
    )

# 执行网格搜索
    grid_search.fit(X_train, y_train)

    # 获取最佳模型
    best_model = grid_search.best_estimator_

    # 输出调优结果
    print(f"最佳参数组合: {grid_search.best_params_}")
    print(f"最佳R2分数: {grid_search.best_score_:.3f}")

    # 对比调优前后性能
    def evaluate_model(model, X, y):
        pred = model.predict(X)
        return {
            'MAE': mean_absolute_error(y, pred),
            'MSE': mean_squared_error(y, pred),
            'R2': r2_score(y, pred)
        }

    print("\n调优前基准模型性能:")
    base_model = RandomForestRegressor(
        n_estimators=200,
        max_depth=10,
        random_state=42
    )
    base_model.fit(X_train, y_train)
    print(evaluate_model(base_model, X_test, y_test))

    print("\n调优后最佳模型性能:")
    print(evaluate_model(best_model, X_test, y_test))

    # 保存最佳模型
    joblib.dump(best_model, 'random_forest.pkl')


# ========== 结果可视化 ===# ... 省略其他代码 ...


# ==== 修改后代码 ====
predict_price = model.predict(X_test)

plt.figure(figsize=(12, 6))
plt.plot(y_test.values, label='真实价格', marker='o', alpha=0.7)
plt.plot(predict_price, label='预测价格', linestyle='--', marker='x')
plt.xlabel('样本编号')
plt.ylabel('价格（元）')
plt.title('房价预测对比')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()




import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, KFold, GridSearchCV
from sklearn.svm import SVR
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, make_scorer
import joblib


data = pd.read_csv('detail.csv', encoding='utf-8')
data.columns = data.columns.str.strip()
data_set = data[['price', 'payment', 'rental', 'house_type', 'house_orientation', 'aero', 'addr']].copy()

# 处理价格列
data_set['price'] = data_set['price'].str.split('元').str[0]
data_set['price'] = pd.to_numeric(data_set['price'], errors='coerce')
data_set = data_set[data_set['price'] > 0].reset_index(drop=True)

# 房屋结构解析
data_set[['室', '厅', '卫', '面积']] = data_set['house_type'].str.extract(
    r'(\d+)室(\d+)厅(\d+)卫(\d+)平').fillna(0).astype(int)

# 朝向和楼层处理
data_set[['朝向', '楼层']] = data_set['house_orientation'].str.split('/', expand=True)
data_set['总楼层'] = data_set['楼层'].str.extract(r'(\d+)层').fillna(0).astype(int)

# 地址解析
data_set['主要道路'] = data_set['addr'].str.split(',').str[0]



y = data_set['price'].copy()
data_clean = data_set.drop(
    ['price', 'house_type', 'house_orientation', 'addr', '楼层'],
    axis=1
)

# 类别特征编码
categorical_cols = ['payment', 'rental', 'aero', '朝向', '主要道路']
encoder = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
encoded_features = encoder.fit_transform(data_clean[categorical_cols])
encoded_df = pd.DataFrame(
    encoded_features,
    columns=encoder.get_feature_names_out(categorical_cols)
)

# 合并特征
numeric_cols = ['室', '厅', '卫', '面积', '总楼层']
final_data = pd.concat([
    data_clean[numeric_cols].reset_index(drop=True),
    encoded_df.reset_index(drop=True)
], axis=1)


scaler = StandardScaler()
X_scaled = scaler.fit_transform(final_data)

# 划分数据集
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y,
    test_size=0.2,
    random_state=42
)
svr = SVR(
    C=1,
    epsilon=0.1,
    kernel='rbf',
    gamma='scale'
)
# svr.fit(X_train, y_train)
# joblib.dump(svr, 'svm_model.pkl')
try:
    model = joblib.load('svm_model.pkl')
    print("模型已加载")
except FileNotFoundError:
    # 构建处理管道
    svm_pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('svr', SVR())
    ])

    # 参数网格
    param_grid = {
        'svr__C': [0.1, 1, 10, 100],
        'svr__epsilon': [0.01, 0.1, 0.5],
        'svr__kernel': ['rbf', 'linear'],
        'svr__gamma': ['scale', 'auto']
    }

    # 评估指标
    scoring = {
        'MAE': make_scorer(mean_absolute_error, greater_is_better=False),
        'MSE': make_scorer(mean_squared_error, greater_is_better=False),
        'R2': 'r2'
    }

    # 交叉验证设置
    kfold = KFold(n_splits=5, shuffle=True, random_state=42)  # 减少交叉验证折数加速训练

    # 网格搜索
    grid_search = GridSearchCV(
        estimator=svm_pipeline,
        param_grid=param_grid,
        cv=kfold,
        scoring=scoring,
        refit='R2',
        n_jobs=-1,
        verbose=2
    )

    # 执行搜索
    grid_search.fit(final_data, y)  # 使用原始数据让pipeline处理标准化

    # 获取最佳模型
    best_model = grid_search.best_estimator_
    print(f"\n最佳参数组合: {grid_search.best_params_}")
    print(f"最佳R2分数: {grid_search.best_score_:.3f}")

    # 保存模型
    joblib.dump(best_model, 'svm_model.pkl')
    model = best_model


def evaluate_model(model, X, y):
    pred = model.predict(X)
    return {
        'MAE': mean_absolute_error(y, pred),
        'MSE': mean_squared_error(y, pred),
        'R2': r2_score(y, pred)
    }

print("\n模型性能评估:")
print(evaluate_model(model, X_test, y_test))



predict_price = model.predict(X_test)

plt.figure(figsize=(12, 6))
plt.plot(y_test.values, label='真实价格', marker='o', alpha=0.7)
plt.plot(predict_price, label='预测价格', linestyle='--', marker='x')
plt.xlabel('样本编号')
plt.ylabel('价格（元）')
plt.title('SVM房价预测对比')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
