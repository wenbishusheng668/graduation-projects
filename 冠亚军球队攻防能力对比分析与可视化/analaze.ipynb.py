

# 导入所需的库
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from scipy import stats

# 读取数据
data = pd.read_csv("data1.csv",encoding='utf8')

# 1. 查看数据概况
print("数据概况：")
print(data.describe())



# 2. 去除冗余或无效数据
# 去掉重复行
data = data.drop_duplicates()

# 3. 处理缺失值（如果存在缺失值）
print("\n缺失值情况：")
print(data.isnull().sum())  # 查看缺失值情况
data = data.dropna()  # 如果有缺失值，选择删除行或列



# 4. 确保数据字段类型一致，特别是数值字段
data['attack_score'] = pd.to_numeric(data['attack_score'], errors='coerce')
data['defense_score'] = pd.to_numeric(data['defense_score'], errors='coerce')
data['possession'] = pd.to_numeric(data['possession'], errors='coerce')
data['goals_scored'] = pd.to_numeric(data['goals_scored'], errors='coerce')
data['goals_conceded'] = pd.to_numeric(data['goals_conceded'], errors='coerce')
data['matches_won'] = pd.to_numeric(data['matches_won'], errors='coerce')

# 5. 去除异常值：假设使用z-score法来检测和去除异常值
z_scores = np.abs(stats.zscore(data[['attack_score', 'defense_score', 'possession', 'goals_scored', 'goals_conceded', 'matches_won']]))
data_cleaned = data[(z_scores < 3).all(axis=1)]  # 保留z-score小于3的记录，排除异常值

# 6. 数据标准化（z-score标准化）
scaler = StandardScaler()
data_cleaned[['attack_score', 'defense_score', 'possession', 'goals_scored', 'goals_conceded', 'matches_won']] = scaler.fit_transform(data_cleaned[['attack_score', 'defense_score', 'possession', 'goals_scored', 'goals_conceded', 'matches_won']])

# 7. 查看清洗后的数据
print("\n清洗后的数据：")
print(data_cleaned.head())


# !pip install plotly
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
from ipywidgets import interact, widgets
import pandas as pd
from IPython.display import display
from ipywidgets import interact, Dropdown

def plot_bar_chart(season):
    # 筛选当前赛季的数据
    filtered_data = data[data["season"] == season]
    
    # 绘制柱状图：每个队伍的攻击与防守得分
    plt.figure(figsize=(12, 6))
    
    # 使用 seaborn 绘制每个队伍的柱状图
    sns.barplot(x="team", y="attack_score", data=filtered_data.head(100), color='blue', label="Attack Score")
    sns.barplot(x="team", y="defense_score", data=filtered_data.head(100), color='red', label="Defense Score")
    
    # 标题与标签
    plt.title(f"Attack vs Defense Scores for Teams in {season}")
    plt.ylabel("Score")
    plt.xlabel("Team")
    plt.legend(title="Score Type")
    
    plt.xticks(rotation=45, ha="right")  # 旋转x轴标签，防止重叠
    plt.tight_layout()  # 防止图像重叠
    plt.show()

# 创建赛季选择器
season_widget = widgets.Dropdown(
    options=data["season"].unique(),
    value=data["season"].iloc[0],
    description='Season:',
)

# 调用交互式函数
interact(plot_bar_chart, season=season_widget)







def plot_line_chart(team):
    # 筛选当前队伍的数据
    filtered_data = data[data["team"] == team]
    
    plt.figure(figsize=(10, 6))
    
    # 绘制攻击得分与防守得分的折线图
    sns.lineplot(x="season", y="attack_score", data=filtered_data, label="Attack Score", marker="o", color="blue")
    sns.lineplot(x="season", y="defense_score", data=filtered_data, label="Defense Score", marker="o", color="red")
    
    plt.title(f"Attack vs Defense Scores Over Seasons for {team}")
    plt.xlabel("Season")
    plt.ylabel("Score")
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.show()

