from .getBaseData import *
from myApp.models import *

def getChangeList():
    goods = list(getAllGoods())
    goodsType = []
    goodsCity = []
    for i in goods:
        goodsCity.append(i.address)
        goodsType.append(i.type)
    goodsType = list(set(goodsType))
    goodsCity = list(set(goodsCity))
    return goodsCity,goodsType

def getSummary(defaultCity,defaultType):
    if defaultCity == '不限' and defaultType == '不限':
        goods = list(getAllGoods())
    elif defaultCity == '不限':
        goods = Products.objects.filter(type = defaultType)
    elif defaultType == '不限':
         goods = Products.objects.filter(address=defaultCity)
    else:
        goods = Products.objects.filter(type = defaultType,address=defaultCity)
    goodData = []
    for good in goods:
        goodData.append({
            'id':good.id,
            'type':good.type,
            'title':good.title,
            'price':good.price,
            'buyLen':good.buy_len,
            'imgSrc':good.img_src,
            'name':good.name,
            'address':good.address,
            'isFreeDelivery':good.isFreeDelivery,
            'href':good.href,
            'nameHref':good.nameHref
        })
    return goodData