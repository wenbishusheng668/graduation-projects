import pandas as pd
import time
import random
import traceback
from selenium import webdriver
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup


def get_book_info(book_url):
    """
    根据书籍链接抓取书籍的相关信息
    """
    try:
        driver = webdriver.Edge(executable_path='msedgedriver.exe')  # 启动浏览器
        driver.get(book_url)
        time.sleep(3)
        page = BeautifulSoup(driver.page_source, 'lxml')

        # 你可以在这里解析页面，获取书籍的详细信息
        # 这里只是一个示例，根据实际的网页结构来抓取信息
        book_details = {}

        # 示例: 获取书名、作者、出版社等信息
        book_details["书名"] = page.find('h1').text.strip()  # 假设书名在 <h1> 标签里
        book_details["作者"] = page.find('span', class_='author').text.strip()  # 假设作者在 <span class="author"> 中
        book_details["出版社"] = page.find('span', class_='publisher').text.strip()  # 假设出版社在 <span class="publisher"> 中

        # 返回抓取的书籍信息
        return book_details

    except Exception as e:
        traceback.print_exc()  # 输出详细的错误栈信息
        return {}


def main():
    # 读取 CSV 文件
    df = pd.read_csv('books_info.csv', encoding='utf-8')

    # 迭代每一行数据
    for index, row in df.iterrows():
        book_id = row['书籍ID']
        book_url = row['书籍链接']  # 假设链接列名是 '书籍链接'

        print(f"正在抓取书籍: {book_id}")

        # 获取书籍详细信息
        book_info = get_book_info(book_url)

        if book_info:
            print(f"书籍信息: {book_info}")
        else:
            print(f"未能获取书籍 {book_id} 的信息。")

        # 模拟随机睡眠
        sleep_time = random.uniform(3, 8)
        print(f"程序将睡眠 {sleep_time:.2f} 秒")
        time.sleep(sleep_time)

    print("爬取完成")


if __name__ == "__main__":
    main()
