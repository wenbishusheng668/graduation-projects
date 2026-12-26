import pandas as pd

import matplotlib.pyplot as plt

plt.figure(figsize=(20, 10))
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体（Windows自带）
plt.rcParams['axes.unicode_minus'] = False

df = pd.read_csv('liepin.csv', encoding='utf-8')
df.head(10)

info = df['dq'].copy().str.split('-', expand=True)[0]
result = info[:200].value_counts()
result.plot(kind='bar')
plt.xlabel('地区')
plt.ylabel('数量')
plt.title('地区分布')
plt.show()

info = df['salary'].copy()
result = info.value_counts()[:20]
result.plot(kind='line')
plt.xlabel('薪资')
plt.ylabel('数量')
plt.title('薪资分布')
plt.show()


info = df['requireEduLevel'].copy().value_counts()
info.plot(kind='pie', autopct='%1.1f%%')
plt.title('学历占比')
plt.show()

import pandas as pd
import numpy as np
import re  # 新增导入模块
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency, f_oneway

plt.rcParams['font.sans-serif'] = ['SimHei']  # 解决中文显示问题
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

df = pd.read_csv('liepin.csv', encoding='utf-8')

# 数据预处理函数
def preprocess_data(df):
    # 处理薪资字段
    def process_salary(s):
        try:
            s = str(s)  # 确保转换为字符串
            clean_s = s.split('·')[0].lower().replace('k', '')
            numbers = list(map(int, re.findall(r'\d+', clean_s)))
            return max(numbers) if len(numbers) >= 2 else np.nan
        except:
            return np.nan

    # 转换字段
    df['max_salary'] = df['salary'].apply(process_salary)
    df['compStage'] = df['compStage'].fillna('未知')

    # 创建有序分类
    edu_order = ['大专', '本科', '硕士', '博士']
    work_order = ['经验不限', '1年以内', '1-3年', '3-5年', '5-10年']

    df['edu_level'] = pd.Categorical(
        df['requireEduLevel'].str.replace('统招', ''),
        categories=edu_order,
        ordered=True
    )

    df['work_years'] = pd.Categorical(
        df['requireWorkYears'],
        categories=work_order,
        ordered=True
    )

    return df.dropna(subset=['max_salary'])

# 执行预处理
df_clean = preprocess_data(df.sample(20))

# 1. 数值变量相关性分析（需有其他数值列才有意义）
# numeric_cols = ['max_salary']
# plt.figure(figsize=(10, 6))
# sns.heatmap(df_clean[numeric_cols].corr(),
#            annot=True,
#            cmap='coolwarm',
#            fmt=".2f",
#            linewidths=0.5)
# plt.title('数值变量相关性分析')
# plt.show()

# 2. 分类变量关联分析
def plot_category_relation(col1, col2, title):
    ct = pd.crosstab(df_clean[col1], df_clean[col2], normalize='index')
    plt.figure(figsize=(12, 6))
    sns.heatmap(ct,
               cmap='YlGnBu',
               annot=True,
               fmt=".1%",
               linewidths=0.5)
    plt.title(title)
    plt.ylabel(col1)
    plt.xlabel(col2)
    plt.show()

plot_category_relation('compIndustry', 'compScale', '行业与公司规模分布')
plot_category_relation('edu_level', 'work_years', '学历要求与工作经验要求关联')

# 3. 数值-分类变量分析
def plot_boxplot(cat_col, num_col='max_salary'):
    plt.figure(figsize=(12, 6))
    sns.boxplot(x=cat_col,
               y=num_col,
               data=df_clean,
               palette='Set2')
    plt.xticks(rotation=45)
    plt.title(f'{cat_col}与薪资分布关系')
    plt.show()

plot_boxplot('compIndustry')
plot_boxplot('compScale')
plot_boxplot('edu_level')

# 4. 统计检验（添加异常处理）
def perform_stat_test(col):
    # ANOVA检验
    try:
        groups = df_clean.groupby(col)['max_salary'].apply(list)
        groups = [g for g in groups if len(g) > 1]  # 过滤有效分组
        if len(groups) >= 2:
            f_val, p_val = f_oneway(*groups)
            print(f'{col}与薪资的ANOVA检验:')
            print(f'F值: {f_val:.2f}, p值: {p_val:.4f}')
        else:
            print(f'{col}分组不足，无法进行ANOVA检验')
    except Exception as e:
        print(f'ANOVA检验出错: {str(e)}')

    # 卡方检验
    try:
        contingency = pd.crosstab(df_clean[col], df_clean['compScale'])
        if contingency.size > 0:
            chi2, p, dof, ex = chi2_contingency(contingency)
            print(f'\n{col}与公司规模的卡方检验:')
            print(f'卡方值: {chi2:.2f}, p值: {p:.4f}\n')
        else:
            print(f'\n{col}与公司规模无有效交叉表\n')
    except Exception as e:
        print(f'卡方检验出错: {str(e)}')

