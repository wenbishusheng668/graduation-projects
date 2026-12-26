from django.contrib import admin
from django.urls import path,include
from myApp import views
urlpatterns = [
    path("home/",views.home,name='home'),
    path("carDetail/<int:c_id>", views.carDetail, name='carDetail'),
    path("carTui/", views.carTui, name='carTui'),
    path("modelChar/", views.modelChar, name='modelChar'),
    path("typeChar/", views.typeChar, name='typeChar'),
    path("quickChar/", views.quickChar, name='quickChar'),
    path("speedChar/", views.speedChar, name='speedChar'),
    path("autoPlay/", views.autoPlay, name='autoPlay'),
    path("fuelChar/", views.fuelChar, name='fuelChar'),
    path("carNameCloud/", views.carNameCloud, name='carNameCloud'),
    path("carTagsCloud/", views.carTagsCloud, name='carTagsCloud'),
    path("priceChar/", views.priceChar, name='priceChar'),
    path("login/", views.login, name='login'),
    path("logOut/", views.logOut, name='logOut'),
    path("register/", views.register, name='register'),
]
