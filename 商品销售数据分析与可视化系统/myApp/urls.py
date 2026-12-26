from django.urls import path

from myApp import  views

urlpatterns = [
    path("screenData/", views.screenData,name='screenData'),
    path("summary/", views.summary, name='summary'),
    path("curve/", views.curve, name='curve'),
    path("delivery/",views.delivery,name='delivery'),
    path("predictionData/", views.predictionData, name='predictionData'),
    path("login/", views.login, name='login'),
    path("register/", views.register, name='register')
]

