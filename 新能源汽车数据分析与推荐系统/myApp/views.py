import random

from django.shortcuts import render,redirect
from myApp.models import *
from django.http import HttpResponseRedirect
from django.contrib import messages
from utils.getPublicData import *
from utils.getChartData import *
from model.index import *
from snownlp import SnowNLP
# Create your views here.

def home(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    maxCarBrand,maxCarDetail,maxCarName,maxCarPrice = getHeaderData()
    typeSelectList = getSelectList()
    defaultType = '纯电动'
    if request.GET.get('type'):defaultType = request.GET.get('type')
    print(defaultType)
    xData,yData = getHomeBarData(defaultType)
    tableData = list(getAllCarinfoData())
    def map_fn(item):
        item.carTags = item.carTags.split(sep='/')
        item.totalTags = item.totalTags.split(sep='/')
        return item
    tableData = list(map(map_fn,tableData))
    return render(request,'index.html',{
        'userInfo':userInfo,
        'maxCarBrand':maxCarBrand,
        'maxCarDetail':maxCarDetail,
        'maxCarName':maxCarName,
        'maxCarPrice':maxCarPrice,
        'typeSelectList':typeSelectList,
        'defaultType':defaultType,
        'xData':xData,
        'yData':yData,
        'tableData':tableData
    })



def carDetail(request,c_id):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    c_id = c_id
    def map_fn(item):
        item.configuration = item.configuration.split(sep='/')
        # item.totalTags = item.totalTags.split(sep='/')
        return item
    carDetailList,fatherName = getCarDetailData(c_id)
    carDetailList = list(map(map_fn, carDetailList))

    return render(request,'carDetail.html',{
        'userInfo':userInfo,
        'carDetailList':carDetailList,
        'fatherName':fatherName
    })


def carTui(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    userId = userInfo.id
    carListId = modelFn(userId)
    carListId = list(set(carListId))
    carList = []
    for i in carListId:
        for j in list(getAllCarinfoData()):
            if i == j.id:
                carList.append(j)
    carList = random.sample(carList,12)
    def map_fn(item):
        item.carTags = item.carTags.split(sep='/')
        item.totalTags = item.totalTags.split(sep='/')
        return item
    carList = list(map(map_fn,carList))
    return render(request,'carTui.html',{
        'userInfo':userInfo,
        'carList':carList
    })

def priceChar(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    top10Name,minMoney,maxMoney = top10MoneyData()
    print(minMoney,maxMoney)
    result = getMonneySquare()
    return render(request,'priceChar.html',{
        'userInfo':userInfo,
        'top10Name':top10Name,
        'minMoney':minMoney,
        'maxMoney':maxMoney,
        'result':result
    })



def typeChar(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    typeDatas = typeCarData()
    return render(request,'typeChar.html',{
        'userInfo':userInfo,
        'typeDatas':typeDatas
    })


def quickChar(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    quickListData = getQuickData()
    return render(request,'quickChar.html',{
        'userInfo':userInfo,
        'quickListData':quickListData[1:]
    })


def speedChar(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    speedRwos,speedCols = getSpeedData()
    return render(request,'speedChar.html',{
        'userInfo':userInfo,
        'speedRwos':speedRwos,
        'speedCols':speedCols
    })

def autoPlay(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    autoPlayData = getautoPlayData()
    return render(request,'autoPlay.html',{
        'userInfo':userInfo,
        'autoPlayData':autoPlayData
    })


def carNameCloud(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    autoPlayData = getautoPlayData()
    return render(request,'carNameCloud.html',{
        'userInfo':userInfo,
        'autoPlayData':autoPlayData
    })


def carTagsCloud(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    autoPlayData = getautoPlayData()
    return render(request,'carTagsCloud.html',{
        'userInfo':userInfo,
        'autoPlayData':autoPlayData
    })

def fuelChar(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    # autoPlayData = getautoPlayData()
    xData,yData = getFuelData()
    return render(request,'fuelChar.html',{
        'userInfo':userInfo,
        'xData':xData,
        'yData':yData
    })

def modelChar(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    commentsList = list(getAllArticleData())
    titleList = list(set(x.title for x in commentsList))

    defaultTitle = '极氪001车友圈'
    if request.GET.get('title'):defaultTitle = request.GET.get('title')
    print(defaultTitle)
    xData = ['消极','积极']
    yData = [0,0]
    for i in commentsList:
        if i.title == defaultTitle:
            try:
                value = SnowNLP(i.content).sentiments
                if value >= 0.5:
                    yData[1] += 1
                else:
                    yData[0] += 1
            except:
                continue
    print(yData)
    resultPie = [{
        'name':'积极',
        'value':0
    },{
        'name':'消极',
        'value':0
    },]
    for i in commentsList:
        if i.title == defaultTitle:
            try:
                value = SnowNLP(i.content).sentiments
                if value >= 0.5:
                    resultPie[0]['value'] += 1
                else:
                    resultPie[1]['value'] += 1
            except:
                pass
    print(resultPie)
    likeNumDic = {}
    for i in commentsList:
        if i.title == defaultTitle:
            if likeNumDic.get(i.content,-1) == -1:
                likeNumDic[i.content] = i.likeNum

    sortedlikeNum = list(sorted(likeNumDic.items(),key=lambda x:x[1],reverse=True))
    x1Data = [x[0] for x in sortedlikeNum]
    y1Data = [int(x[1]) for x in sortedlikeNum]
    # print(x1Data,y1Data)
    tableData = []
    for i in commentsList:
        if i.title == defaultTitle:
            tableData.append(i)

    return render(request,'modelChar.html',{
        'userInfo':userInfo,
        'titleList':titleList,
        'defaultTitle':defaultTitle,
        'xData':xData,
        'yData':yData,
        'resultPie':resultPie,
        'x1Data':x1Data,
        'y1Data':y1Data,
        'tableData':tableData
    })


def logOut(request):
    request.session.clear()
    return redirect('login')



def login(request):
    if request.method == 'GET':
        return render(request,'login.html',{})
    else:
        uname = request.POST.get('username')
        password = request.POST.get('password')
        print(uname,password)
        try:
            user = User.objects.get(username=uname,password=password)
            request.session['username'] = uname
            return redirect('/myApp/home')
        except:
            messages.error(request,'登录错误，请输入正确的用户名面密码')
            return HttpResponseRedirect('/myApp/login')


def register(request):
    if request.method == 'GET':
        return render(request, 'register.html', {})
    else:
        uname = request.POST.get('username')
        password = request.POST.get('password')
        checkPassword = request.POST.get('checkPassword')
        print(uname,password,checkPassword)
        message = ''
        try:
            User.objects.get(username=uname)
            message = '账号已存在'
            messages.error(request,message)
            return HttpResponseRedirect('/myApp/register/')
        except:
            if not uname or not password or not checkPassword:
                message = '输入信息不能为空'
                messages.error(request, message)
                return HttpResponseRedirect('/myApp/register/')
            elif password != checkPassword:
                message = '请确认您的密码正确'
                messages.error(request, message)
                return HttpResponseRedirect('/myApp/register/')
            else:
                User.objects.create(username=uname,password=password)
        return render(request, 'login.html', {})
