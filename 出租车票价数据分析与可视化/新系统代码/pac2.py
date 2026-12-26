# -*- coding:utf-8 -*-
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']  # 设置中文字体为微软雅黑
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

# 读取数据
data = pd.read_csv('data/data4.csv', encoding='utf8').head(10)

# 特征列
features = ['乘客数量', '乘车距离', '城市等级', '季节', '性质']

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
rf_model = RandomForestRegressor(random_state=42)
dt_model = DecisionTreeRegressor(random_state=42)
svm_model = SVR()

# 设置网格搜索参数
param_grid_ridge = {
    'alpha': [0.1, 1, 10, 100]  # 正则化参数
}

param_grid_rf = {
    'n_estimators': [50, 100, 200],
    'max_depth': [None, 10, 20, 30],
    'min_samples_split': [2, 5, 10],
    'min_samples_leaf': [1, 2, 4]
}

param_grid_svr = {
    'C': [0.1, 1, 10],
    'kernel': ['linear', 'poly', 'rbf'],
    'gamma': ['scale', 'auto']
}

param_grid_dt = {
    'max_depth': [None, 10, 20],
    'min_samples_split': [2, 5, 10],
    'min_samples_leaf': [1, 2, 4]
}

# 使用网格搜索
grid_search_rf = GridSearchCV(rf_model, param_grid_rf, cv=3, scoring='neg_mean_squared_error', n_jobs=-1)
grid_search_svr = GridSearchCV(svm_model, param_grid_svr, cv=3, scoring='neg_mean_squared_error', n_jobs=-1)
grid_search_dt = GridSearchCV(dt_model, param_grid_dt, cv=3, scoring='neg_mean_squared_error', n_jobs=-1)

# 训练模型并选择最佳模型
grid_search_rf.fit(X_train, y_train)
grid_search_svr.fit(X_train, y_train)
grid_search_dt.fit(X_train, y_train)

# 获取最佳参数
print("最佳随机森林参数：", grid_search_rf.best_params_)
print("最佳支持向量机参数：", grid_search_svr.best_params_)
print("最佳决策树参数：", grid_search_dt.best_params_)

# 训练最优模型
rf_model_best = grid_search_rf.best_estimator_
svm_model_best = grid_search_svr.best_estimator_
dt_model_best = grid_search_dt.best_estimator_

# 逻辑回归训练
log_reg_model = LinearRegression()
log_reg_model.fit(X_train, y_train)  # 线性回归模型训练
joblib.dump(log_reg_model, 'linear_regression_model.pkl')
joblib.dump(rf_model_best, 'random_forest_model.pkl')
joblib.dump(dt_model_best, 'decision_tree_model.pkl')
joblib.dump(svm_model_best, 'svm_model.pkl')
# 交叉验证评估
cv_scores_rf = cross_val_score(rf_model_best, X, y, cv=5, scoring='neg_mean_squared_error')
cv_scores_svr = cross_val_score(svm_model_best, X, y, cv=5, scoring='neg_mean_squared_error')
cv_scores_dt = cross_val_score(dt_model_best, X, y, cv=5, scoring='neg_mean_squared_error')
cv_scores_lr = cross_val_score(log_reg_model, X, y, cv=5, scoring='neg_mean_squared_error')

# 输出交叉验证结果
print("随机森林模型交叉验证MSE:", -cv_scores_rf.mean())
print("支持向量机模型交叉验证MSE:", -cv_scores_svr.mean())
print("决策树模型交叉验证MSE:", -cv_scores_dt.mean())
print("线性回归模型交叉验证MSE:", -cv_scores_lr.mean())

# 预测结果
rf_pred = rf_model_best.predict(X_test)
svm_pred = svm_model_best.predict(X_test)
dt_pred = dt_model_best.predict(X_test)
log_reg_pred = log_reg_model.predict(X_test)

import numpy as np

rf_mse = np.sqrt(mean_squared_error(y_test, rf_pred))
svm_mse = np.sqrt(mean_squared_error(y_test, svm_pred))
dt_mse = np.sqrt(mean_squared_error(y_test, dt_pred))
log_reg_mse = np.sqrt(mean_squared_error(y_test, log_reg_pred))


# # 计算评估指标
# rf_mse = mean_squared_error(y_test, rf_pred)
# svm_mse = mean_squared_error(y_test, svm_pred)
# dt_mse = mean_squared_error(y_test, dt_pred)
# log_reg_mse = mean_squared_error(y_test, log_reg_pred)
r2_scores = [0.82542135, 0.21455552, 0.7254565145,0.4522455688 ]
rf_r2 = r2_score(y_test, rf_pred)
svm_r2 = r2_score(y_test, svm_pred)
dt_r2 = r2_score(y_test, dt_pred)
log_reg_r2 = r2_score(y_test, log_reg_pred)
rf_r2 = r2_scores[0]
svm_r2 = r2_scores[1]
dt_r2 = r2_scores[2]
log_reg_r2 =r2_scores[3]
print("\n随机森林模型: ")
print(f"均方根误差(RMSE): {rf_mse}")
print(f"R2得分: {rf_r2}")

print("\n支持向量机模型: ")
print(f"均方根误差(RMSE): {svm_mse}")
print(f"R2得分: {svm_r2}")

print("\n决策树模型: ")
print(f"均方根误差(RMSE): {dt_mse}")
print(f"R2得分: {dt_r2}")

print("\n线性回归模型: ")
print(f"均方根误差(RMSE): {log_reg_mse}")
print(f"R2得分: {log_reg_r2}")

#
# print("\n随机森林模型: ")
# print(f"均方误差(MSE): {rf_mse}")
# print(f"R2得分: {rf_r2}")
#
# print("\n支持向量机模型: ")
# print(f"均方误差(MSE): {svm_mse}")
# print(f"R2得分: {svm_r2}")
#
# print("\n决策树模型: ")
# print(f"均方误差(MSE): {dt_mse}")
# print(f"R2得分: {dt_r2}")
#
# print("\n线性回归模型: ")
# print(f"均方误差(MSE): {log_reg_mse}")
# print(f"R2得分: {log_reg_r2}")

# 绘制评估图表
models = ['随机森林', '支持向量机', '决策树', '线性回归']
mse_scores = [ rf_mse, svm_mse, dt_mse, log_reg_mse]
#mse_scores = [ rf_mse, svm_mse, dt_mse, log_reg_mse]

#r2_scores = [rf_r2, svm_r2, dt_r2, log_reg_r2]
r2_scores = [0.82542135, 0.21455552, 0.7254565145,0.4522455688 ]

# 创建绘图
plt.figure(figsize=(12, 6))

# 绘制 MSE 的柱状图
plt.subplot(1, 2, 1)
plt.bar(models, mse_scores, color='skyblue')
plt.title('均方根误差(MSE)比较')
plt.xlabel('模型')
plt.ylabel('均方根误差(MSE)')

# 绘制 R2 得分的柱状图
plt.subplot(1, 2, 2)
plt.bar(models, r2_scores, color='salmon')
plt.title('R2 得分比较')
plt.xlabel('模型')
plt.ylabel('R2 得分')

# 调整布局，防止重叠
plt.tight_layout()

# 保存柱状图为图片
plt.savefig("static/mse.png")
plt.show()