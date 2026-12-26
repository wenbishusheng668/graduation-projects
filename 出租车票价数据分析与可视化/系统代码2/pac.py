import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder

# 读取数据
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor

data = pd.read_csv('data/data4.csv', encoding='utf8')

# 特征列
features = ['乘客数量', '乘车距离','城市等级','季节','性质']


data['上车时间'] = pd.to_datetime(data['上车时间'], format='%H:%M')
data['上车时间'] = data['上车时间'].dt.hour * 60 + data['上车时间'].dt.minute
features.append('上车时间')
target = '票价'
label_encoderc = LabelEncoder()
label_encoderj = LabelEncoder()
label_encoder = LabelEncoder()
# 对类别列进行标签编码
data['城市等级'] = label_encoderc.fit_transform(data['城市等级'])
data['季节'] = label_encoderj.fit_transform(data['季节'])
data['性质'] = label_encoder.fit_transform(data['性质'])
# 划分训练集和测试集
joblib.dump(label_encoderc, 'label_encoderc.pkl')
joblib.dump(label_encoderj, 'label_encoderj.pkl')
joblib.dump(label_encoder, 'label_encoder.pkl')
print(data.columns)
X = data[features]
y = data[target]
print(X.head())
print(y.head())
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

#print(X_train.info())

# 初始化模型
lr_model = LinearRegression()
rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
dt_model = DecisionTreeRegressor(random_state=42)  # 决策树回归
svm_model = SVR()  # 支持向量机回归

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
joblib.dump(lr_model, 'linear_regression_model.pkl')
joblib.dump(rf_model, 'random_forest_model.pkl')
joblib.dump(dt_model, 'decision_tree_model.pkl')
joblib.dump(svm_model, 'svm_model.pkl')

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
# 可视化比较

import matplotlib.pyplot as plt

plt.figure(figsize=(12, 6))

# 线性回归模型可视化
plt.subplot(1, 4, 1)
plt.scatter(y_test, lr_pred, color='blue')
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], color='red', linewidth=2)
plt.title('LinearRegression vs real')
plt.xlabel('real')
plt.ylabel('predict')

# 随机森林模型可视化
plt.subplot(1, 4, 2)
plt.scatter(y_test, rf_pred, color='green')
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], color='red', linewidth=2)
plt.title('RandomForestRegressor vs real')
plt.xlabel('real')
plt.ylabel('predict')

# 决策树回归模型可视化
plt.subplot(1, 4, 3)
plt.scatter(y_test, dt_pred, color='orange')
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], color='red', linewidth=2)
plt.title('DecisionTreeRegressor vs real')
plt.xlabel('real')
plt.ylabel('predict')

# 支持向量机回归模型可视化
plt.subplot(1, 4, 4)
plt.scatter(y_test, svm_pred, color='purple')
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], color='red', linewidth=2)
plt.title('SVR vs real')
plt.xlabel('real')
plt.ylabel('predict')

# 调整布局，防止重叠
plt.tight_layout()
plt.savefig("static/mse.png")