# 2. 创建队伍选择器
team_widget = widgets.Dropdown(
    options=data["team"].unique(),
    value=data["team"].iloc[0],
    description='Team:',
)
interact(plot_line_chart, team=team_widget)





def plot_radar_chart(team):
    # 筛选当前队伍的数据
    filtered_data = data[data["team"] == team]

    # 提取各赛季的相关数据：攻击得分、防守得分、进球数、失球数
    categories = ['attack_score', 'defense_score', 'goals_scored', 'goals_conceded', 'matches_won']
    num_categories = len(categories)

    # 数据准备：为雷达图创建一个标准化的数组
    values = filtered_data[categories].mean().values

    # 归一化每个值，以便它们在相同的范围内
    values_normalized = [float(i) for i in values]
    
    # 创建角度，以便每个数据类别都可以对应一个角度
    angles = np.linspace(0, 2 * np.pi, num_categories, endpoint=False).tolist()

    # 为了封闭雷达图，确保最后一个值与第一个值相同
    values_normalized += values_normalized[:1]
    angles += angles[:1]

    # 创建雷达图
    plt.figure(figsize=(8, 8))
    ax = plt.subplot(111, polar=True)
    
    ax.fill(angles, values_normalized, color='blue', alpha=0.25)
    ax.plot(angles, values_normalized, color='blue', linewidth=2)

    ax.set_yticklabels([])  # 隐藏径向坐标
    ax.set_xticks(angles[:-1])  # 设置每个角度的位置
    ax.set_xticklabels(categories, fontsize=12)

    plt.title(f"Radar Chart of {team}'s Performance (Average Over Seasons)", size=15)
    plt.tight_layout()
    plt.show()

# 2. 创建队伍选择器
team_widget = widgets.Dropdown(
    options=data["team"].unique(),
    value=data["team"].iloc[0],
    description='Team:',
)

# 3. 创建雷达图交互式控件
interact(plot_radar_chart, team=team_widget)

heatmap_data = data.pivot_table(index='team', columns='season', values=['attack_score', 'defense_score', 'possession', 'goals_scored', 'goals_conceded', 'matches_won'])

# 2. 绘制热力图
plt.figure(figsize=(12, 8))
sns.heatmap(heatmap_data.head(10), annot=True, cmap='coolwarm', fmt='.2f', linewidths=0.5)
plt.title("Heatmap of Team Performance by Season", fontsize=16)
plt.show()

def plot_pie_chart(season):
    # 筛选出当前赛季的数据
    filtered_data = data[data["season"] == season]
    
    # 计算每个队伍的总得分
    filtered_data['total_score'] = filtered_data['attack_score'] + filtered_data['defense_score'] + filtered_data['goals_scored']
    
    # 计算每个队伍得分占比
    total_score_sum = filtered_data['total_score'].sum()
    filtered_data['score_percentage'] = filtered_data['total_score'] / total_score_sum * 100
    filtered_data = filtered_data.head(20)
    # 绘制饼状图
    plt.figure(figsize=(8, 8))
    plt.pie(filtered_data['score_percentage'], labels=filtered_data['team'], autopct='%1.1f%%', startangle=140)
    plt.title(f"Score Distribution by Team in {season}")
    plt.axis('equal')  # 保证饼图为圆形
    plt.show()

# 2. 创建赛季选择器
season_widget = widgets.Dropdown(
    options=data["season"].unique(),
    value=data["season"].iloc[0],
    description='Season:',
)

# 3. 调用交互式函数
interact(plot_pie_chart, season=season_widget)

import pandas as pd
from sklearn.preprocessing import StandardScaler

# 示例数据（假设数据已经加载到 `data` DataFrame）
# 数据列：team, season, attack_score, defense_score, goals_scored, goals_conceded, matches_won

# 选择需要用于建模的特征列
features = ["attack_score", "defense_score", "goals_scored", "goals_conceded", "matches_won"]

