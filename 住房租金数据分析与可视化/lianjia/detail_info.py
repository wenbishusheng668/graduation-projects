import time
from time import sleep

from zufang.model import ZufangModel
from zufang.model import base as zufang_base
from sniper import ORM
from detail.model import DetailModel, base
from detail.detail_spider import DetailSpider
from detail.settings import CACHE_PATH, ROOT_PATH
from pandas import DataFrame
import pandas as pd
from pathlib import Path

class DetailInfo:

    def __init__(self):
        self.zufang = ORM(model=ZufangModel, BASE=zufang_base).get_query_set(model=ZufangModel)

    def run(self):
        i=0
        for item in self.zufang:
            if i > 26000:
                print(item)
                detail_ = DetailSpider(
                    url=item.get('detail_url'),
                    name='detail',
                    CACHE_PATH=CACHE_PATH,
                    ROOT_PATH=ROOT_PATH,
                    BASE=base
                )
                detail_.save_to_sql(model=DetailModel, BASE=base)
            i+=1


    def to_csv(self):
        path = Path(__file__).parent / 'data' / 'detail.csv'
        orm = ORM(model=DetailModel, BASE=base)
        query_set = orm.get_query_set(model=DetailModel)
        df = DataFrame(query_set)
        df.drop('url', axis=1).to_csv(path, index=False, encoding='utf-8')
        print(path)

if __name__ == '__main__':
    detail = DetailInfo()
    detail.to_csv()