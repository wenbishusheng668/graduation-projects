import time

import django
import requests
import re
import csv
from lxml import etree
import os
import pandas as pd
os.environ.setdefault('DJANGO_SETTINGS_MODULE','新能源汽车数据可视化推荐系统.settings')
django.setup()
from myApp.models import *
def init_csv():
    if not os.path.exists('./carDetail.csv'):
        with open('./carDetail.csv','w',encoding='utf-8',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['carName','fuel','batteryTotal','money','configuration','tags','c_id',])

def spider_main(url,c_id):
    headers = {
        'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
        'HOST':'car.d1ev.com',
        'Cookie':''
    }
    resp = requests.get(url,headers=headers)
    # print(resp.text)
    respXpath = etree.HTML(resp.text)
    trs = respXpath.xpath('//tbody[@id="sale_all"]/tr')
    print(trs)
    if len(trs) == 0:
        return
    for i in trs:
        #名称
        carName = i.xpath('td[1]/div[@class="td_wrapper"]/span[1]/text()')[0]
        #标签
        tags = ''
        try:
            tags = i.xpath('td[1]/div[@class="td_wrapper"]/span[2]/span/span/text()')[0]
        except:
            tags = '无'
        #车配置
        configuration = i.xpath('td[1]/div[@class="td_wrapper"]/div/p/text()')[0]
        #fuelInfos
        fuelInfos = i.xpath('td[2]/div/span/text()')
        #续航
        fuel = fuelInfos[0] if fuelInfos[0] != '--' else '无'
        #电池容量
        batteryTotal = fuelInfos[1] if fuelInfos[1] != '--' else '无'
        # print(fuelInfos)
        #价格
        money = i.xpath('td[3]//text()')[0] if i.xpath('td[3]//text()')[0] != '0.00万' else '暂无报价'

        # print(carName,tags,configuration,fuel,batteryTotal,money)
        carDetail = [carName,fuel,batteryTotal,money,configuration,tags,c_id]
        print(carDetail)
        save_to_csv(carDetail)
        # time.sleep(1)
        # break


def save_to_csv(rowData):
    with open('./carDetail.csv','a',encoding='utf8',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(rowData)



def clearData():
    df = pd.read_csv('./carDetail.csv')
    df.dropna(inplace=True)
    df.drop_duplicates(inplace=True)
    print("数据为%d"%df.shape[0])
    return df.values

def save_to_sql():
    data = clearData()
    for car in data:
        carDetail.objects.create(
            carName=car[0],
            fuel=car[1],
            batteryTotal=car[2],
            money=car[3],
            configuration=car[4],
            tags=car[5],
            c_id=car[6],

        )

if __name__ == '__main__':
    # init_csv()
    df = pd.read_csv('./carInfo.csv')
    id = df.index
    detailLink = df['detailLink'].values
    # print(detailLink)
    # print(detailLink[77])
    k =305
    # for i,item in enumerate(detailLink[305:]):
    #     spider_main(item,id[k])
    #     k += 1
    #     time.sleep(2)
        # break
    save_to_sql()