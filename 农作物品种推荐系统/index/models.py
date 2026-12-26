from django.db import models
from param.parameterized import default_label_formatter

from user.models import User


class Info(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(verbose_name="名称", default='', max_length=100)
    result = models.CharField(verbose_name="结果", default='', max_length=100)
    status = models.CharField(verbose_name="状态", default='', max_length=100)
    owner = models.CharField(verbose_name="操作人", default='', max_length=100)
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 't_info'


class SysLog(models.Model):
    """
    日志表
    """
    id = models.AutoField(primary_key=True)
    account = models.CharField(verbose_name='操作账户', max_length=32, default='')
    type = models.CharField(verbose_name='操作类型', max_length=32, default='')
    msg = models.CharField(verbose_name='日志内容', max_length=255, default='')
    ipaddr = models.CharField(verbose_name='操作IP', max_length=32, default='')
    browser = models.CharField(verbose_name='浏览器版本', max_length=50, default='')
    system = models.CharField(verbose_name='操作系统', max_length=50, default='')
    status = models.IntegerField(verbose_name='操作状态(1正常，0错误)', default=1)
    append_time = models.DateTimeField(auto_now=True, verbose_name='创建时间', max_length=100)

    def __str__(self):
        return self.account

    class Meta:
        managed = True
        db_table = 't_log'


# 作物种类模型
class CropCategory(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, verbose_name="作物种类名称")
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = '作物种类'
        verbose_name_plural = '作物种类'


# 农作物品种模型
class CropVariety(models.Model):
    area_choices = [
        ('华东区', '华东区'),
        ('华北区', '华北区'),
        ('华南区', '华南区'),
        ('华中区', '华中区'),
        ('西南区', '西南区'),
        ('西北区', '西北区'),
        ('东北区', '东北区'),
    ]
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, verbose_name="品种名称")
    crop_type = models.CharField(max_length=255, verbose_name="作物类型", default='')
    category = models.ForeignKey(CropCategory, on_delete=models.CASCADE, verbose_name="所属作物种类")
    area = models.CharField(verbose_name="地理位置", default='', max_length=100, choices=area_choices)
    growth_period = models.CharField(max_length=100, verbose_name="生长周期")
    yield_info = models.CharField(max_length=100, verbose_name="产量")
    cost_input = models.IntegerField(verbose_name="成本投入", default=0)
    price = models.FloatField(verbose_name="市场价格", default=0)
    temperature = models.IntegerField(verbose_name="温度", default=0)
    disease_resistance = models.TextField(verbose_name="抗病性")
    suitable_environment = models.TextField(verbose_name="适应环境")
    create_time = models.DateTimeField('创建时间', auto_now_add=True)
    crop_detail=models.TextField(verbose_name="作物概述",default="")
    disease_prevention=models.TextField(verbose_name="防病害",default="")
    crop_source=models.CharField(max_length=100, verbose_name="品种来源",default="")
    applyer=models.CharField(max_length=100, verbose_name="申请者",default="")
    maker=models.CharField(max_length=100, verbose_name="育种者",default="")
    difficulty=models.CharField(max_length=100, verbose_name="栽培技术要点",default="")
    perform=models.CharField(max_length=100, verbose_name="产量表现",default="")
    character=models.CharField(max_length=100, verbose_name="特征特性",default="")

    def __str__(self):
        return self.crop_type

    class Meta:
        verbose_name = '农作物品种'
        verbose_name_plural = '农作物品种'


class UserBehavior(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='behaviors', verbose_name="用户")
    crop = models.ForeignKey(CropVariety, on_delete=models.CASCADE, verbose_name="作物品种")
    action = models.CharField(max_length=50, verbose_name="行为类型", default='')
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="时间戳")

    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.crop.name}"


# 图片与视频模型
class MediaResource(models.Model):
    id = models.AutoField(primary_key=True)
    crop_variety = models.ForeignKey(CropVariety, related_name='media', on_delete=models.CASCADE, verbose_name="关联品种")
    media_type_choices = [
        ('image', '图片'),
        ('video', '视频'),
    ]
    media_type = models.CharField(max_length=10, choices=media_type_choices, verbose_name="资源类型")
    url = models.FileField(verbose_name="资源链接", upload_to='media')
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    def __str__(self):
        return f"{self.crop_variety.name} - {self.get_media_type_display()}"

    class Meta:
        verbose_name = '媒体资源'
        verbose_name_plural = '媒体资源'


# 种植指南模型
class PlantingGuide(models.Model):
    id = models.AutoField(primary_key=True)
    crop_variety = models.ForeignKey(CropVariety, related_name='guides', on_delete=models.CASCADE, verbose_name="关联品种")
    sowing_instructions = models.TextField(verbose_name="播种指南")
    fertilization_instructions = models.TextField(verbose_name="施肥指南")
    irrigation_instructions = models.TextField(verbose_name="灌溉指南")
    pest_control_instructions = models.TextField(verbose_name="病虫害防治指南")
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    def __str__(self):
        return f"种植指南 - {self.crop_variety.name}"

    class Meta:
        verbose_name = '种植指南'
        verbose_name_plural = '种植指南'


class Message(models.Model):
    user_id = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_id_id', verbose_name="发送人")
    talker_type = models.SmallIntegerField(verbose_name="聊天类型")
    talker_id = models.ForeignKey(User, on_delete=models.CASCADE, related_name='talker_id_id', verbose_name="接收人")
    create_time = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    content = models.TextField(verbose_name="内容")

    def __str__(self):
        return self.content

    class Meta:
        db_table = 't_message'
class Tuijian(models.Model):
    area_choices = [
        ('华东区', '华东区'),
        ('华北区', '华北区'),
        ('华南区', '华南区'),
        ('华中区', '华中区'),
        ('西南区', '西南区'),
        ('西北区', '西北区'),
        ('东北区', '东北区'),
    ]
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=255, verbose_name="品种名称")
    crop_type = models.CharField(max_length=255, verbose_name="作物类型", default='')
    area = models.CharField(verbose_name="地理位置", default='', max_length=100, choices=area_choices)
    disease_prevention = models.TextField(verbose_name="防病害")
    nums=models.IntegerField(verbose_name="次数",default=0)
    environment=models.TextField(verbose_name="适应环境",default="")
    def __str__(self):
        return self.crop_type

    class Meta:
        verbose_name = '推荐'
        verbose_name_plural = '推荐'