import time

from customer.sniper import ORM
from customer.province.model import ProvinceModel
from customer.province.model import base as ProvinceBase
from customer.liepin.model import LiepinModel, base
from customer.liepin.liepin_spider import LiepinSpider
from customer.liepin.settings import CACHE_PATH,ROOT_PATH
from pandas import DataFrame
from pathlib import Path

class Run:
    def __init__(self):
        self.province = ORM(model=ProvinceBase, BASE=ProvinceBase).get_query_set(model=ProvinceModel)

    def run(self):
        for province in self.province:
            dq = province.get('code')
            print(dq)
            liepin = LiepinSpider(
                name='liepin',
                province=dq,
                BASE=base,
                CACHE_PATH=CACHE_PATH,
                ROOT_PATH=ROOT_PATH
            )
            liepin.save_to_sql(model=LiepinModel, BASE=base)
            time.sleep(10)

    def to_csv(self):
        file_name = Path(__file__).parent / 'data' /'liepin.csv'
        orm = ORM(model=LiepinModel, BASE=base)
        query_set = orm.get_query_set(model=LiepinModel)
        df = DataFrame(query_set)
        df.to_csv(file_name, index=False, encoding='utf-8')

if __name__ == '__main__':
    run = Run()
    run.to_csv()