perform_stat_test('compIndustry')
perform_stat_test('edu_level')

# 5. 高级分析：更新可视化参数
plt.figure(figsize=(14, 8))
sns.barplot(x='compIndustry',
           y='max_salary',
           hue='edu_level',
           data=df_clean,
           errorbar=None,  # 替换已弃用的ci参数
           palette='viridis')
plt.title('不同行业和学历的薪资水平')
plt.xticks(rotation=45)
plt.ylabel('平均薪资(k)')
plt.legend(title='学历要求', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.show()


import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import re
from matplotlib.font_manager import FontProperties

data = pd.read_csv('liepin.csv')[:1000].copy()
info = data[data['title'].str.contains('数据分析')]
info.head()
plt.rcParams['font.sans-serif'] = ['SimHei']

# 原始数据
data =info.sample(20)

df = pd.DataFrame(data)

# --------------------------
# 数据清洗
# --------------------------
def process_salary(s):
    """处理包含薪资面议的薪资格式"""
    # 处理面议情况
    if '面议' in s:
        return np.nan

    # 拆分基础薪资和奖金系数
    parts = s.replace('k', '').split('·')
    base_part = parts[0]

    # 解析基础薪资范围
    salary_range = re.findall(r'\d+', base_part)
    if len(salary_range) < 2:  # 处理异常格式
        return np.nan

    min_sal, max_sal = map(float, salary_range[:2])

    # 计算奖金系数
    coefficient = 1
    if len(parts) > 1:
        months = re.search(r'\d+', parts[1])
        if months:
            coefficient = float(months.group())/12

    return (min_sal * coefficient + max_sal * coefficient) / 2


# 生成薪资矩阵数据
df['median_salary'] = df['salary'].apply(process_salary)
matrix_data = pd.pivot_table(
    df,
    values='median_salary',
    index='title',
    columns=pd.cut(df['median_salary'], bins=[5,10,15,20,40], labels=['5-10k','10-15k','15-20k','20k+']),
    aggfunc='count',
    fill_value=0
)

# --------------------------
# 热力图可视化
# --------------------------
plt.figure(figsize=(10, 6))

# 绘制热力图
sns.heatmap(
    matrix_data.T,  # 转置矩阵使薪资区间作为X轴
    annot=True,
    fmt="d",
    cmap="YlGnBu",
    linewidths=0.5,
    cbar_kws={'label': '职位数量'}
)

# 图表装饰
plt.title('数据分析岗位薪资分布热力图', pad=20, fontsize=14)
plt.xlabel('职位类型', labelpad=10)
plt.ylabel('月薪区间', labelpad=10)
plt.xticks(rotation=30, ha='right')
plt.tight_layout()
plt.show()

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 示例数据
info = pd.read_csv('liepin.csv').sample(n=1000).copy()
data = info[info['title'].str.contains('数据分析')].copy()

columns = ["id", "compIndustry", "compName", "compScale", "compStage", "dq", "refreshTime",
          "requireEduLevel", "requireWorkYears", "salary", "title"]

df = pd.DataFrame(data, columns=columns)

# 1. 学历标准化
df['requireEduLevel'] = df['requireEduLevel'].str.replace('统招', '').str.strip()

# 2. 薪资处理
def process_salary(s):
    base_part = re.findall(r'(\d+)[kK]?[-—](\d+)k', s)
    if not base_part:
        return None
    min_sal = float(base_part[0][0])
    max_sal = float(base_part[0][1])

    # 处理奖金系数（如15薪）
    if '·' in s:
        bonus = re.search(r'\d+', s.split('·')[1])
        if bonus:
            coefficient = float(bonus.group()) / 12
            min_sal *= coefficient
            max_sal *= coefficient
    return (min_sal + max_sal) / 2

df['median_salary'] = df['salary'].apply(process_salary)

plt.figure(figsize=(20,10))

# 1. 学历要求分布（饼图）
plt.subplot(2, 2, 1)
edu_dist = df['requireEduLevel'].value_counts()
plt.pie(edu_dist, labels=edu_dist.index, autopct='%1.1f%%',
        startangle=90, explode=[0.1 if i==0 else 0 for i in range(len(edu_dist))])
plt.title('数据分析岗位学历要求分布')

# 2. 学历与薪资关系（箱线图）
plt.subplot(2, 2, 2)
sns.boxplot(x='requireEduLevel', y='median_salary', data=df,
           order=['大专','本科','硕士'], palette='Set2')
plt.title('数据分析岗不同学历薪资分布对比')
plt.xlabel('')
plt.ylabel('月薪中位数（k）')

# 3. 学历与工作经验关系（热力图）
plt.subplot(2, 2, 3)
edu_work = pd.crosstab(df['requireEduLevel'], df['requireWorkYears'])
sns.heatmap(edu_work, annot=True, fmt='d', cmap='Blues', linewidths=0.5)
plt.title('数据分析岗位学历与工作经验要求关联')
plt.xlabel('工作经验要求')
plt.ylabel('学历要求')

# 4. 学历-薪资-经验气泡图
plt.subplot(2, 2, 4)
workyear_map = {'经验不限':0, '1-3年':2, '2年以上':2.5, '3-5年':4, '5-10年':7.5}
df['workyear_value'] = df['requireWorkYears'].map(workyear_map)
sns.scatterplot(x='workyear_value', y='median_salary', hue='requireEduLevel',
               size='workyear_value', sizes=(50, 200), alpha=0.8, data=df)
plt.title('数据分析岗位学历、薪资与工作经验三维关系')
plt.xlabel('工作年限要求（年）')
plt.ylabel('月薪中位数（k）')

plt.tight_layout()
plt.show()


import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re
import numpy as np
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.metrics.pairwise import cosine_similarity

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 示例数据
# 示例数据（这里保持与原始代码相同的结构）
info = pd.read_csv('liepin.csv').copy()
data = info[info['title'].str.contains('数据分析')].copy()[:1000]
# 增强版薪资处理函数
def process_salary(salary_str):
    if pd.isna(salary_str):
        return 0.0

    # 统一处理为小写并去除空格
    salary_str = str(salary_str).lower().replace(' ', '')

    try:
        # 分割薪资组成部分
        parts = salary_str.split('·')
        main_part = parts[0]

        # 处理不同薪资格式
        if '元/天' in main_part:
            daily = float(re.search(r'\d+', main_part).group())
            return round(daily * 22 / 1000, 2)  # 按22个工作日转为月薪(k)

        elif '万/年' in main_part:
            nums = list(map(float, re.findall(r'\d+\.?\d*', main_part)))
            avg = np.mean(nums) if nums else 0
            return round(avg * 10 / 12, 2)  # 万转k，年转月

        elif 'k/年' in main_part:
            nums = list(map(float, re.findall(r'\d+\.?\d*', main_part)))
            avg = np.mean(nums) if nums else 0
            return round(avg / 12, 2)

        elif '万/月' in main_part:
            nums = list(map(float, re.findall(r'\d+\.?\d*', main_part)))
            avg = np.mean(nums) if nums else 0
            return round(avg * 10, 2)

        elif 'k' in main_part:
            main_clean = main_part.replace('k', '')
            nums = list(map(float, re.findall(r'\d+\.?\d*', main_clean)))
            return round(np.mean(nums), 2) if nums else 0

        else:  # 纯数字处理
            nums = list(map(float, re.findall(r'\d+\.?\d*', main_part)))
            return round(np.mean(nums), 2) if nums else 0

    except:
        return 0.0

# 数据预处理
def preprocess_data(df):
    # 处理薪资字段
    df['salary_avg'] = df['salary'].apply(process_salary)
    # 处理异常薪资（过滤小于1k的异常值）
    df = df[df['salary_avg'] >= 1]
    # 公司规模编码
    scale_mapping = {'50-99人':1, '100-499人':2, '500-999人':3, '10000人以上':4}
    df['compScale_encoded'] = df['compScale'].map(scale_mapping).fillna(0)
    # 学历编码
    edu_mapping = {'中专/中技':1, '本科':2, '统招本科':3}
    df['requireEduLevel_encoded'] = df['requireEduLevel'].map(edu_mapping).fillna(0)
    # 工作经验编码
    workyear_mapping = {'经验不限':0, '1-3年':2, '3-5年':4,
                       '5-10年':7.5, '8年以上':8, '3年以上':3}
    df['requireWorkYears_encoded'] = df['requireWorkYears'].map(workyear_mapping).fillna(0)
    # 提取城市
    df['city'] = df['dq'].apply(lambda x: x.split('-')[0])
    return df
# 执行预处理
df = preprocess_data(data.copy())
# 定义特征转换器
preprocessor = ColumnTransformer(
    transformers=[
        ('num', StandardScaler(), ['salary_avg', 'compScale_encoded',
                                 'requireEduLevel_encoded', 'requireWorkYears_encoded']),
        ('cat', OneHotEncoder(handle_unknown='ignore'), ['compIndustry', 'compStage', 'city'])
    ])
df.head(10)

# 生成特征矩阵
X = preprocessor.fit_transform(df)

# 计算相似度矩阵
similarity_matrix = cosine_similarity(X)

def visualize_similarity(similarity_matrix, df, sample_size=20):
    """可视化相似度矩阵"""
    plt.figure(figsize=(15, 12))

    # 随机抽样部分样本
    np.random.seed(42)
    sample_indices = np.random.choice(len(df), size=sample_size, replace=False)

    # 创建标签
    labels = [f"{row['compName'][:10]}...\n{row['title'][:10]}..."
              for _, row in df.iloc[sample_indices].iterrows()]

    # 绘制热力图
    sns.heatmap(
        similarity_matrix[sample_indices][:, sample_indices],
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        xticklabels=labels,
        yticklabels=labels,
        annot_kws={'size': 8},
        linewidths=0.5
    )

    plt.title('岗位相似度矩阵热力图', fontsize=16, pad=20)
    plt.xlabel('岗位样本', fontsize=12)
    plt.ylabel('岗位样本', fontsize=12)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    plt.tight_layout()
    plt.show()

# 执行可视化（显示前20个样本）
visualize_similarity(similarity_matrix, df)

# 推荐函数（保持不变）
def job_recommender(target_id, df, similarity_matrix, top_n=10):
    try:
        target_idx = df[df['id'] == target_id].index[0]
    except IndexError:
        return pd.DataFrame(columns=['id', 'title', 'compName', 'salary', 'similarity'])

    sim_scores = list(enumerate(similarity_matrix[target_idx]))
    sorted_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:top_n+1]

    recommendations = []
    for idx, score in sorted_scores:
        # print(df.iloc[idx])
        rec = {
            'id': df.iloc[idx]['id'],
            'title': df.iloc[idx]['title'],
            'compName': df.iloc[idx]['compName'],
            'salary': df.iloc[idx]['salary'],
            'similarity': round(score, 2)
        }
        recommendations.append(rec)

    return pd.DataFrame(recommendations)

