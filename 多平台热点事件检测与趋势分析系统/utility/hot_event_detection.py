# 导入模块
import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import defaultdict
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm
from wordcloud import WordCloud
from snownlp import SnowNLP

# 设置字体和负号显示，配置Matplotlib的字体和符号显示，确保中文和负号能够正确显示
plt.rcParams['font.sans-serif'] = ['SimHei']  # 设置使用黑体字体来正常显示中文
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示为方块的问题

# 计算TF-IDF并提取关键词，从文本数据中提取关键词。使用 TF-IDF 方法计算每个词的重要性，并返回权重最高的前 num_keywords 个词及其权重
def calculate_tfidf(data, text_column, num_keywords=10):  # 计算TF-IDF 值并提取关键词
    if data.empty:  # 如果数据为空，直接返回空列表
        return []
    data = data.dropna(subset=[text_column])  # 去除指定文本列中的缺失值
    if data.empty:  # 如果去除缺失值后数据为空，返回空列
        return []
    vectorizer = TfidfVectorizer(max_features=num_keywords)  # 创建 TF-IDF 向量化器，最多提取指定数量的关键词
    tfidf_matrix = vectorizer.fit_transform(data[text_column])  # 对文本数据进行拟合和转换
    feature_names = vectorizer.get_feature_names_out()  # 获取特征名称
    keywords = []
    for row in tfidf_matrix.toarray():  # 遍历 TF-IDF 矩阵的每一行
        sorted_indices = row.argsort()[::-1][:num_keywords]  # 对每行的 TF-IDF 值进行降序排序，并取前 num_keywords 个索引
        keywords.append([(feature_names[j], row[j]) for j in sorted_indices])  # 将关键词及其对应的 TF-IDF 值添加到 keywords 列表中
    return keywords

# 绘制关键词随时间变化的趋势图。通过热力图展示每个关键词在不同日期的权重变化。
def plot_keyword_trends(daily_keywords, output_folder):  # 绘制关键词随时间的趋势图
    if not os.path.exists(output_folder):  # 如果输出文件夹不存在，则创建它
        os.makedirs(output_folder)

    all_dates = sorted(daily_keywords.keys())  # 对日期进行排序
    keyword_dict = defaultdict(lambda: [0] * len(all_dates))  # 创建一个默认值为长度为日期数量的零列表的字典

    for idx, date in enumerate(tqdm(all_dates, desc="Processing Dates")):  # 遍历所有日期，使用 tqdm 显示进度条
        for doc_keywords in daily_keywords[date]:  # 遍历当天的每个文档的关键词
            for keyword, weight in doc_keywords:  # 遍历每个关键词及其权重
                keyword_dict[keyword][idx] += weight  # 将关键词的权重累加到对应的日期位置

    trend_df = pd.DataFrame(keyword_dict, index=all_dates)  # 将关键词字典转换为 DataFrame，索引为日期
    plt.figure(figsize=(15, 8))  # 设置图片大小
    sns.heatmap(trend_df.T, cmap='YlGnBu', linewidths=0.5)  # 绘制热力图
    plt.title('关键词趋势随时间变化')  # 设置标题
    plt.xlabel('日期')  # 设置x轴标签
    plt.ylabel('关键词')  # 设置y轴标签
    plt.xticks(rotation=45)  # 旋转x轴标签45°
    plt.tight_layout()   # 自动调整布局
    output_image_path = os.path.join(output_folder, 'keyword_trends.png')  # 构建输出图片的路径
    plt.savefig(output_image_path)  # 保存图片
    plt.close()  # 关闭当前图形
    print(f"关键词趋势图已保存到 {output_image_path}")

# 生成词云图，直观展示高频词汇的分布情况。
def generate_wordcloud(text, output_folder, filename='wordcloud.png'):  # 生成词云图
    if not os.path.exists(output_folder):  # 如果输出文件夹不存在，则创建它
        os.makedirs(output_folder)
    wordcloud = WordCloud(font_path='simhei.ttf', width=800, height=400,
                          background_color='white').generate(text)  # 创建词云对象，设置字体、大小和背景颜色
    plt.figure(figsize=(10, 5))  # 设置图片大小
    plt.imshow(wordcloud, interpolation='bilinear')  # 显示词云图
    plt.axis('off')  # 隐藏坐标轴
    plt.title('词云')  # 设置标题
    plt.tight_layout()  # 自动调整布局
    output_image_path = os.path.join(output_folder, filename)  # 构建输出图片的路径
    plt.savefig(output_image_path)  # 保存图片
    plt.close()  # 关闭当前图形
    print(f"词云已保存到 {output_image_path}")

