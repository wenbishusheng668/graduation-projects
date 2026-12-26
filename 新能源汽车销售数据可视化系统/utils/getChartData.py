import re

from utils.getPublicData import *
from myApp.models import *
import json
carInfoList = list(getAllCarinfoData())
carDetailList = list(getAllCarDetailData())
ArticleList = list(getAllArticleData())
userList = list(getAllUserData())

def getHeaderData():
    maxCarBrand = len(carInfoList)
    maxCarDetail = len(carDetailList)
    print(maxCarDetail,maxCarBrand)
    cleanen_data = []
    for item in carInfoList:
        try:
            num = float(item.money.split('-')[1])
        except:
            num = 0
        cleanen_data.append([num,item.carName])
    print(cleanen_data)
    sorted_data = sorted(cleanen_data,key=lambda x:x[0],reverse=True)
    maxCarPrice = sorted_data[0][0]
    maxCarName = sorted_data[0][1]
    print(maxCarPrice,maxCarName)
    return maxCarBrand,maxCarDetail,maxCarName,maxCarPrice


def getSelectList():
    # carInfoList
    cleanData = [item.carTags.split('/')[2] for item in carInfoList]
    # print(cleanData)
    typeSelectList = list(set(cleanData))
    # print(typeSelectList)
    filter_data = [item for item in typeSelectList if item != '无']
    # print(filter_data)
    return filter_data


def getHomeBarData(defaultType):
    print(defaultType)
    carInfoFilList = carInfo.objects.filter(carTags__contains=defaultType)
    print(carInfoFilList)
    xData = []
    yData = []
    for i in carInfoFilList:
        try:
            yData.append(float(i.money.split('-')[1]))
            xData.append(i.carName)
        except:
            continue

    return xData[:10],yData[:10]


def getCarDetailData(id):
    carDetailList = carDetail.objects.filter(c_id=id)
    fatherName = carInfoList[id].carName
    return carDetailList,fatherName


def top10MoneyData():
    carInfoList = list(getAllCarinfoData())
    def map_fn(item):
        try:
            item.money = item.money.split(sep='-')
            if item.money[0] == '':
                item.money = [0,0]
            if len(item.money) == 1:
                item.money = [item.money[0],item.money[0]]
            print(item.money)
        except:
            item.money = [0,0]
        return item

    carInfoListNew = list(map(map_fn, carInfoList))
    carInfoListSort = list(sorted(carInfoListNew, key=lambda x: float(x.money[0]), reverse=True))
    # print(carInfoListSort)
    top10Name = [x.carName for x in carInfoListSort][:10]
    print(top10Name)
    minMoney = [float(x.money[0]) for x in carInfoListSort[:10]]
    maxMoney = [float(x.money[1]) for x in carInfoListSort[:10]]
    print(minMoney,maxMoney)
    return top10Name,minMoney,maxMoney

def getMonneySquare():
    carInfoList = list(getAllCarinfoData())
    money = ['小于10万','10-20万','20-30万','30-50万','50-70万','70到100万','100万以上']
    result = [{'name':x,'value':0} for x in money]
    def map_fn(item):
        try:
            item.money = item.money.split(sep='-')
            if item.money[0] == '':
                item.money = [0,0]
            if len(item.money) == 1:
                item.money = [item.money[0],item.money[0]]
        except:
            item.money = [0,0]
        return item

    carInfoListNew = list(map(map_fn, carInfoList))
    for i in carInfoListNew:
        priceX = float(i.money[0])
        # print(priceX)
        if priceX < 10:
            result[0]['value'] += 1
        elif priceX < 20:
            result[1]['value'] += 1
        elif priceX < 30:
            result[2]['value'] += 1
        elif priceX < 50:
            result[3]['value'] += 1
        elif priceX < 70:
            result[4]['value'] += 1
        elif priceX < 100:
            result[5]['value'] += 1
        else:
            result[6]['value'] += 1
    # print(result)
    return result

