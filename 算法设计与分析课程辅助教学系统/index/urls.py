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
    path('video',views.video),
    path('sc', views.sc),
    path('my_sc', views.my_sc),
    path('shijuan',views.shijuan),
    path('to_test_paper/<exam_id>',views.to_test_paper),
    path('inference',views.inference),
    path('msg',views.msg),
    path('add_msg', views.add_msg),
    path('add_reply_msg', views.add_reply_msg),
    path('alfx',views.alfx),
    path('sfxx',views.sfxx),
    path('to_sf/<sf_id>',views.to_sf),
    path('download/<video_id>',views.download),
    path('gen',views.gen),
    path('generate_exam',views.generate_exam),
]