# 示例使用
recommendations = job_recommender(178, df, similarity_matrix)
print("推荐结果：")
print(recommendations)


# 推荐结果的可视化 -------------------------------------------
def visualize_recommendations(recommendations):
    """可视化推荐结果"""
    plt.figure(figsize=(10, 6))

    # 创建条形图数据
    positions = range(len(recommendations))
    similarities = recommendations['similarity'].values
    labels = [f"{row['compName'][:10]}...\n{row['title'][:10]}..."
              for _, row in recommendations.iterrows()]

    # 绘制条形图
    bars = plt.barh(positions, similarities, color='skyblue')
    plt.yticks(positions, labels)
    plt.xlabel('相似度得分')
    plt.title('TOP10 推荐岗位相似度排名')

    # 添加数据标签
    for bar, value in zip(bars, similarities):
        plt.text(bar.get_width() - 0.05, bar.get_y() + bar.get_height()/2,
                 f'{value:.2f}', ha='right', va='center', color='white')

    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()

# 执行推荐结果可视化
visualize_recommendations(recommendations)

# 检查并删除重复值
df.drop_duplicates(inplace=True)

# 检查缺失值
print(df.isnull().sum())

# 填充缺失值，例如使用“未知”填充公司规模等字段
df.fillna('未知', inplace=True)

