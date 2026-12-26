import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import defaultdict
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm
from wordcloud import WordCloud

plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题


# 计算文本数据的TF-IDF值并提取关键词
def calculate_tfidf(data, text_column, num_keywords=10):
    if data.empty:  # 如果数据为空，则返回空列表
        return []
    # 去除指定文本列中包含缺失值的行
    data = data.dropna(subset=[text_column])
    # 如果处理后数据为空，则返回空列表
    if data.empty:
        return []
    # 创建TF-IDF向量化器，设置最多提取的关键词数
    vectorizer = TfidfVectorizer(max_features=num_keywords)
    tfidf_matrix = vectorizer.fit_transform(data[text_column])  # 对文本数据进行拟合和转换，得到TF-IDF矩阵
    feature_names = vectorizer.get_feature_names_out()  # 获取特征名称（即关键词）
    keywords = []
    for row in tfidf_matrix.toarray():  # 遍历TF-IDF矩阵的每一行
        sorted_indices = row.argsort()[::-1][:num_keywords]  # 对每行的TF-IDF值进行降序排序，获取排名前num_keywords的关键词索引
        keywords.append([(feature_names[j], row[j]) for j in sorted_indices])  # 将关键词及其对应的TF-IDF值组成元组，添加到keywords列表中
    return keywords


# 绘制关键词随时间变化的趋势图
def plot_keyword_trends(daily_keywords, output_folder):
    if not os.path.exists(output_folder):  # 如果输出文件夹不存在，则创建它
        os.makedirs(output_folder)

    all_dates = sorted(daily_keywords.keys())  # 对所有日期进行排序
    keyword_dict = defaultdict(lambda: [0] * len(all_dates))  # 创建一个默认字典，用于存储每个关键词在不同日期的权重

    for idx, date in enumerate(tqdm(all_dates, desc="Processing Dates")):  # 遍历所有日期，使用tqdm显示进度条
        for keyword, weight in sum(daily_keywords[date], []):  # 遍历当天的所有关键词及其权重
            keyword_dict[keyword][idx] = weight  # 将关键词的权重存储到对应的日期位置

    trend_df = pd.DataFrame(keyword_dict, index=all_dates)  # 将关键词字典转换为DataFrame，索引为日期
    # 打印日期数量、唯一关键词数量和趋势DataFrame的形状
    print(f"Number of dates: {len(all_dates)}")
    print(f"Number of unique keywords: {len(keyword_dict)}")
    print(f"Shape of trend_df: {trend_df.shape}")

    plt.figure(figsize=(15, 8))  # 设置绘图的大小
    sns.heatmap(trend_df.T, cmap='YlGnBu', linewidths=0.5)  # 绘制热力图，展示关键词趋势
    plt.title('关键词趋势随时间变化')  # 设置图表标题
    plt.xlabel('日期')  # 设置x轴标签
    plt.ylabel('关键词')  # 设置y轴标签
    plt.xticks(rotation=45)  # 旋转x轴标签45度，以便更好显示
    plt.tight_layout()  # 自动调整子图参数，使图形布局更合理
    output_image_path = os.path.join(output_folder, 'keyword_trends.png')  # 构建输出图片的路径
    plt.savefig(output_image_path)  # 保存图片
    print(f"关键词趋势图已保存到 {output_image_path}")
    plt.show()  # 显示图形


# 根据指定的日期范围过滤每日关键词
def filter_dates(daily_keywords, start_date, end_date):
    filtered_keywords = {}  # 用于存储过滤后的关键词的字典
    for date, keywords in daily_keywords.items():  # 遍历每日关键词字典
        if start_date <= date <= end_date:  # 如果日期在指定范围内
            filtered_keywords[date] = keywords  # 将该日期的关键词添加到过滤后的字典中
    return filtered_keywords


# 生成词云图
def generate_wordcloud(text, output_folder, filename='wordcloud.png'):
    if not os.path.exists(output_folder):  # 如果输出文件夹不存在，则创建它
        os.makedirs(output_folder)
    # 创建词云对象，设置字体路径、宽度、高度和背景颜色
    wordcloud = WordCloud(font_path='simhei.ttf', width=800, height=400, background_color='white').generate(text)

    plt.figure(figsize=(10, 5))  # 大小
    plt.imshow(wordcloud, interpolation='bilinear')  # 显示词云图
    plt.axis('off')  # 关闭坐标轴显示
    plt.title('词云')  # 设置图表标题
    plt.tight_layout()
    output_image_path = os.path.join(output_folder, filename)  # 构建输出图片的路径
    plt.savefig(output_image_path)  # 保存
    print(f"词云已保存到 {output_image_path}")
    plt.show()  # 显示图形


if __name__ == '__main__':
    processed_data_file = 'output/processed_data.csv'  # 处理后数据文件的路径
    output_folder = 'output'  # 输出文件夹的路径
    df = pd.read_csv(processed_data_file, parse_dates=['time_info'])  # 读取处理后的数据文件，将'time_info'列解析为日期时间类型

    df['filtered_text'] = df['filtered_text'].astype(str).fillna('')  # 将'filtered_text'列转换为字符串类型，并填充缺失值为空字符串

    daily_keywords = {}  # 用于存储每日关键词的字典
    for date, group in tqdm(df.groupby(df['time_info'].dt.date), desc="Grouping by Date"):  # 按日期对数据进行分组，使用tqdm显示进度条
        if not group.empty:  # 如果分组不为空
            keywords = calculate_tfidf(group, 'filtered_text', num_keywords=5)  # 计算该组数据的关键词
            if keywords:  # 如果有关键词
                daily_keywords[date] = keywords  # 将该日期的关键词添加到字典中

    for date, keywords in daily_keywords.items():  # 打印每个日期及其对应的关键词
        print(f"Date: {date}, Keywords: {keywords}")

    start_date = datetime(2024, 1, 1).date()  # 设置开始日期
    end_date = datetime(2024, 1, 10).date()  # 设置结束日期

    filtered_daily_keywords = filter_dates(daily_keywords, start_date, end_date)  # 根据日期范围过滤每日关键词

    for date, keywords in filtered_daily_keywords.items():  # 打印每个过滤后的日期及其对应的关键词
        print(f"Filtered Date: {date}, Keywords: {keywords}")

    plot_keyword_trends(filtered_daily_keywords, output_folder)  # 绘制过滤后关键词的趋势图
    # 拼接指定日期范围内的文本，用于生成词云图
    text_for_wordcloud = ' '.join(
        df[(df['time_info'].dt.date >= start_date) & (df['time_info'].dt.date <= end_date)]['filtered_text'])
    # 生成词云图
    generate_wordcloud(text_for_wordcloud, output_folder, filename='wordcloud.png')