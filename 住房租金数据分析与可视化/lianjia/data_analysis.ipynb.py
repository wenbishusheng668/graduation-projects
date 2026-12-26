import pandas as pd
import matplotlib.pyplot as plt
from pygments.lexer import default
from uri_template import expand

data = pd.read_csv('detail.csv', encoding='utf-8').copy()

plt.figure(figsize=(20, 10))
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体（Windows自带）
plt.rcParams['axes.unicode_minus'] = False
data.head()

aero = data['diqu'].value_counts()[1:12]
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

data= pd.read_csv('detail.csv', encoding='utf-8').copy()
floor_data = data['house_orientation'].str.split('/', expand=True)[1].value_counts()[:20]
floor_data.plot(kind='pie')
plt.title('各楼层房源数量')
plt.show()

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 读取数据（请确保文件路径正确）
data = pd.read_csv('detail.csv', encoding='utf-8')

# 清洗价格数据：移除"元/月"并转换为整型
data['price'] = data['price'].str.replace('元/月', '').astype(int)

# 定义分箱区间和标签
bins = [0, 500, 1000, 1500, 2000, 2500, 3000, 5000, 10000]
labels = [
    '0-500￥', '500-1000￥', '1000-1500￥',
    '1500-2000￥', '2000-2500￥', '2500-3000￥',
    '3000-5000￥', '5000-10000￥'
]

# 执行分箱操作（左闭右开区间）
data['price_interval'] = pd.cut(
    data['price'],
    bins=bins,
    labels=labels,
    right=False  # 设置为左闭右开区间
)

# 统计各区间的数量并确保顺序正确
price_dist = data['price_interval'].value_counts().reindex(labels, fill_value=0)

# 配置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 创建绘图画布
fig, ax = plt.subplots(figsize=(12, 6))

# 绘制柱状图
price_dist.plot.bar(
    ax=ax,
    color='steelblue',
    width=0.8,
    edgecolor='white',
    linewidth=1
)

# 设置图形格式
ax.set_title('房屋租金价格分布', fontsize=18, pad=20)
ax.set_xlabel('价格区间（元/月）', fontsize=12)
ax.set_ylabel('房源数量', fontsize=12)
ax.grid(axis='y', linestyle='--', alpha=0.7)

# 优化刻度标签
ax.set_xticks(range(len(labels)))  # 确保每个区间都有标签
ax.set_xticklabels(labels, rotation=45, ha='right')  # 45度倾斜提升可读性

# 添加数据标签
for p in ax.patches:
    ax.annotate(
        f'{int(p.get_height())}',
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center',
        va='bottom',
        fontsize=10
    )

plt.tight_layout()  # 自动调整布局
plt.show()


import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib import rcParams

# 读取数据
data = pd.read_csv('detail.csv', encoding='utf-8').sample(n=20)

# 数据预处理
def preprocess_data(df):
    # 清洗价格数据
    df['price'] = df['price'].str.replace('元/月', '').astype(int)

    # 提取区域信息（从地址中提取行政区）
    df['district'] = df['addr'].str.split(',').str[0].str.replace('路', '')

    # 定义价格分箱
    bins = [0, 500, 1000, 1500, 2000, 2500, 3000, 5000, 10000]
    labels = ['<500', '500-1k', '1k-1.5k', '1.5k-2k',
              '2k-2.5k', '2.5k-3k', '3k-5k', '5k-10k']
    df['price_bin'] = pd.cut(df['price'], bins=bins, labels=labels, right=False)

    return df

# 数据预处理
processed_data = preprocess_data(data)

# 创建交叉矩阵
heatmap_df = pd.crosstab(
    processed_data['district'],
    processed_data['price_bin'],
    values=processed_data['price'],
    aggfunc='mean'
).fillna(0).astype(int)

# 可视化设置
rcParams['font.sans-serif'] = ['SimHei']
rcParams['axes.unicode_minus'] = False

