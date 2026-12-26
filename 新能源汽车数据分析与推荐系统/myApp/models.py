from django.db import models

# Create your models here.
class carInfo(models.Model):
    id = models.AutoField("id",primary_key=True)
    carName = models.CharField("车名",max_length=255,default='')
    carImage = models.CharField("图片",max_length=2555,default='')
    detailLink = models.CharField("详情链接",max_length=255,default='')
    carTags = models.CharField("标签",max_length=255,default='')
    totalTags = models.CharField("总标签",max_length=255,default='')
    money = models.CharField("价格", max_length=255, default='')
    quickly = models.CharField("快充", max_length=255, default='')
    speed100 = models.CharField("百米速度",max_length=255,default='')
    OTA = models.CharField("OTA",max_length=255,default='')
    batteryTotal = models.CharField("电池容量",max_length=255,default='')
    autoPlay = models.CharField("自动驾驶",max_length=255,default='')
    fuel = models.CharField("里程",max_length=255,default='')

    class Meta:
        db_table = "carinfo"



class carDetail(models.Model):
    id = models.AutoField("id",primary_key=True)
    carName = models.CharField("车名",max_length=255,default='')
    fuel = models.CharField("里程",max_length=255,default='')
    batteryTotal = models.CharField("电池容量",max_length=255,default='')
    money = models.CharField("价格",max_length=255,default='')
    configuration = models.CharField("配置",max_length=255,default='')
    tags = models.CharField("标签",max_length=255,default='')
    c_id = models.CharField("车系",max_length=255,default='')


    class Meta:
        db_table = "cardetail"


class Article(models.Model):
    id = models.AutoField("id",primary_key=True)
    title = models.CharField("标题",max_length=255,default='')
    content = models.CharField("内容",max_length=2555,default='')
    img = models.CharField("配图",max_length=2555,default='')
    likeNum = models.CharField("点赞人数",max_length=255,default='')
    commentsLen = models.CharField("评论人数",max_length=255,default='')
    authorName = models.CharField("评论人",max_length=255,default='')
    authorAvatar = models.CharField("评论头像",max_length=255,default='')


    class Meta:
        db_table = "article"


class User(models.Model):
    id = models.AutoField("id",primary_key=True)
    username = models.CharField("用户名",max_length=255,default='')
    password = models.CharField("密码",max_length=255,default='')
    createTime = models.DateField("创建时间",auto_now_add=True)

    class Meta:
        db_table = "User"
