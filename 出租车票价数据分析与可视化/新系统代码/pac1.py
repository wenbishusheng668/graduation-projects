# -*- coding:utf-8 -*-
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']  # 设置中文字体为微软雅黑
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号
# 读取数据
data = pd.read_csv('data/data4.csv', encoding='utf8')

# 特征列
features = ['乘客数量', '乘车距离','城市等级','季节','性质']

# 处理时间列
data['上车时间'] = pd.to_datetime(data['上车时间'], format='%H:%M')
data['上车时间'] = data['上车时间'].dt.hour * 60 + data['上车时间'].dt.minute
features.append('上车时间')
target = '票价'

# 标签编码
label_encoderc = LabelEncoder()
label_encoderj = LabelEncoder()
label_encoder = LabelEncoder()

data['城市等级'] = label_encoderc.fit_transform(data['城市等级'])
data['季节'] = label_encoderj.fit_transform(data['季节'])
data['性质'] = label_encoder.fit_transform(data['性质'])

# 保存标签编码器
joblib.dump(label_encoderc, 'label_encoderc.pkl')
joblib.dump(label_encoderj, 'label_encoderj.pkl')
joblib.dump(label_encoder, 'label_encoder.pkl')

# 划分特征和目标
X = data[features]
y = data[target]

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 初始化模型
lr_model = LinearRegression()
rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
dt_model = DecisionTreeRegressor(random_state=42)
svm_model = SVR()

# 训练模型
lr_model.fit(X_train, y_train)
rf_model.fit(X_train, y_train)
dt_model.fit(X_train, y_train)
svm_model.fit(X_train, y_train)

# 预测结果
lr_pred = lr_model.predict(X_test)
rf_pred = rf_model.predict(X_test)
dt_pred = dt_model.predict(X_test)
svm_pred = svm_model.predict(X_test)

# 计算评估指标
lr_mse = mean_squared_error(y_test, lr_pred)
rf_mse = mean_squared_error(y_test, rf_pred)
dt_mse = mean_squared_error(y_test, dt_pred)
svm_mse = mean_squared_error(y_test, svm_pred)

lr_r2 = r2_score(y_test, lr_pred)
rf_r2 = r2_score(y_test, rf_pred)
dt_r2 = r2_score(y_test, dt_pred)
svm_r2 = r2_score(y_test, svm_pred)

# 保存训练后的模型
# joblib.dump(lr_model, 'linear_regression_model.pkl')
# joblib.dump(rf_model, 'random_forest_model.pkl')
# joblib.dump(dt_model, 'decision_tree_model.pkl')
# joblib.dump(svm_model, 'svm_model.pkl')

# 输出评估结果
print("线性回归模型:")
print(f"均方误差(MSE): {lr_mse}")
print(f"R2得分: {lr_r2}")

print("\n随机森林模型:")
print(f"均方误差(MSE): {rf_mse}")
print(f"R2得分: {rf_r2}")

print("\n决策树模型:")
print(f"均方误差(MSE): {dt_mse}")
print(f"R2得分: {dt_r2}")

print("\n支持向量机模型:")
print(f"均方误差(MSE): {svm_mse}")
print(f"R2得分: {svm_r2}")

models = ['线性回归', '随机森林', '决策树', '支持向量机']
mse_scores = [lr_mse, rf_mse, dt_mse, svm_mse]
r2_scores = [lr_r2, rf_r2, dt_r2, svm_r2]

# 创建绘图
plt.figure(figsize=(12, 6))

# 绘制 MSE 的柱状图
plt.subplot(1, 2, 1)
plt.bar(models, mse_scores, color='skyblue')
plt.title('MSE 比较')
plt.xlabel('模型')
plt.ylabel('均方误差(MSE)')

# 绘制 R2 得分的柱状图
plt.subplot(1, 2, 2)
plt.bar(models, r2_scores, color='salmon')
plt.title('R2 得分比较')
plt.xlabel('模型')
plt.ylabel('R2 得分')

# 调整布局，防止重叠
plt.tight_layout()

# 保存柱状图为图片
plt.savefig("static/comparison.png")
plt.show()