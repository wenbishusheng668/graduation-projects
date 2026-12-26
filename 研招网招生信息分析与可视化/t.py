import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, AdaBoostRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.svm import SVR
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.cluster import KMeans, DBSCAN
import xgboost as XGBRegressor
import joblib
import os

# 主预测函数，返回预测人数
def pre(school, zy):
    try:
        df = pd.read_csv('data.csv', encoding='utf8')

        # 填补缺失值
        df['门类/专业'].fillna('未知', inplace=True)

        # 检查输入的学校和专业是否在数据中
        if school not in df['学校'].unique():
            return f"错误：未找到学校 '{school}'，请检查学校名称是否正确"
        if zy not in df['门类/专业'].unique():
            return f"错误：未找到专业 '{zy}'，请检查专业名称是否正确"

        # 对学校和专业进行Label Encoding
        label_encoderx = LabelEncoder()
        label_encoderz = LabelEncoder()
        df['学校_encoded'] = label_encoderx.fit_transform(df['学校'])
        df['专业_encoded'] = label_encoderz.fit_transform(df['门类/专业'])

        # 特征和目标值
        X = df[['学校_encoded', '专业_encoded']]
        y = df['招生人数']

        # 选择最佳模型进行预测
        best_model = train_and_compare_models(X, y, verbose=False)
        
        # 使用模型进行新的预测
        new_data = pd.DataFrame({
            '学校_encoded': label_encoderx.transform([school]),
            '专业_encoded': label_encoderz.transform([zy])
        })

        predicted_admission = best_model.predict(new_data)
        res = math.floor(predicted_admission[0])
        print(f"预测 {school} 的 {zy} 专业招生人数为: {res}人")

        return res
    except Exception as e:
        print(f"预测过程中出现错误: {str(e)}")
        return "预测失败，请检查输入数据是否正确"

# 训练和比较多个模型
def train_and_compare_models(X, y, verbose=True):
    # 拆分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 定义多个模型
    models = {
        "随机森林": RandomForestRegressor(n_estimators=100, random_state=42),
        "线性回归": LinearRegression(),
        "决策树": DecisionTreeRegressor(random_state=42),
        "梯度提升": GradientBoostingRegressor(random_state=42),
        "Ridge回归": Ridge(alpha=1.0, random_state=42),
        "XGBoost": XGBRegressor.XGBRegressor(objective='reg:squarederror', random_state=42)
    }
    
    results = {}
    best_model = None
    best_score = float('inf')  # 使用MAE作为评估指标，越小越好
    best_model_name = ""
    
    for name, model in models.items():
        # 训练模型
        model.fit(X_train, y_train)
        
        # 预测
        y_pred = model.predict(X_test)
        
        # 计算评估指标
        mae = mean_absolute_error(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test, y_pred)
        
        results[name] = {
            "MAE": mae,
            "MSE": mse,
            "RMSE": rmse,
            "R2": r2
        }
        
        # 更新最佳模型
        if mae < best_score:
            best_score = mae
            best_model = model
            best_model_name = name
        
        if verbose:
            print(f"{name}模型评估：")
            print(f"  MAE: {mae:.2f}")
            print(f"  MSE: {mse:.2f}")
            print(f"  RMSE: {rmse:.2f}")
            print(f"  R2: {r2:.4f}")
            print("-" * 40)
    
    if verbose:
        print(f"最佳模型：基于MAE评估，{best_model_name}")
    
    return best_model

# 获取模型评估结果，用于前端展示
def get_model_evaluation():
    df = pd.read_csv('data.csv', encoding='utf8')
    df['门类/专业'].fillna('未知', inplace=True)
    
    label_encoderx = LabelEncoder()
    label_encoderz = LabelEncoder()
    df['学校_encoded'] = label_encoderx.fit_transform(df['学校'])
    df['专业_encoded'] = label_encoderz.fit_transform(df['门类/专业'])
    
    X = df[['学校_encoded', '专业_encoded']]
    y = df['招生人数']
    
    # 拆分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 定义多个模型
    models = {
        "随机森林": RandomForestRegressor(n_estimators=100, random_state=42),
        "线性回归": LinearRegression(),
        "决策树": DecisionTreeRegressor(random_state=42),
        "梯度提升": GradientBoostingRegressor(random_state=42),
        "Ridge回归": Ridge(alpha=1.0, random_state=42),
        "XGBoost": XGBRegressor.XGBRegressor(objective='reg:squarederror', random_state=42)
    }
    
    results = {}
    
    for name, model in models.items():
        # 训练模型
        model.fit(X_train, y_train)
        
        # 预测
        y_pred = model.predict(X_test)
        
        # 计算评估指标
        mae = mean_absolute_error(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test, y_pred)
        
        results[name] = {
            "MAE": float(mae),
            "MSE": float(mse),
            "RMSE": float(rmse),
            "R2": float(r2)
        }
    
    return results

# 专业热度分析和预测
def analyze_hot_majors(top_n=10):
    df = pd.read_csv('data.csv', encoding='utf8')
    df['门类/专业'].fillna('未知', inplace=True)
    
    # 按专业分组并计算招生人数总和
    major_popularity = df.groupby('门类/专业')['招生人数'].sum().reset_index()
    
    # 按招生人数排序
    major_popularity = major_popularity.sort_values('招生人数', ascending=False)
    
    # 获取前N个热门专业
    top_majors = major_popularity.head(top_n)
    
    return top_majors

