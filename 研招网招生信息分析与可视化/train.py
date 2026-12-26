import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error


# 创建DataFrame
from sklearn.tree import DecisionTreeRegressor

df = pd.read_csv('data.csv',encoding='utf8')

# 填补缺失值（例如，门类/专业为空的可以填充为一个默认值）
df['门类/专业'].fillna('未知', inplace=True)

# 对学校和专业进行Label Encoding
label_encoderx = LabelEncoder()
label_encoderz = LabelEncoder()
df['学校_encoded'] = label_encoderx.fit_transform(df['学校'])
df['专业_encoded'] = label_encoderz.fit_transform(df['门类/专业'])


# 特征和目标值
X = df[['学校_encoded', '专业_encoded']]
y = df['招生人数']

# 拆分训练集和测试集（使用80%的数据作为训练集，20%作为测试集）
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 初始化模型
models = {
    "Linear Regression": LinearRegression(),
    "Decision Tree": DecisionTreeRegressor(random_state=42),
    "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42)
}

# 存储每个模型的预测结果和误差
results = {}

# 训练模型并计算误差
for model_name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    results[model_name] = {
        "MAE": mae,
        "Predictions": y_pred
    }

# 输出每个模型的误差
for model_name, result in results.items():
    print(f"{model_name} MAE: {result['MAE']}")

    # # 输出每个模型的预测值
    # print(f"{model_name} Predictions: {result['Predictions']}\n")

# 使用模型进行新的预测
new_data = pd.DataFrame({
    '学校_encoded': label_encoderx.transform(['江苏大学']),
    '专业_encoded': label_encoderz.transform(['流体机械及工程'])
})

for model_name, model in models.items():
    predicted_admission = model.predict(new_data)
    print(f"{model_name} 预测的招生人数: {predicted_admission[0]}")
