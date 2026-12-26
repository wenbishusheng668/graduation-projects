from customer.sniper import Crawl
from customer.sniper import get_params
from .settings import *
import json
from .model import LiepinModel, base


class LiepinSpider(Crawl):
    spider_name = 'liepin'

    def __init__(self, **kwargs):
        """
        配置爬虫所需参数：
        name='XXXXXXXX' # csv文件名， 必要参数,
        CACHE_PATH=CACHE_PATH # 缓存路径, 必要参数,
        ROOT_PATH=ROOT_PATH # 项目根目录, 必要参数,
        """
        super().__init__(**kwargs)
        # self.page = kwargs.get('page')
        self.province = kwargs.get('province')

    def start_request(self):
        """
        请替换自己项目的URL
        :return: Iterator
        """
        url = 'https://api-c.liepin.com/api/com.liepin.searchfront4c.pc-search-job'
        for i in range(5):
            JSON_DATA['data']['mainSearchPcConditionForm']['currentPage'] = i+1
            JSON_DATA['data']['mainSearchPcConditionForm']['dq'] = self.province
            yield url, COOKIES, HEADERS, PARAMS, json.dumps(JSON_DATA)

    def html_pars(self, response=None) -> list:
        """
        返回列表形式：[{str: str},{str: str}]
        :param response: response
        :return: list
        """
        data = []
        print(response.url)
        if response.json().get('data'):
            info = response.json().get('data').get('data').get('jobCardList')
            for item in info:
                data.append({
                    'compIndustry': item.get('comp').get('compIndustry'),
                    'compName': item.get('comp').get('compName'),
                    'compScale': item.get('comp').get('compScale'),
                    'compStage': item.get('comp').get('compStage'),
                    'dq': item.get('job').get('dq'),
                    'refreshTime': item.get('job').get('refreshTime'),
                    'requireEduLevel': item.get('job').get('requireEduLevel'),
                    'requireWorkYears': item.get('job').get('requireWorkYears'),
                    'salary': item.get('job').get('salary'),
                    'title': item.get('job').get('title')
                })
        print(data)
        return data

if __name__ == '__main__':
    LiepinSpider(name='liepin',
                 province='010',
                 BASE=base,
                 CACHE_PATH=CACHE_PATH,
                 ROOT_PATH=ROOT_PATH).save_to_sql(model=LiepinModel, BASE=base)
