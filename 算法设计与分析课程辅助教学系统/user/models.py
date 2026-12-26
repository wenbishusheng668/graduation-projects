# coding=utf-8
from django.db import models
from django.contrib.auth.models import AbstractUser


class Role(models.Model):
    """
    角色表
    """
    id = models.AutoField(primary_key=True)
    name = models.CharField(verbose_name='角色名称', default='', max_length=50)
    abbreviation = models.CharField(max_length=32, blank=True, null=True, verbose_name="缩写")
    remark = models.CharField(max_length=128, blank=True, null=True, verbose_name="备注")
    order = models.IntegerField(blank=True, null=True, verbose_name="排序号")
    create_time = models.DateTimeField(verbose_name='创建时间', auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'role'


class User(AbstractUser):
    '''用户模型类'''
    phone = models.CharField(max_length=11, verbose_name='联系方式', default='',null=True)
    description = models.TextField('个人描述')
    role = models.CharField(verbose_name="角色",default='学生',max_length=100)
    class Meta:
        db_table = 'user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name


