import django
import pandas as pd
import requests
import re
import csv
from lxml import etree
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','新能源汽车数据可视化推荐系统.settings')
django.setup()
from myApp.models import *
def init_csv():
    if not os.path.exists('./carInfo.csv'):
        with open('./carInfo.csv','w',encoding='utf-8',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['carName','carImage','detailLink','carTags','totalTags','money','quickly','speed100','OTA','batteryTotal','autoPlay','fuel'])


def spider_main(url):
    headers = {
        'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
        'HOST':'car.d1ev.com'
    }
    resp = requests.get(url,headers=headers)
    # print(resp.text)
    respXpath = etree.HTML(resp.text)
    lis = respXpath.xpath('//ul[@id="list_info_series_ul"]/li')
    # print(lis)
    for i in lis:
        #车名
        carName = i.xpath('div[@class="li_price"]//p[@class="info_title"]/text()')[0]

        #车图
        carImage = i.xpath('div[@class="img--wrapper"]//img/@data-src')[0]
        #详情链接
        detailLink = i.xpath('div[@class="li_price"]//li[@class="info_name"]/a/@href')[0]
        #车标签
        carTags = i.xpath('div[@class="li_price"]//ul[@class="price_wrapper"]/li[4]/text()')[0]
        #总标签
        totalTags = '/'.join(i.xpath('div[@class="li_price"]//li[@class="info_name"]/div/span/text()'))
        #价格
        money = i.xpath('div[@class="li_price"]/ul[@class="price_wrapper"]/li[2]/span[1]/text()')[0]
        #快充
        quickly = i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[2]/span/text()')[0] if \
            i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[2]/span/text()')[0] != '-' else '无'
        #百公里加速
        speed100 = i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[3]/span/text()')[0] if \
            i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[3]/span/text()')[0] != '-' else '无'
        #OTA
        try:
            OTA = i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[4]/span/text()')[0] if \
                i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[4]/span/text()')[0] != '-' else '无'
        except:
            OTA = '无'
        #电池容量
        batteryTotal = i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[5]/span/text()')[0] if \
                i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[5]/span/text()')[0] != '-' else '无'
        #自动驾驶
        autoPlay = i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[6]/span/text()')[0] if \
                i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[6]/span/text()')[0] != '-' else '无'
        #续航
        fuel = i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[1]/span/text()')[0] if \
                i.xpath('div[@class="li_price"]/ul[@class="price_other"]/li[1]/span/text()')[0] != '-' else '无'
        # print(carName,carImage,detailLink,carTags,totalTags,money,quickly,speed100,OTA,batteryTotal,autoPlay,fuel)
        # break
        carInfo = [carName,carImage,detailLink,carTags,totalTags,money,quickly,speed100,OTA,batteryTotal,autoPlay,fuel]
        save_to_csv(carInfo)

def save_to_csv(rowData):
    with open('./carInfo.csv','a',encoding='utf8',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(rowData)


def clearData():
    df = pd.read_csv('./carInfo.csv')
    df.dropna(inplace=True)
    df.drop_duplicates(inplace=True)
    print("数据为%d"%df.shape[0])
    return df.values

def save_to_sql():
    data = clearData()
    for car in data:
        carInfo.objects.create(
            carName=car[0],
            carImage=car[1],
            detailLink=car[2],
            carTags=car[3],
            totalTags=car[4],
            money=car[5],
            quickly=car[6],
            speed100=car[7],
            OTA=car[8],
            batteryTotal=car[9],
            autoPlay=car[10],
            fuel=car[11],

        )


if __name__ == '__main__':
    url = 'https://car.d1ev.com/'
    init_csv()
    spider_main(url)
    save_to_sql()