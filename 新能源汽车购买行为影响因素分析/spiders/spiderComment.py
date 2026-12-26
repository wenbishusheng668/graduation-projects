import django
import pandas as pd
import requests
from lxml import etree
import os
import csv
os.environ.setdefault('DJANGO_SETTINGS_MODULE','新能源汽车数据可视化推荐系统.settings')
django.setup()
from myApp.models import *
class Spider(object):
    def __init__(self):
        self.id = 1
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
            'HOST': 'car.d1ev.com'
        }

    def init_csv(self):
        if not os.path.exists('./article.csv'):
            with open('./article.csv', 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(
                    ['title', 'content', 'img', 'likeNum', 'commentsLen', 'authorName', 'authorAvatar'])
    def spider_main(self,url):
        resp = requests.get(url,headers=self.headers)
        respXpath = etree.HTML(resp.text)
        lis = respXpath.xpath('//ul[@id="list_info_series_ul"]/li')
        detailLinks = []
        for li in lis:
            detailLinks.append(
                li.xpath('./div[@class="img--wrapper"]/a/@href')[0]
            )
        # print(detailLinks)
        for detail in detailLinks:
            try:
                resp = requests.get(detail, headers=self.headers)
                respXpath = etree.HTML(resp.text)
                commentsLink = respXpath.xpath('//div[@class="division_more"][1]/a/@href')[0]
                # print(commentsLink)
                resp = requests.get(commentsLink, headers=self.headers)
                respXpath = etree.HTML(resp.text)
                # title
                title = respXpath.xpath('//div[@class="info-title"]/text()')[0].strip()
                print(title)
                lis = respXpath.xpath('//li[@class="post_li"]')
                for li in lis:
                    try:
                        authorAvatar = li.xpath('.//div[@class="author--pic img--wrapper"]/img/@src')[0]
                        authorName = li.xpath('.//div[@class="info-wrapper"]/span[@class="info-name"]/text()')[0]
                        # print(authorAvatar, authorName)

                        # content
                        try:
                            try:
                                content = li.xpath('.//p[@class="li_desc"]/text()')[0]
                            except:
                                content = li.xpath('.//div[@class="li_desc"]/text()')[0]
                        except:
                            content = ''
                        # img
                        img = li.xpath('.//div[@class="img--wrapper"]/img/@src')[0]
                        # print(content, img)
                        # likeNum
                        likeNum = li.xpath('.//li[contains(@class,"box_like")]/text()')[0].strip()
                        commentsLen = li.xpath('.//li[@class="box_comment"]/a/text()')[0].strip()
                        # print(likeNum, commentsLen)
                        self.save_to_csv([title,content,img,likeNum,commentsLen,authorName,authorAvatar])
                    except:
                        continue
            except:
                continue

    def save_to_csv(self,rowData):
        with open('./article.csv', 'a', encoding='utf8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(rowData)

    def clearData(self):
        df = pd.read_csv('./article.csv')
        df.dropna(inplace=True)
        df.drop_duplicates(inplace=True)
        print("数据为%d" % df.shape[0])
        return df.values

    def save_to_sql(self):
        data = self.clearData()
        for car in data:
            try:
                Article.objects.create(
                    title=car[0],
                    content=car[1],
                    img=car[2],
                    likeNum=car[3],
                    commentsLen=car[4],
                    authorName=car[5],
                    authorAvatar=car[6],

                )
            except:
                continue

if __name__ == '__main__':
    url = 'https://car.d1ev.com/'
    spiderObj = Spider()
    # spiderObj.init_csv()
    # spiderObj.spider_main(url)
    spiderObj.save_to_sql()