# 提取特征
features = df[['compIndustry', 'compScale', 'requireEduLevel', 'requireWorkYears', 'salary']]

from sklearn.preprocessing import LabelEncoder

# 对分类特征进行编码
label_encoders = {}
for column in features.select_dtypes(include=['object']).columns:
    le = LabelEncoder()
    features[column] = le.fit_transform(features[column])
    label_encoders[column] = le

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# 使用TF-IDF对职位标题进行向量化
tfidf = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf.fit_transform(df['title'])

# 计算余弦相似度
cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

def recommend_jobs(job_title, cosine_sim=cosine_sim, df=df):
    # 获取职位索引
    idx = df[df['title'] == job_title].index[0]
    
    # 获取相似度分数
    sim_scores = list(enumerate(cosine_sim[idx]))
    
    # 按相似度排序
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    
    # 获取前10个最相似的职位
    sim_scores = sim_scores[1:11]
    
    # 获取职位索引
    job_indices = [i[0] for i in sim_scores]
    
    # 返回最相似的职位
    return df['title'].iloc[job_indices]

# 测试推荐函数
print(recommend_jobs('数据分析'))

import seaborn as sns
import matplotlib.pyplot as plt

# 可视化推荐结果
def visualize_recommendations(job_title):
    recommendations = recommend_jobs(job_title)
    sns.barplot(x=recommendations.values, y=recommendations.index)
    plt.title(f'Recommendations for {job_title}')
    plt.show()

