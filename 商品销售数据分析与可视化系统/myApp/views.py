from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# Create your views here.
from .utils import getScreenData
from .utils import getSummaryData
from .utils import getCurveData
from .utils import getDeliveryData
from .utils import getPreData
from .machine import predication
from myApp.models import *
@csrf_exempt
def screenData(request):
    if request.method == 'GET':
        cityList,volumnList = getScreenData.getSquareData()
        pieList = getScreenData.getPieDatta()
        mapData = getScreenData.getMapData()
        LineRowData,LineColData = getScreenData.getLineData()
        circlieList = getScreenData.getCircleData()
        return JsonResponse({
            'cityList':cityList,
            'volumnList':volumnList,
            'pieList':pieList,
            'mapData':mapData,
            'LineRowData':LineRowData,
            'LineColData':LineColData,
            'circlieList':circlieList
        })

def summary(request):
    if request.method == 'GET':
        goodsCity,goodsType = getSummaryData.getChangeList()
        defaultCity = '不限'
        defaultType = '不限'
        if request.GET.get('city'): defaultCity = request.GET.get('city')
        if request.GET.get('type'): defaultType = request.GET.get('type')
        print(defaultCity,defaultType)
        goodsData = getSummaryData.getSummary(defaultCity,defaultType)
        return JsonResponse({
            'goodsCity':goodsCity,
            'goodsType':goodsType,
            'goodsData':goodsData
        })

def curve(request):
    if request.method == 'GET':
        goodsType = getCurveData.getChangeList()
        defaultType = '不限'
        if request.GET.get('list'): defaultType = request.GET.get('list')
        RowList,OneColList,TwoColList = getCurveData.getRealData(defaultType)
        print(defaultType)
        return JsonResponse({
            'goodsType':goodsType,
            'RowList':RowList,
            'OneColList':OneColList,
            'TwoColList':TwoColList
        })

def delivery(request):
    if request.method == 'GET':
        defaultDelivery = '不限'
        diliveryList = getDeliveryData.getChangeList()
        if request.GET.get('list'): defaultDelivery = request.GET.get('list')
        print(defaultDelivery)
        mapData = getDeliveryData.getGeoData(defaultDelivery)
        return JsonResponse({
            'diliveryList':diliveryList,
            'mapData':mapData
        })

def predictionData(request):
    if request.method == 'GET':
        typeList,addressList,deliveryList = getPreData.getListData()
        type = ''
        price = 0
        address = ''
        delivery = ''
        if request.GET.get('type'): type = request.GET.get('type')
        if request.GET.get('price'): price = int(request.GET.get('price'))
        if request.GET.get('address'): address = request.GET.get('address')
        if request.GET.get('delivery'): delivery = request.GET.get('delivery')
        print(type,price,address,delivery)
        preVolumn = ''
        if type and price and address and delivery:
            trainData = predication.getData()
            model = predication.model_train(trainData)
            preVolumn = predication.pred(model,type,price,address,delivery)
            print(preVolumn)
        return JsonResponse({
            'typeList':typeList,
            'addressList':addressList,
            'deliveryList':deliveryList,
            'preVolumn':preVolumn
        })

@csrf_exempt
def login(request):
    if request.method == 'POST':
        uname = request.POST.get('username')
        pwd = request.POST.get('password')
        message = ''
        print(uname,pwd)
        try:
            user = User.objects.get(username=uname,password=pwd)
            print(user)
            message = '登录成功'
            print(message)
            return JsonResponse({
                'username':uname,
                'message': message
            })
        except:
            print(1)
            return JsonResponse({
                'message': '登录失败'
            })
@csrf_exempt
def register(request):
    if request.method == 'POST':
        uname = request.POST.get('username')
        pwd = request.POST.get('password')
        message = ''
        print(uname,pwd)
        try:
            User.objects.get(username=uname)
            message = '账号已存在'
        except:
            if not uname or not pwd:
                message = '不允许为空'
            else:
                User.objects.create(username=uname,password=pwd)
        return JsonResponse({
            'message': message
        })
