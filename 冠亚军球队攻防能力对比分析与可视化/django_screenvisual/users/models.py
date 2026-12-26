from django.db import models

# Create your models here.
class User(models.Model):
    name = models.CharField(max_length=200,verbose_name='姓名')
    email = models.EmailField(max_length=200,verbose_name='邮箱')
    password = models.CharField(max_length=200,verbose_name='密码')
    created_at = models.DateTimeField(auto_now_add=True,verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True,verbose_name='更新时间')