import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service


def crawl_36kr():
    url = 'https://36kr.com/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        articles = soup.find_all('div', class_='article-item')
        for article in articles:
            title = article.find('h3').text.strip()
            print(title)
    except requests.RequestException as e:
        print(f"请求出错: {e}")


def crawl_douyin():
    service = Service('path/to/chromedriver')
    driver = webdriver.Chrome(service=service)
    url = 'https://www.douyin.com/'
    driver.get(url)
    import time
    time.sleep(5)
    page_source = driver.page_source
    soup = BeautifulSoup(page_source, 'html.parser')
    videos = soup.find_all('div', class_='video-item')
    for video in videos:
        title = video.find('span', class_='video-title').text.strip()
        print(title)
    driver.quit()


def crawl_bilibili():
    url = 'https://www.bilibili.com/v/popular/rank/all'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        for item in data['data']['list']:
            title = item['title']
            print(title)
    except requests.RequestException as e:
        print(f"请求出错: {e}")
    except KeyError as e:
        print(f"解析数据出错: {e}")


def crawl_juejin():
    url = 'https://juejin.cn/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        articles = soup.find_all('div', class_='article-item')
        for article in articles:
            title = article.find('h2').text.strip()
            print(title)
    except requests.RequestException as e:
        print(f"请求出错: {e}")


def crawl_kuaishou():
    service = Service('path/to/chromedriver')
    driver = webdriver.Chrome(service=service)
    url = 'https://www.kuaishou.com/'
    driver.get(url)
    import time
    time.sleep(5)
    page_source = driver.page_source
    soup = BeautifulSoup(page_source, 'html.parser')
    videos = soup.find_all('div', class_='video-item')
    for video in videos:
        title = video.find('span', class_='video-title').text.strip()
        print(title)
    driver.quit()


def crawl_sspai():
    url = 'https://sspai.com/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        articles = soup.find_all('div', class_='article-item')
        for article in articles:
            title = article.find('h2').text.strip()
            print(title)
    except requests.RequestException as e:
        print(f"请求出错: {e}")


def update_data():
    crawl_36kr()
    crawl_douyin()
    crawl_bilibili()
    crawl_juejin()
    crawl_kuaishou()
    crawl_sspai()


if __name__ == '__main__':
    update_data()
