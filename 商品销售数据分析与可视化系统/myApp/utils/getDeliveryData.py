from .getBaseData import *
from myApp.models import *

def getChangeList():
    goods = list(getAllGoods())
    diliveryList = []
    for i in goods:
        diliveryList.append(i.isFreeDelivery)
    diliveryList = list(set(diliveryList))
    return diliveryList

def getGeoData(defaultDelivery):
    if defaultDelivery == '不限':
        goods = list(getAllGoods())
    else:
        goods = Products.objects.filter(isFreeDelivery = defaultDelivery)
    cityVolumn = {}
    for i in goods:
        if cityVolumn.get(i.address,-1) == -1:
            cityVolumn[i.address] = 1
        else:
            cityVolumn[i.address] += 1
    mapData = []
    for k,v in cityVolumn.items():
        mapData.append({
            'name':k,
            'value':v
        })
    return mapData