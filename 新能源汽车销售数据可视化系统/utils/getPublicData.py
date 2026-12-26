from myApp.models import *


def getAllCarinfoData():
    carInfoList = carInfo.objects.all()
    return carInfoList


def getAllCarDetailData():
    carDetailList = carDetail.objects.all()
    return carDetailList


def getAllArticleData():
    ArticleList = Article.objects.all()
    return ArticleList


def getAllUserData():
    userList = carInfo.objects.all()
    return userList