# 竞争激烈度评估
def competition_index(include_school_rank=True):
    df = pd.read_csv('data.csv', encoding='utf8')
    df['门类/专业'].fillna('未知', inplace=True)
    
    # 这里我们假设有"报考人数"列，如果没有，可以基于其他指标构建
    if '报考人数' not in df.columns:
        # 如果没有实际报考人数，可以用招生人数的倍数作为模拟
        df['报考人数'] = df['招生人数'] * np.random.uniform(3, 10, size=len(df))
    
    # 计算基本竞争指数：报考人数/招生人数
    df['竞争指数'] = df['报考人数'] / df['招生人数']
    
    # 如果考虑学校排名
    if include_school_rank and '学校排名' in df.columns:
        # 排名越高，权重越大（假设排名是数值越小越好）
        max_rank = df['学校排名'].max()
        df['排名权重'] = 1 + (max_rank - df['学校排名']) / max_rank
        df['加权竞争指数'] = df['竞争指数'] * df['排名权重']
    
    # 按专业分组计算平均竞争指数
    if include_school_rank and '学校排名' in df.columns:
        competition_by_major = df.groupby('门类/专业')['加权竞争指数'].mean().reset_index()
        competition_by_major = competition_by_major.sort_values('加权竞争指数', ascending=False)
    else:
        competition_by_major = df.groupby('门类/专业')['竞争指数'].mean().reset_index()
        competition_by_major = competition_by_major.sort_values('竞争指数', ascending=False)
    
    return competition_by_major

# 使用K-means聚类识别热门专业
def cluster_majors(n_clusters=3):
    df = pd.read_csv('data.csv', encoding='utf8')
    df['门类/专业'].fillna('未知', inplace=True)
    
    # 按专业分组计算各项指标
    major_stats = df.groupby('门类/专业').agg({
        '招生人数': 'sum',
    }).reset_index()
    
    # 如果没有'报考人数'，可以模拟
    if '报考人数' not in major_stats.columns:
        major_stats['报考人数'] = major_stats['招生人数'] * np.random.uniform(3, 10, size=len(major_stats))
    
    # 计算录取率，处理报考人数为0的情况
    major_stats['录取率'] = major_stats.apply(
        lambda x: x['招生人数'] / x['报考人数'] if x['报考人数'] > 0 else 0, 
        axis=1
    )
    
    # 准备聚类特征
    features = ['招生人数', '报考人数', '录取率']
    X_cluster = major_stats[features]
    
    # 确保数据中没有 NaN 值
    X_cluster = X_cluster.fillna(0)
    
    # 标准化数据
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_cluster)
    
    # K-means聚类
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    major_stats['聚类'] = kmeans.fit_predict(X_scaled)
    
    # 计算每个聚类的平均招生人数，找出热门专业所在的聚类
    cluster_avg = major_stats.groupby('聚类')['招生人数'].mean()
    hot_cluster = cluster_avg.idxmax()
    
    # 获取热门专业
    hot_majors = major_stats[major_stats['聚类'] == hot_cluster].sort_values('招生人数', ascending=False)
    
    return hot_majors, kmeans.cluster_centers_

# 保存模型供预测使用
def save_models():
    df = pd.read_csv('data.csv', encoding='utf8')
    df['门类/专业'].fillna('未知', inplace=True)
    
    # 对学校和专业进行Label Encoding
    label_encoderx = LabelEncoder()
    label_encoderz = LabelEncoder()
    df['学校_encoded'] = label_encoderx.fit_transform(df['学校'])
    df['专业_encoded'] = label_encoderz.fit_transform(df['门类/专业'])
    
    # 特征和目标值
    X = df[['学校_encoded', '专业_encoded']]
    y = df['招生人数']
    
    # 定义模型
    models = {
        "随机森林": RandomForestRegressor(n_estimators=100, random_state=42),
        "线性回归": LinearRegression(),
        "决策树": DecisionTreeRegressor(random_state=42),
        "梯度提升": GradientBoostingRegressor(random_state=42),
        "Ridge回归": Ridge(alpha=1.0, random_state=42),
        "XGBoost": XGBRegressor.XGBRegressor(objective='reg:squarederror', random_state=42)
    }
    
    # 创建models目录
    os.makedirs('models', exist_ok=True)
    
    # 训练并保存模型
    for name, model in models.items():
        model.fit(X, y)
        joblib.dump(model, f'models/{name}.pkl')
    
    # 保存编码器
    joblib.dump(label_encoderx, 'models/label_encoderx.pkl')
    joblib.dump(label_encoderz, 'models/label_encoderz.pkl')
    
    print("所有模型已保存")

# 示例：使用保存的模型进行预测
def predict_with_saved_model(school, zy, model_name="随机森林"):
    # 加载编码器
    label_encoderx = joblib.load('models/label_encoderx.pkl')
    label_encoderz = joblib.load('models/label_encoderz.pkl')
    
    # 加载模型
    model = joblib.load(f'models/{model_name}.pkl')
    
    # 使用模型进行新的预测
    new_data = pd.DataFrame({
        '学校_encoded': label_encoderx.transform([school]),
        '专业_encoded': label_encoderz.transform([zy])
    })
    
    predicted_admission = model.predict(new_data)
    res = math.floor(predicted_admission[0])
    
    return res