# 创建热力图
plt.figure(figsize=(14, 8))
ax = sns.heatmap(
    heatmap_df.T,  # 转置矩阵使价格区间作为y轴
    annot=True,
    fmt="d",
    cmap="YlGnBu",
    linewidths=0.5,
    linecolor="white",
    cbar_kws={'label': '平均租金（元）'}
)

# 图表装饰
plt.title('各区域租金分布热力图', fontsize=18, pad=20)
plt.xlabel('行政区域', fontsize=12)
plt.ylabel('价格区间（元/月）', fontsize=12)
plt.xticks(rotation=45, ha='right')
plt.yticks(rotation=0)

# 添加说明文本
plt.text(
    x=0.5, y=-0.15,
    s='数据说明：\n1. 价格区间采用左闭右开原则\n2. 空白区域表示该价位无房源',
    transform=ax.transAxes,
    ha='center',
    fontsize=10,
    color='gray'
)

plt.tight_layout()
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

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder


# 数据预处理函数（增强版）
def preprocess_data(df):
    try:
        # 检查必要字段是否存在
        required_columns = ['price', 'house_type', 'house_orientation', 'payment', 'rental', 'aero']
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            raise KeyError(f"缺失必要字段: {missing_cols}")

        # 清洗价格字段（增强容错）
        df['price'] = (
            df['price']
            .astype(str)
            .str.extract(r'(\d+)')[0]  # 提取数字部分
            .astype(float)
            .astype(int)
        )

        # 从户型中提取数值特征（增强正则表达式）
        house_info = df['house_type'].str.extract(
            r'(?P<bedrooms>\d+)室(?P<living_rooms>\d+)厅?(?P<bathrooms>\d+)卫?(?P<area>\d+)平'
        ).astype(float)
        df = pd.concat([df, house_info], axis=1)

        # 处理楼层信息（多模式兼容）
        df['floor'] = (
            df['house_orientation']
            .str.extract(r'(\d+)(?!.*\d)')  # 提取最后一个数字
            .astype(float)
            .fillna(df['house_orientation'].str.extract(r'(\d+)').astype(float))  # 备用提取
            .fillna(1)  # 默认填充1层
            .astype(int)
        )

        # 处理分类变量（带未知类别处理）
        cat_cols = ['payment', 'rental', 'aero']
        le = LabelEncoder()
        for col in cat_cols:
            df[col] = le.fit_transform(df[col].astype(str))

        return df

    except Exception as e:
        print(f"数据预处理失败: {str(e)}")
        print("当前数据列:", df.columns.tolist())
        return None

# 读取数据（带分隔符自动检测）
try:
    data = pd.read_csv('detail.csv', sep=None, engine='python', encoding='utf-8')[:100]
    print("成功读取数据，列名:", data.columns.tolist())
except Exception as e:
    raise FileNotFoundError(f"读取文件失败: {str(e)}")

# 执行预处理（带空值检查）
processed_data = preprocess_data(data.copy())
if processed_data is None or 'price' not in processed_data.columns:
    raise ValueError("数据预处理失败，请检查：\n1. 价格字段格式\n2. 户型字段格式\n3. 楼层字段格式")

# 选择分析特征（增加存在性检查）
features = ['price', 'bedrooms', 'living_rooms', 'bathrooms', 'area',
           'floor', 'payment', 'rental', 'aero']
missing_features = [f for f in features if f not in processed_data.columns]
if missing_features:
    raise KeyError(f"缺失特征字段: {missing_features}")

# 设置可视化样式
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 修改子图布局为单列
fig, axes = plt.subplots(9, 1, figsize=(12, 60))  # 调整为9行1列
fig.suptitle('房屋特征与租金关系分析', y=0.92, fontsize=20)

# 数值特征分析
sns.scatterplot(data=processed_data.dropna(), x='bedrooms', y='price', ax=axes[0])
sns.scatterplot(data=processed_data.dropna(), x='area', y='price', ax=axes[1])
sns.scatterplot(data=processed_data.dropna(), x='floor', y='price', ax=axes[2])

