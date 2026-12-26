from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.login),
    path('index', views.index,name='首页'),
    path('personal', views.personal,name='个人信息'),
    path('login_out', views.login_out,name='注销登录'),
    path('get_data',views.get_data,name='获取数据'),
    path('data',views.data),
    path('register',views.register),
    path('del_data',views.del_data),
    path('edit_data',views.edit_data),
    path('logs',views.log_show),
    path('log_data',views.log_data),
    path('analysis',views.analysis),
    path('predict',views.predict),
    path('shaixuan',views.shaixuan),
    path('update_data',views.update_data),
    path('see/<crop_id>', views.see),
    path('zzzn',views.zzzn),
    path('chat',views.chat),
    path('add_msg',views.add_msg),
    path('recommend',views.recommend),
    path('chat2',views.chat2),
    path('tuijian',views.tuijian)
]