# 根据指定的日期范围过滤关键词，只保留该范围内的关键词数据。
def filter_dates(daily_keywords, start_date, end_date):  # 根据日期范围过滤每日关键词
    filtered_keywords = {}  # 用于存储过滤后的关键词
    for date, keywords in daily_keywords.items():  # 遍历每日关键词
        if start_date <= date <= end_date:  # 如果日期在指定范围内
            filtered_keywords[date] = keywords  # 将该日期的关键词添加到过滤后的关键词中
    return filtered_keywords

# 检测热点事件。通过计算关键词的权重变化，找出权重显著高于平均水平的日期，这些日期被认为是热点事件发生的时间点。
def detect_hot_events(daily_keywords, threshold_multiplier=2):  # 检测热点事件
    all_dates = sorted(daily_keywords.keys())  # 对日期进行排序
    keyword_dict = defaultdict(lambda: [0] * len(all_dates))  # 创建一个默认值为长度为日期数量的零列表的字典
    for idx, date in enumerate(all_dates):  # 遍历所有日期
        for doc_keywords in daily_keywords[date]:  # 遍历当天的每个文档的关键词
            for keyword, weight in doc_keywords:  # 遍历每个关键词及其权重
                keyword_dict[keyword][idx] += weight  # 将关键词的权重累加到对应的日期位置
    trend_df = pd.DataFrame(keyword_dict, index=all_dates)  # 将关键词字典转换为 DataFrame，索引为日期

    hot_events = defaultdict(list)  # 用于存储热点事件
    for keyword in trend_df.columns:  # 遍历每个关键词
        series = trend_df[keyword]  # 获取该关键词的时间序列
        mean_val = series.mean()  # 计算平均值
        std_val = series.std()  # 计算标准差
        threshold = mean_val + threshold_multiplier * std_val  # 计算阈值
        for date, weight in series.items():  # 遍历时间序列中的每个日期和权重
            if weight > threshold and weight > 0:  # 如果权重超过阈值且大于 0
                hot_events[date].append((keyword, weight))  # 将该关键词及其权重添加到热点事件中
    return hot_events

# 使用 SnowNLP 分析文本的情感倾向，返回情感分数和情感标签（正面、负面或中性）
def analyze_sentiment(text):  # 分析文本的情感
    try:
        s = SnowNLP(text)  # 创建 SnowNLP 对象
        sentiment_score = s.sentiments  # 获得情感分0~1之间的数值
        sentiment_label = "正面" if sentiment_score >= 0.6 else "负面" if sentiment_score <= 0.4 else "中性"  # 根据得分判断情感标签
        return {"score": sentiment_score, "label": sentiment_label}
    except Exception as e:
        print(f"情感分析失败: {e}")
        return {"score": None, "label": "未知"}

# 分析文本中的关联规则，挖掘频繁出现的词对（二元组）
def analyze_association_rules(text, min_count=2):  # 分析文本的关联规则
    try:
        import jieba
        from collections import Counter
        words = list(jieba.cut(text))  # 使用 jieba 进行分词
        bigrams = zip(words, words[1:])  # 生成二元组
        bigram_counts = Counter(bigrams)  # 统计二元组的出现次数
        rules = {f"{a} -> {b}": count for (a, b), count in bigram_counts.items() if count >= min_count}  # 过滤出出现次数
# 大于等于最小计数的二元组
        return rules
    except Exception as e:
        print(f"关联规则挖掘失败: {e}")
        return {}


