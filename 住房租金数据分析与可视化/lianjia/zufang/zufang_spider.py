from sniper import Crawl
from .settings import *
from lxml import etree
from .model import ZufangModel, base


class ZufangSpider(Crawl):
    spider_name = 'zufang'

    def __init__(self, **kwargs):
        """
        配置爬虫所需参数：
        name='XXXXXXXX' # csv文件名， 必要参数,
        CACHE_PATH=CACHE_PATH # 缓存路径, 必要参数,
        ROOT_PATH=ROOT_PATH # 项目根目录, 必要参数,
        """
        super().__init__(**kwargs)
        self.pn = kwargs.get('pn', 1)
        self.url = kwargs.get('url')

    def start_request(self):
        """
        请替换自己项目的URL
        :return: Iterator
        """
        url = self.url + f'pn{self.pn}/'
        yield url, COOKIES, HEADERS, PARAMS, JSON_DATA

    def html_pars(self, response=None) -> list:
        """
        返回列表形式：[{str: str},{str: str}]
        :param response: response
        :return: list
        """
        print(response.url)
        data = []
        html = etree.HTML(response.text)
        detail_url = html.xpath('//h2/a/@href')
        for i in detail_url:
            data.append({'detail_url': i.split('?')[0]})
        return data

if __name__ == '__main__':
    ZufangSpider(name='zufang',
                 BASE=base,
                 pn=3,
                 CACHE_PATH=CACHE_PATH,
                 ROOT_PATH=ROOT_PATH).save_to_sql(model=ZufangModel, BASE=base)
