from .getBaseData import *
from myApp.models import *

def getChangeList():
    goods = list(getAllGoods())
    goodsType = []
    for i in goods:
        goodsType.append(i.type)
    goodsType = list(set(goodsType))
    return goodsType

def getRealData(defaultType):
    if defaultType == '不限':
        goods = list(getAllGoods())
    else:
        goods = Products.objects.filter(type = defaultType)
    dictPrice = {}
    dictNumber = {}
    for i in goods:
        p = float(i.price)
        p = round(p * float(i.buy_len),0)
        if dictPrice.get(i.address,-1) == -1:
            dictPrice[i.address] = p
        else:
            dictPrice[i.address] += p
    for i in goods:
        n = float(i.buy_len)
        if dictNumber.get(i.address,-1) == -1:
            dictNumber[i.address] = n
        else:
            dictNumber[i.address] += n
    RowList = []
    OneColList = []
    TwoColList = []
    RowList = list(dictPrice.keys())
    OneColList = list(dictPrice.values())
    TwoColList = list(dictNumber.values())
    return RowList,OneColList,TwoColList