# 分类特征分析
sns.boxplot(data=processed_data, x='payment', y='price',
           order=sorted(processed_data['payment'].unique()), ax=axes[3])
sns.boxplot(data=processed_data, x='rental', y='price',
           order=sorted(processed_data['rental'].unique()), ax=axes[4])
sns.boxplot(data=processed_data, x='aero', y='price',
           order=sorted(processed_data['aero'].unique()), ax=axes[5])

# 组合分析
sns.barplot(data=processed_data, x='bedrooms', y='price', hue='rental',
          palette="viridis", ax=axes[6])
sns.lineplot(data=processed_data, x='floor', y='price', hue='aero',
           style="aero", markers=True, ax=axes[7])
sns.heatmap(processed_data[features].corr(), annot=True, cmap='coolwarm',
          fmt=".2f", ax=axes[8])

# 设置子图标签
axes[0].set_title('卧室数量与租金（r={:.2f}）'.format(
    processed_data[['bedrooms', 'price']].corr().iloc[0,1]))
axes[1].set_title('房屋面积与租金（r={:.2f}）'.format(
    processed_data[['area', 'price']].corr().iloc[0,1]))
axes[2].set_title('所在楼层与租金（r={:.2f}）'.format(
    processed_data[['floor', 'price']].corr().iloc[0,1]))
axes[3].set_title('付款方式与租金')
axes[4].set_title('租赁方式与租金')
axes[5].set_title('小区与租金')
axes[6].set_title('卧室与租赁方式组合分析')
axes[7].set_title('楼层与小区趋势分析')
axes[8].set_title('特征相关性热力图')

# 调整布局
plt.tight_layout(rect=[0, 0.03, 1, 0.95])  # 留出标题空间
plt.subplots_adjust(hspace=0.5)  # 增加垂直间距
plt.show()

from sklearn.impute import SimpleImputer
import numpy as np
import pandas as pd
import re
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

# 新增安全提取函数
def safe_extract(pattern, text, default=np.nan):
    """带异常处理的正则提取函数"""
    try:
        text = str(text) if pd.notnull(text) else ''
        match = re.search(pattern, text)
        return int(match.group(1)) if match else default
    except Exception as e:
        print(f"提取异常: 模式={pattern}, 文本={text}, 错误={str(e)}")
        return default

def feature_engineering(df):
    """增强版特征工程处理"""
    # 预处理原始字段
    df['house_type'] = df['house_type'].fillna('0室0厅0卫0平')
    df['house_orientation'] = df['house_orientation'].fillna('0层')

    # 提取数值特征
    df['面积'] = df['house_type'].apply(lambda x: safe_extract(r'(\d+)平', x, 0))
    df['室'] = df['house_type'].apply(lambda x: safe_extract(r'(\d+)室', x, 0))
    df['厅'] = df['house_type'].apply(lambda x: safe_extract(r'(\d+)厅', x, 0))
    df['卫'] = df['house_type'].apply(lambda x: safe_extract(r'(\d+)卫', x, 0))

    # 处理价格字段
    df['价格'] = df['price'].str.extract(r'(\d+)元/月').astype(float)

    # 装修特征
    df['精装修'] = df['house_type'].apply(lambda x: 1 if '精装修' in x else 0)

    # 楼层处理（新增默认值填充）
    df['总楼层'] = df['house_orientation'].apply(
        lambda x: safe_extract(r'[\/共](\d+)层', x, np.nan)
    )
    # 使用中位数填充楼层
    floor_median = df['总楼层'].median()
    df['总楼层'] = df['总楼层'].fillna(floor_median)

    # 支付方式处理（新增未知类别）
    payment_mapping = {'年付':0, '押一付一':1, '面议':2}
    df['payment'] = df['payment'].fillna('面议')  # 填充空值
    df['支付方式编码'] = df['payment'].map(payment_mapping).fillna(2)

    # 区域特征
    df['diqu'] = df['diqu'].fillna('')
    df['城区'] = df['diqu'].apply(lambda x: 1 if '城区' in x else 0)

    return df

