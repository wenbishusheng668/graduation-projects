import os
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt

def read_word_counts(file_path):  # 读取单词词频统计文件
    word_counts = Counter()
    with open(file_path, 'r', encoding='utf-8') as file:  # 以只读模式打开文件，采用utf-8编码
        for line in file:
            if ': ' in line:  # 检查该行是否包含 ': '
                word, count = line.strip().split(': ')  # 去除该行两端的空白字符，并按 ': ' 分割单词和词频
                word_counts[word] = int(count)  # 将单词作为键，词频作为值（转换为整数类型）存入Counter对象中
    return word_counts

# 生成词云图
def generate_wordcloud(word_counts, output_folder):
    if not os.path.exists(output_folder):  # 如果输出文件夹不存在，则创建它
        os.makedirs(output_folder)
    # 创建词云对象，设置字体路径为 'simhei.ttf'，宽度为800，高度为400，背景颜色为白色
    # 并根据单词词频统计生成词云
    wordcloud = WordCloud(font_path='simhei.ttf', width=800, height=400, background_color='white') \
                    .generate_from_frequencies(word_counts)
    plt.figure(figsize=(10, 5))  # 设置图形的大小为宽10，高5
    plt.imshow(wordcloud, interpolation='bilinear')  # 显示词云图，使用双线性插值
    plt.axis('off')  # 关闭坐标轴显示
    plt.tight_layout()  # 自动调整子图参数，使之填充整个图像区域
    output_image_path = os.path.join(output_folder, 'wordcloud.png')  # 拼接输出图片的路径
    plt.savefig(output_image_path)  # 保存图形为指定路径的图片文件
    plt.close()  # 关闭当前图形
    print(f"词云图已保存到 {output_image_path}")
