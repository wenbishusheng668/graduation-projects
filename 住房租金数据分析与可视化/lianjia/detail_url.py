import time

from sniper import ORM
from city.model import CityModel
from city.model import base as city_base
from zufang.model import ZufangModel
from zufang.model import base as zufang_base
from zufang.zufang_spider import ZufangSpider
from zufang.settings import CACHE_PATH, ROOT_PATH

class DetailUrlSpider:

    def __init__(self):
        self.city = ORM(model=CityModel, BASE=city_base).get_query_set(model=CityModel)

    def run(self):
        for city in self.city:
            href = city.get('href')
            city_id = city.get('id')
            print(city_id)
            if int(city_id) > 320:
                for i in range(5):
                    spider = ZufangSpider(
                        url=href,
                        name='zufang',
                        BASE=zufang_base,
                        pn=i+1,
                        CACHE_PATH=CACHE_PATH,
                        ROOT_PATH=ROOT_PATH
                    )
                    spider.save_to_sql(model=ZufangModel, BASE=zufang_base)
                    time.sleep(10)

if __name__ == '__main__':
    detail_url = DetailUrlSpider()
    detail_url.run()