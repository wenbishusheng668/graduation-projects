from .getBaseData import *
from myApp.models import *

def getListData():
    goods = list(getAllGoods())
    typeList = []
    addressList = []
    deliveryList = []
    for i in goods:
        typeList.append(i.type)
        addressList.append(i.address)
        deliveryList.append(i.isFreeDelivery)

    typeList = list(set(typeList))
    addressList = list(set(addressList))
    deliveryList = list(set(deliveryList))
    return typeList,addressList,deliveryList