# 数据预处理流程
data = pd.read_csv('detail.csv', encoding='utf-8')[:1000].copy()
processed_df = feature_engineering(pd.DataFrame(data))

# 新增数据清洗步骤
def data_cleaning(df):
    """数据清洗与验证"""
    # 过滤无效数据
    df = df[df['面积'] > 0]
    df = df[df['总楼层'] > 0]

    # 检查剩余缺失值
    print("\n缺失值统计:")
    print(df.isnull().sum())

    # 最终缺失值处理
    imputer = SimpleImputer(strategy='median')
    numeric_features = ['室', '厅', '卫', '面积', '总楼层']
    df[numeric_features] = imputer.fit_transform(df[numeric_features])

    return df

processed_df = data_cleaning(processed_df)

# 特征选择
features = ['室', '厅', '卫', '面积', '精装修', '总楼层', '支付方式编码', '城区']
target = '价格'

# 划分数据集前验证数据
assert not processed_df[features].isnull().any().any(), "存在未处理的缺失值"

# 划分数据集
X = processed_df[features]
y = processed_df[target]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 特征标准化（增加异常值处理）
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

def train_and_evaluate(model, X_train, X_test):
    """训练和评估模型（修改版）"""
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print(f"{type(model).__name__} 评估结果:")
    print(f"MSE: {mean_squared_error(y_test, y_pred):.2f}")
    print(f"R²: {r2_score(y_test, y_pred):.2f}")
    print("-"*40)
    return model, y_pred  # 返回模型和预测结果

# 训练不同模型
print("\n=== 模型性能比较 ===")
lr_model, y_pred_lr = train_and_evaluate(LinearRegression(), X_train_scaled, X_test_scaled)
rf_model, y_pred_rf = train_and_evaluate(RandomForestRegressor(n_estimators=100), X_train, X_test)
svr_model, y_pred_svr = train_and_evaluate(SVR(), X_train_scaled, X_test_scaled)
# 预测示例
def predict_new_house(model, features):
    """预测新房屋价格"""
    scaled_features = scaler.transform([features]) if isinstance(model, LinearRegression) else [features]
    prediction = model.predict(scaled_features)
    print(f"\n预测价格: {prediction[0]:.2f}元/月")

# 新房屋特征 [室, 厅, 卫, 面积, 精装修, 总楼层, 支付方式编码, 城区]
new_house_features = [2, 1, 1, 85, 1, 12, 0, 1]
predict_new_house(rf_model, new_house_features)

# 特征重要性分析（仅随机森林）
if hasattr(rf_model, 'feature_importances_'):
    print("\n=== 特征重要性 ===")
    for name, importance in zip(features, rf_model.feature_importances_):
        print(f"{name}: {importance:.2%}")
# 新增预测对比可视化
def plot_predictions(y_true, predictions, labels):
    """绘制预测对比图"""
    plt.figure(figsize=(15, 6))

    # 按真实值排序
    sorted_idx = np.argsort(y_true.values)
    y_true_sorted = y_true.values[sorted_idx]

    # 绘制各模型预测曲线
    for pred, label in zip(predictions, labels):
        plt.plot(pred[sorted_idx], alpha=0.7, label=label)

    # 绘制真实值曲线
    plt.plot(y_true_sorted, color='black', linestyle='--', alpha=0.7, label='真实价格')

    plt.title('房价预测对比（按真实值排序）', fontsize=14)
    plt.xlabel('样本索引', fontsize=12)
    plt.ylabel('价格（元/月）', fontsize=12)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

# 执行可视化
print("\n=== 预测结果可视化 ===")
plot_predictions(y_test,
                 [y_pred_lr, y_pred_rf, y_pred_svr],
                 ['线性回归', '随机森林', '支持向量回归'])