def hot_event_analysis(start_date_str, end_date_str):  # 热点事件分析主函数
    debug_log = ""  # 用于存储调试日志
    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()  # 将开始日期字符串转换为日期对象
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()  # 将结束日期字符串转换为日期对象
    except Exception as e:
        error_msg = f"日期格式错误: {e}"  # 处理日期错误歌曲
        print(error_msg)
        return {"debug_log": error_msg}

    processed_data_file = os.path.join('output', 'processed_data.csv')  # 构建处理后数据文件的路径
    output_folder = os.path.join('output')  # 构建输出文件夹的路径

    try:
        df = pd.read_csv(processed_data_file, parse_dates=['time_info'])  # 读取处理后的数据文件，解析日期列
    except Exception as e:
        error_msg = f"加载处理数据失败: {e}"  # 处理加载数据失败的情况
        print(error_msg)
        return {"debug_log": error_msg}

    df['filtered_text'] = df['filtered_text'].astype(str).fillna('')  # 将过滤后的文本列转换为字符串类型，并填充缺失值为空字符串

    daily_keywords = {}  # 用于存储每日关键词
    for date, group in tqdm(df.groupby(df['time_info'].dt.date), desc="Grouping by Date"):  # 按日期分组，使用 tqdm 显示进度条
        if not group.empty:  # 如果分组不为空
            keywords = calculate_tfidf(group, 'filtered_text', num_keywords=5)  # 计算关键词
            if keywords:  # 如果有关键词
                daily_keywords[date] = keywords  # 将该日期的关键词添加到每日关键词中

    msg = f"共处理日期数量: {len(daily_keywords)}"  # 记录处理的日期数量
    print(msg)
    debug_log += msg + "\n"
    total_keywords = sum(len(v) for v in daily_keywords.values())  # 计算关键词总数
    msg = f"关键词总数: {total_keywords}"
    print(msg)
    debug_log += msg + "\n"

    filtered_daily_keywords = filter_dates(daily_keywords, start_date, end_date)  # 过滤日期范围内的关键词
    msg = f"过滤后日期数量: {len(filtered_daily_keywords)}"  # 记录过滤后的日期数量
    print(msg)
    debug_log += msg + "\n"

    try:
        plot_keyword_trends(filtered_daily_keywords, output_folder)  # 绘制关键词趋势图
        msg = "关键词趋势图生成成功。"
        print(msg)
        debug_log += msg + "\n"
    except Exception as e:
        msg = f"关键词趋势图生成失败: {e}"  # 处理绘制失败的情况
        print(msg)
        debug_log += msg + "\n"

    try:
        mask_df = df[(df['time_info'].dt.date >= start_date) & (df['time_info'].dt.date <= end_date)]  # 筛选出指定日期范围内的数据
        text_for_wordcloud = ' '.join(mask_df['filtered_text'])  # 拼接过滤后的文本
        generate_wordcloud(text_for_wordcloud, output_folder, filename='wordcloud.png')  # 生成词云图
        msg = "词云生成成功。"  # 记录生成成功信息
        print(msg)
        debug_log += msg + "\n"
    except Exception as e:
        msg = f"词云生成失败: {e}"  # 处理生成失败的情况
        print(msg)
        debug_log += msg + "\n"

    hot_event_summaries = {}  # 用于存储热点事件摘要
    try:
        hot_events = detect_hot_events(filtered_daily_keywords, threshold_multiplier=2)  # 检测热点事件
        if hot_events:
            msg = "检测到的热点事件："  # 记录检测到热点事件的信息
            for date, events in hot_events.items():  # 遍历每个日期的热点事件
                # 构建热点事件字符串
                event_str = f"日期 {date}: " + ", ".join([f"{keyword} ({weight:.2f})" for keyword, weight in events])
                print(event_str)
                debug_log += event_str + "\n"
            for date in hot_events:  # 遍历每个热点事件日期
                mask_df = df[df['time_info'].dt.date == date]  # 筛选出该日期的数据
                event_text = ' '.join(mask_df['filtered_text'].tolist())  # 拼接该日期的过滤后文本
                # summary = summarize_text(event_text)
                sentiment = analyze_sentiment(event_text)  # 分析情感
                association_rules = analyze_association_rules(event_text)  # 分析关联规则
                hot_event_summaries[str(date)] = {  # 将热点事件摘要添加到字典中
                    # "summary": summary,
                    "sentiment": sentiment,
                    "association_rules": association_rules
                }
                summary_msg = f"日期 {date} 的热点事件分析 -> 情感: {sentiment}, 关联规则: {association_rules}"  # 记录热点事件分析信息
                print(summary_msg)
                debug_log += summary_msg + "\n"
        else:
            # print(msg)
            debug_log += msg + "\n"
    except Exception as e:
        msg = f"热点事件检测或事件分析失败: {e}"  # 处理热点事件检测或分析失败的情况
        # print(msg)
        debug_log += msg + "\n"
    # 构建结果字典
    result = {
        'keyword_trends_img': '',
        'wordcloud_img': 'wordcloud.png',
        'hot_event_summaries': hot_event_summaries,
        'debug_log': debug_log
    }
    return result
