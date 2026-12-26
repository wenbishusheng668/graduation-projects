from customer.sniper import Crawl
from customer.sniper import get_params
from settings import *
from model import ProvinceModel, base


class ProvinceSpider(Crawl):
    spider_name = 'province'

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
        url = 'https://api-dok.liepin.com/api/com.liepin.bd.p.v4.get-all-dq?part=part_1,country,province&sc=0&from=component'
        yield url, COOKIES, HEADERS, PARAMS, JSON_DATA

    def html_pars(self, response=None) -> list:
        """
        返回列表形式：[{str: str},{str: str}]
        :param response: response
        :return: list
        """
        data = []
        if response.json():
            info = response.json().get('data').get('province').get('list')
            for k in info.keys():
                if len(k)==3:
                    data.append({'code':k})
        return data

if __name__ == '__main__':
    ProvinceSpider(name='province',
                         BASE=base,
                         CACHE_PATH=CACHE_PATH,
                         ROOT_PATH=ROOT_PATH).save_to_sql(model=ProvinceModel, BASE=base)