# 测试可视化函数
visualize_recommendations('数据分析')

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# 加载数据
df = pd.read_csv('liepin.csv', encoding='utf-8')

# 提取特征
features = df[['compIndustry', 'compScale', 'requireEduLevel', 'requireWorkYears', 'salary', 'title']]

# 使用TF-IDF对职位标题进行向量化
tfidf = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf.fit_transform(features['title'])

# 计算余弦相似度
cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

def recommend_jobs(job_title, cosine_sim=cosine_sim, df=df):
    idx = df[df['title'] == job_title].index[0]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:11]
    job_indices = [i[0] for i in sim_scores]
    return df['title'].iloc[job_indices]

# 示例推荐
recommendations = recommend_jobs('数据分析')
print(recommendations)

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

# 假设 user_item_matrix 是用户-职位评分矩阵
user_item_matrix = np.random.rand(100, 1000)  # 示例数据

# 计算用户之间的余弦相似度
user_similarity = cosine_similarity(user_item_matrix)

def recommend_jobs(user_id, user_similarity, user_item_matrix):
    user_idx = user_id - 1
    similar_users = user_similarity[user_idx].argsort()[:-10:-1]
    recommendations = user_item_matrix[similar_users].mean(axis=0)
    return recommendations.argsort()[:-10:-1]

# 示例推荐
user_id = 1
recommendations = recommend_jobs(user_id, user_similarity, user_item_matrix)
print(recommendations)

from sklearn.decomposition import TruncatedSVD

# 假设 user_item_matrix 是用户-职位评分矩阵
user_item_matrix = np.random.rand(100, 1000)  # 示例数据

# 使用SVD分解矩阵
svd = TruncatedSVD(n_components=10)
latent_matrix = svd.fit_transform(user_item_matrix)

def recommend_jobs(user_id, latent_matrix):
    user_idx = user_id - 1
    user_vector = latent_matrix[user_idx]
    scores = latent_matrix.dot(user_vector)
    return scores.argsort()[:-10:-1]

# 示例推荐
user_id = 1
recommendations = recommend_jobs(user_id, latent_matrix)
print(recommendations)

import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense, concatenate
from sklearn.feature_extraction import DictVectorizer
from sklearn.preprocessing import StandardScaler
import pandas as pd
# 加载数据
df = pd.read_csv('liepin.csv', encoding='utf-8')

# 特征编码
v = DictVectorizer(sparse=False)
X = v.fit_transform(df[['compIndustry', 'compScale', 'requireEduLevel', 'requireWorkYears', 'salary', 'title']].to_dict(orient='records'))

# 标准化特征
scaler = StandardScaler()
X = scaler.fit_transform(X)

# 假设 y 是目标变量
y = np.random.rand(len(df))  # 示例数据

# 定义Wide & Deep模型
def build_wide_deep_model(input_dim):
    # Wide部分
    wide_input = Input(shape=(input_dim,))
    wide_output = Dense(1, activation='sigmoid')(wide_input)
    
    # Deep部分
    deep_input = Input(shape=(input_dim,))
    deep_dense1 = Dense(64, activation='relu')(deep_input)
    deep_dense2 = Dense(32, activation='relu')(deep_dense1)
    deep_output = Dense(1, activation='sigmoid')(deep_dense2)
    
    # 合并Wide和Deep部分
    combined = concatenate([wide_output, deep_output])
    output = Dense(1, activation='sigmoid')(combined)
    
    model = Model(inputs=[wide_input, deep_input], outputs=output)
    return model

# 构建模型
model = build_wide_deep_model(X.shape[1])
model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

# 训练模型
model.fit([X, X], y, epochs=10, batch_size=32)

# 推荐函数
def recommend_jobs(user_id, model, v, df, scaler):
    user_features = df[df['id'] == user_id][['compIndustry', 'compScale', 'requireEduLevel', 'requireWorkYears', 'salary', 'title']].to_dict(orient='records')[0]
    user_vector = v.transform(user_features)
    user_vector = scaler.transform(user_vector)
    scores = model.predict([user_vector, user_vector])
    return scores.argsort()[:-10:-1]

# 示例推荐
user_id = 1
recommendations = recommend_jobs(user_id, model, v, df, scaler)
print(recommendations)

