import os
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt


# 读取单词计数文件
def read_word_counts(file_path):
    word_counts = Counter()
    with open(file_path, 'r', encoding='utf-8') as file:  # 以只读模式打开文件，使用utf-8编码
        for line in file:  # 逐行读取文件
            word, count = line.strip().split(': ')  # 去除行首尾的空白字符，并按 ': ' 分割单词和计数
            word_counts[word] = int(count)  # 将单词作为键，计数作为值，添加到Counter对象中
    return word_counts

# 生成词云图
def generate_wordcloud(word_counts, output_folder):
    if not os.path.exists(output_folder):  # 如果输出文件夹不存在，则创建它
        os.makedirs(output_folder)
    # 创建词云对象，设置字体路径、宽度、高度和背景颜色，并根据单词计数字典生成词
    wordcloud = WordCloud(font_path='simhei.ttf', width=800, height=400, background_color='white').generate_from_frequencies(word_counts)
    plt.figure(figsize=(10, 5))  # 设置图形大小
    plt.imshow(wordcloud, interpolation='bilinear')  # 显示词云图，使用双线性插值
    plt.axis('off')  # 关闭坐标轴显示
    plt.show()  # 显示图形
    output_image_path = os.path.join(output_folder, 'wordcloud.png')  # 构建输出图片的路径
    wordcloud.to_file(output_image_path)  # 将词云图保存为图片文件
    print(f"词云图已保存到 {output_image_path}")

if __name__ == '__main__':
    word_counts_file = 'output/word_counts.txt'  # 单词计数文件的路径
    output_folder = 'output'  # 输出文件夹的路径
    word_counts = read_word_counts(word_counts_file)  # 读取单词计数文件
    generate_wordcloud(word_counts, output_folder)  # 生成词云图