def typeCarData():
    carInfoList = list(getAllCarinfoData())
    def map_fn(item):
        item.carTags = item.carTags.split(sep='/')
        item.totalTags = item.totalTags.split(sep='/')
        return item
    carInfoList = list(map(map_fn,carInfoList))
    typeData = {}
    for i in carInfoList:
        if typeData.get(i.carTags[1],-1) == -1:
            typeData[i.carTags[1]] = 1
        else:
            typeData[i.carTags[1]] += 1
    print(typeData)
    typeDatas = []
    for k,v in typeData.items():
        typeDatas.append({
            'name':k,
            'value':v
        })
    print(typeDatas)
    return typeDatas

def getQuickData():
    carInfoList = list(getAllCarinfoData())
    def map_fn(item):
        try:
            if item.quickly == '无':
                item.quickly = 0.0
            else:
                item.quickly = float(re.findall(r'\d+\.\d+',item.quickly)[0])
        except:
            item.quickly =  0.0
        return item
    carInfoList = list(map(map_fn,carInfoList))
    quickDic = {}
    for i in carInfoList:
        if quickDic.get(i.quickly,-1) == -1:
            quickDic[i.quickly] = 1.0
        else:
            quickDic[i.quickly] += 1.0
    print(quickDic)
    quickListData = []
    for k,v in quickDic.items():
        quickListData.append([k,v])
    print(quickListData)
    return quickListData

def getSpeedData():
    carInfoList = list(getAllCarinfoData())
    def map_fn(item):
        if item.speed100 == '无':
            item.speed100 = 100.0
        else:
            item.speed100 = float(item.speed100.replace('秒',''))
        return item
    carInfoList = list(map(map_fn,carInfoList))
    # top20Speed = sorted(carInfoList.speed100,key=)
    top20Speed = sorted(carInfoList, key=lambda x: x.speed100, reverse=False)[:20]
    print(top20Speed[0])
    speedCols = [x.speed100 for x in top20Speed]
    speedRwos = [x.carName for x in top20Speed]
    print(speedRwos,speedCols)
    return speedRwos,speedCols

def getautoPlayData():
    carInfoList = list(getAllCarinfoData())
    autoDic = {}
    for i in carInfoList:
        if autoDic.get(i.autoPlay,-1) == -1:
            autoDic[i.autoPlay] = 1
        else:
            autoDic[i.autoPlay] += 1
    print(autoDic)
    autoPlayData = []
    for k,v in autoDic.items():
        autoPlayData.append({
            'name':k,
            'value':v
        })
    print(autoPlayData)
    return autoPlayData


def getFuelData():
    carInfoList = list(getAllCarinfoData())
    fuelDic = {}
    def map_fn(item):
        if item.fuel == '无':
            item.fuel = 0
        else:
            item.fuel = int(item.fuel.replace('km', ''))
        return item
    carInfoList = list(map(map_fn,carInfoList))
    # for i in carInfoList:
    #     if fuelDic.get(i.fuel,-1) == -1:
    #         fuelDic[i.fuel] = 1
    #     else:
    #         fuelDic[i.fuel] += 1
    fuelRange = ['小于100km', '100-200km', '200-300km', '300-500km', '500-700km', '700到1000km', '1000km以上']
    result = [{'name': x, 'value': 0} for x in fuelRange]
    for i in carInfoList:
        priceX = float(i.fuel)
        # print(priceX)
        if priceX < 100:
            result[0]['value'] += 1
        elif priceX < 200:
            result[1]['value'] += 1
        elif priceX < 300:
            result[2]['value'] += 1
        elif priceX < 500:
            result[3]['value'] += 1
        elif priceX < 700:
            result[4]['value'] += 1
        elif priceX < 1000:
            result[5]['value'] += 1
        else:
            result[6]['value'] += 1
    print(result)
    xData = []
    yData = []
    for i in result:
        xData.append(i['name'])
        yData.append(i['value'])
    # print(xData,yData)
    return xData,yData
