from sniper import Crawl
from settings import *
from model import CityModel, base
from pathlib import Path


class CitySpider(Crawl):
    spider_name = 'city'

    def __init__(self, **kwargs):
        """
        配置爬虫所需参数：
        name='XXXXXXXX' # csv文件名， 必要参数,
        CACHE_PATH=CACHE_PATH # 缓存路径, 必要参数,
        ROOT_PATH=ROOT_PATH # 项目根目录, 必要参数,
        """
        super().__init__(**kwargs)

    def start_request(self):
        """
        请替换自己项目的URL
        :return: Iterator
        """
        url = 'https://www.baidu.com'
        yield url, COOKIES, HEADERS, PARAMS, JSON_DATA

    def html_pars(self, response=None) -> list:
        """
        返回列表形式：[{str: str},{str: str}]
        :param response: response
        :return: list
        """
        data = []
        path = Path(__file__).parent / 'city.txt'
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()

            result = [i.strip() for i in text.replace('{', '').replace('}', '').split('=')[2].split(':')]
            for item in result:
                if item and '|' in item:
                    data.append({'href': f'https://{item.split('|')[0][1:]}.58.com/chuzu/'})
        print(data)
        # urls = re.findall(r'<script>(.*)<script>', response.text)
        # print(urls)
        return data

if __name__ == '__main__':
    CitySpider(name='city',
               BASE=base,
               CACHE_PATH=CACHE_PATH,
               ROOT_PATH=ROOT_PATH).save_to_sql(model=CityModel, BASE=base)
