from .getBaseData import *


def getSquareData():
    goods = list(getAllGoods())
    goodsVolumn = {}
    for i in goods:
        if goodsVolumn.get(i.address,-1):
            goodsVolumn[i.address] = int(i.buy_len)
        else:
            goodsVolumn[i.address] += int(i.buy_len)
    goodsSortVolumn = sorted(goodsVolumn.items(),key = lambda x:x[1],reverse=True)
    cityList = []
    volumnList = []
    for i in goodsSortVolumn:
        cityList.append(i[0])
        volumnList.append(i[1])
    return cityList[:7],volumnList[:7]

def getPieDatta():
    goods = list(getAllGoods())
    goodsNumber = {}
    for i in goods:
        if goodsNumber.get(i.type,-1) == -1:
            goodsNumber[i.type] = 1
        else:
            goodsNumber[i.type] += 1
    pieList = []
    for k,v in goodsNumber.items():
        pieList.append({
            'name':k,
            'value':v
        })
    return pieList

def getMapData():
    goods = list(getAllGoods())
    cityVolume = {}
    for i in goods:
        if cityVolume.get(i.address,-1) == -1:
            cityVolume[i.address] = 1
        else:
            cityVolume[i.address] += 1
    mapData = []
    for k,v in cityVolume.items():
        mapData.append({
            'name':k,
            'value':v
        })
    return mapData

def getLineData():
    goods = list(getAllGoods())
    priceDict = {'0-100':0,'100-200':0,'200-500':0,'500-1000':0,'千元以上':0}
    for i in goods:
        p = float(i.price)
        if p < 100:
            priceDict['0-100'] += 1
        elif p >= 100 and p < 200:
            priceDict['100-200'] += 1
        elif p >= 200 and p < 500:
            priceDict['100-200'] += 1
        elif p >= 500 and p < 1000:
            priceDict['100-200'] += 1
        else:
            priceDict['千元以上'] += 1
    LineRowData = list(priceDict.keys())
    LineColData = list(priceDict.values())
    return LineRowData,LineColData

def getCircleData():
    goods = list(getAllGoods())
    sumDict = {}
    sumPrice = 0
    for i in goods:
        p = float(i.price)
        sumPrice += p
        if sumDict.get(i.type,-1) == -1:
            sumDict[i.type] = p
        else:
            sumDict[i.type] += p
    for key in sumDict:
        sumDict[key] = round(sumDict[key]/sumPrice * 100,0)
    circlieList = []
    for k ,v in sumDict.items():
        circlieList.append({
            'name':k,
            'value':v
        })
    return circlieList


