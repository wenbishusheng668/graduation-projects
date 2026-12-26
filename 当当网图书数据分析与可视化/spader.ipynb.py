import requests
import random
import time
import csv
from lxml import etree

# 设置请求头
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# CSV文件路径
csv_file = 'books_info.csv'

# 写入CSV文件的表头
def write_csv_header():
    try:
        with open(csv_file, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([
                '书籍ID', '书籍类别', '书名', '价格', '原价', '折扣', '作者', 
                '出版时间', '出版社', '评论量', '书籍链接'
            ])
    except Exception as e:
        print(f"写入CSV文件表头时出错: {e}")

# 写入书籍数据到CSV文件
def write_csv(data):
    try:
        with open(csv_file, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(data)
    except Exception as e:
        print(f"写入CSV数据时出错: {e}")

# 获取数据并存储到CSV
def fetch_books_data(page_index):
    url = f'https://search.dangdang.com/?key=&act=input&page_index={page_index}'  # 构建URL
    print(f"正在抓取第 {page_index} 页数据...")

    try:
        # 发送请求
        html = requests.get(url, headers=headers, timeout=10)  # 设置超时时间为10秒
        html.raise_for_status()  # 如果响应码不为 200，会抛出异常

        # 通过自动检测字符编码来解决乱码问题
        html.encoding = html.apparent_encoding

        # 使用lxml解析html
        selector = etree.HTML(html.text)

        # 通过xpath提取数据
        datas = selector.xpath('//div[@class="con shoplist"]')

        if not datas:
            print(f"第 {page_index} 页没有数据，可能页面结构发生了变化")
            return

        # 遍历抓取的数据
        for data in datas:
            try:
                # 获取每本书的信息
                Classs = data.xpath('div/ul/li/@class')                        # 类别
                IDDs = data.xpath('div/ul/li/@id')                              # id
                titles = data.xpath('div/ul/li/a/@title')                      # 书籍标题
                prices = data.xpath('div/ul/li/p[3]/span[1]/text()')           # 当前价格
                source_prices = data.xpath('div/ul/li/p[3]/span[2]/text()')    # 原价
                discounts = data.xpath('div/ul/li/p[3]/span[3]/text()')        # 折扣信息
                authors = data.xpath('div/ul/li/p[5]/span[1]/a[1]/@title')     # 作者
                publish_times = data.xpath('div/ul/li/p[5]/span[2]/text()')    # 出版时间
                publishs = data.xpath('div/ul/li/p[5]/span[3]/a/text()')       # 出版社
                comments = data.xpath('div/ul/li/p[4]/a/text()')               # 书籍评论量
                urls = data.xpath('div/ul/li/a/@href')                         # 书籍的URL链接

                # 输出书籍信息并保存到CSV
                for i in range(len(titles)):
                    book_data = [
                        IDDs[i] if i < len(IDDs) else '',
                        Classs[i] if i < len(Classs) else '',
                        titles[i] if i < len(titles) else '',
                        prices[i] if i < len(prices) else '',
                        source_prices[i] if i < len(source_prices) else '',
                        discounts[i] if i < len(discounts) else '',
                        authors[i] if i < len(authors) else '',
                        publish_times[i] if i < len(publish_times) else '',
                        publishs[i] if i < len(publishs) else '',
                        comments[i] if i < len(comments) else '',
                        'https:' + urls[i] if i < len(urls) else ''
                    ]
                    write_csv(book_data)

            except Exception as e:
                print(f"提取或保存第 {page_index} 页某条书籍数据时发生错误: {e}")

    except requests.RequestException as e:
        print(f"请求第 {page_index} 页数据时发生错误: {e}")
    except Exception as e:
        print(f"处理第 {page_index} 页时发生未知错误: {e}")

# 主函数，循环爬取多页数据
def main():
    write_csv_header()  # 写入表头

    # 爬取从第2页到第20页的数据
    for page_index in range(2, 21):
        fetch_books_data(page_index)

        # 随机睡眠5-8秒
        sleep_time = random.uniform(5, 8)
        print(f"睡眠 {sleep_time:.2f} 秒...")
        time.sleep(sleep_time)

    print("数据抓取完成！")

# 调用主函数进行抓取
if __name__ == "__main__":
    main()



