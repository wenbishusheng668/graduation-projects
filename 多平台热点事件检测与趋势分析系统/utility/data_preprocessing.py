import json
import re
from collections import Counter
import os
import jieba
import pandas as pd

def load_stopwords(stopwords_folder): # 加载停用词
    stopwords = set()
    print("加载停用词...")
    for filename in os.listdir(stopwords_folder):  # 遍历停用词文件夹中的所有文件
        if filename.endswith('.txt'):  # 仅处理以.txt结尾的文件
            filepath = os.path.join(stopwords_folder, filename)  # 构建文件的完整路径
            with open(filepath, 'r', encoding='utf-8') as file:  # 以只读模式打开文件
                for line in file:  # 逐行读取文件
                    word = line.strip()  # 去除每行收尾的空白字符
                    if word:  # 如果单词不为空，则添加到停用词集合中
                        stopwords.add(word)
    return stopwords


def preprocess_json_file(json_file_path, stopwords_folder, output_folder):  # 预处理JSON文件
    if not os.path.exists(output_folder):  # 如果输出文件夹不存在，则创建它
        os.makedirs(output_folder)
    stopwords = load_stopwords(stopwords_folder)  # 加载停用词

    print("读取 data.json 文件并进行预处理...")
    with open(json_file_path, 'r', encoding='utf-8') as file:  # 以只读模式打开JSON文件
        data = json.load(file)  # 加载JSON数据
        df = pd.DataFrame(data)  # 将JSON数据转换为Pandas DataFrame

    print("通过 URL 字段去重...")
    deduplicated_df = df.drop_duplicates(subset='url')  # 去除 DataFrame中 URL字段的重复项
    print(deduplicated_df)

    print("去除非中文字符...")
    def remove_non_chinese(text):  # 定义去除非中文字符的函数
        return re.sub(r'[^\u4e00-\u9fff]', '', str(text))
    deduplicated_df['title'] = deduplicated_df['title'].apply(remove_non_chinese)  # 对 DataFrame 中的 title 字段应用去除非中文字符的函数

    print("中文分词...")
    segmented_texts = []
    total_rows = len(deduplicated_df)  # 获取去重后DataFrame的总行数
    for idx, text in enumerate(deduplicated_df['title']): # 遍历去重后DataFrame的title字段
        words = jieba.lcut(text)  # 使用jieba进行中文分词
        segmented_texts.append(' '.join(words))  # 将分词结果用空格连接成字符串
        # 每处理一定数量的记录后输出一次进度
        if (idx + 1) % max(1, total_rows // 10) == 0 or (idx + 1) == total_rows:  #
            print(f"中文分词进度: {idx+1}/{total_rows}")
    deduplicated_df['segmented_text'] = segmented_texts  # 将分词结果添加到DataFrame中

    print("去除停用词...")
    filtered_texts = []
    for idx, text in enumerate(deduplicated_df['segmented_text']):  # 遍历去重后DataFrame的segmented_text字段
        words = text.split()  # 将分词结果按空格分割成单词列表
        filtered_words = [word for word in words if word not in stopwords]  # 过滤掉停用词
        filtered_texts.append(' '.join(filtered_words))  # 将过滤后的单词列表用空格连接成字符串
        if (idx + 1) % max(1, total_rows // 10) == 0 or (idx + 1) == total_rows:  # 每处理一定数量的记录后输出一次进度
            print(f"去除停用词进度: {idx+1}/{total_rows}")
    deduplicated_df['filtered_text'] = filtered_texts  # 将过滤后的结果添加到 DataFrame 中

    all_words = ' '.join(deduplicated_df['filtered_text']).split() # 将所有过滤后的文本用空格连接成一个字符串，然后按空格分割成单词列表
    word_counts = Counter(all_words)  # 统计每个单词的出现次数

    output_csv_path = os.path.join(output_folder, 'processed_data.csv')  # 构建输出 CSV 文件的路径
    deduplicated_df.to_csv(output_csv_path, index=False, encoding='utf-8-sig')  # 将去重后的 DataFrame 保存为 CSV 文件
    print(f"去重后的数据已保存到 {output_csv_path}")

    output_txt_path = os.path.join(output_folder, 'word_counts.txt')  # 构建输出文本文件的路径
    with open(output_txt_path, 'w', encoding='utf-8') as file:  # 以写入模式打开文本文件
        for word, count in word_counts.most_common():  # 遍历出现次数最多的单词
            file.write(f"{word}: {count}\n")  # 将单词和其出现次数写入文本文件
    print(f"词频统计结果已保存到 {output_txt_path}")