# 标准化数据
scaler = StandardScaler()
data_scaled = scaler.fit_transform(data[features])

# 如果需要将数据分为训练集和测试集
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(data_scaled, data["team"], test_size=0.2, random_state=42)


from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
# !pip install --upgrade scikit-learn threadpoolctl


# 聚类：选择聚类的数量
kmeans = KMeans(n_clusters=3, random_state=42)
print(data_scaled)
data['cluster'] = kmeans.fit_predict(data_scaled)

# 可视化聚类结果
plt.figure(figsize=(10, 6))
plt.scatter(data["attack_score"], data["defense_score"], c=data['cluster'], cmap='viridis')
plt.title("Clustering of Teams Based on Attack and Defense Scores")
plt.xlabel("Attack Score")
plt.ylabel("Defense Score")
plt.show()



from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeRegressor
# 对球队名称进行编码
label_encoder = LabelEncoder()
data['team_encoded'] = label_encoder.fit_transform(data['team'])

# 更新训练数据，使用编码后的球队名称作为目标变量
y_train_encoded = label_encoder.transform(y_train)
y_test_encoded = label_encoder.transform(y_test)

# 决策树模型
tree_model = DecisionTreeRegressor(random_state=42)

# 训练模型
tree_model.fit(X_train, y_train_encoded)

# 预测并评估
y_pred = tree_model.predict(X_test)
y_pred_decoded = label_encoder.inverse_transform(y_pred.astype(int))  # 解码预测结果

# 评估模型
from sklearn.metrics import mean_absolute_error
mae = mean_absolute_error(y_test_encoded, y_pred.astype(int))
print(f"Mean Absolute Error: {mae}")





from sklearn.svm import SVR
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

# 对球队名称进行编码
label_encoder = LabelEncoder()
data['team_encoded'] = label_encoder.fit_transform(data['team'])

# 更新训练数据，使用编码后的球队名称作为目标变量
X = data[['attack_score', 'defense_score', 'possession']]  # 选择特征
y = data['team_encoded']  # 使用编码后的球队作为目标变量

# 分割训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 创建SVR模型
svm_model = SVR(kernel='rbf')  # 使用径向基核函数（rbf）

# 训练模型
svm_model.fit(X_train, y_train)

# 预测并评估
y_pred = svm_model.predict(X_test)

# SVM模型返回的预测值是连续的，我们将其四舍五入并解码回原始标签
y_pred_rounded = y_pred.round().astype(int)  # 对预测结果四舍五入并转换为整数
y_pred_decoded = label_encoder.inverse_transform(y_pred_rounded)  # 解码预测结果

# 计算并打印平均绝对误差
mae = mean_absolute_error(y_test, y_pred_rounded)
print(f"Mean Absolute Error: {mae}")



from sklearn.tree import DecisionTreeRegressor, plot_tree
from sklearn.model_selection import GridSearchCV
import matplotlib.pyplot as plt

# 决策树的超参数网格
param_grid = {
    'max_depth': [3, 5, 10, None],
    'min_samples_split': [2, 5, 10],
    'min_samples_leaf': [1, 2, 4]
}

# 创建并训练决策树模型
tree_model = DecisionTreeRegressor(random_state=42)
grid_search = GridSearchCV(tree_model, param_grid, cv=5, scoring='neg_mean_absolute_error')

# 拟合数据
grid_search.fit(X_train, y_train)

# 打印最佳参数
print(f"Best Parameters: {grid_search.best_params_}")

# 绘制最佳决策树
best_tree_model = grid_search.best_estimator_

# 确保模型已训练
if hasattr(best_tree_model, 'tree_'):
    plt.figure(figsize=(12, 8))
    plot_tree(best_tree_model, filled=True, feature_names=X_train.columns, class_names=label_encoder.classes_)
    plt.show()
else:
    print("模型尚未训练，无法绘制决策树")


