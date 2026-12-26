from django.contrib import admin
from myApp.models import *
# Register your models here.

class carInfoManage(admin.ModelAdmin):
    list_display = ["id","carName","detailLink","carTags","totalTags","money","quickly","speed100","OTA","batteryTotal","autoPlay","fuel"]
    list_display_links = ["carName"]
    list_filter = ["totalTags"]
    search_fields = ["carName"]
    list_editable = ["detailLink"]
    readonly_fields = ["id"]
    list_per_page = 15


admin.site.register(carInfo,carInfoManage)



class carDetailManage(admin.ModelAdmin):
    list_display = ["id","carName","fuel","batteryTotal","money","configuration","tags","c_id"]
    list_display_links = ["carName"]
    list_filter = ["tags"]
    search_fields = ["carName"]
    list_editable = ["batteryTotal"]
    readonly_fields = ["id"]
    list_per_page = 15


admin.site.register(carDetail,carDetailManage)



class articleManage(admin.ModelAdmin):
    list_display = ["id","title","content","likeNum","commentsLen","authorName","authorAvatar"]
    list_display_links = ["title"]
    # list_filter = ["tags"]
    search_fields = ["title"]
    list_editable = ["content"]
    readonly_fields = ["id"]
    list_per_page = 15


admin.site.register(Article,articleManage)


class UserManage(admin.ModelAdmin):
    list_display = ["id","username","password","createTime"]
    list_display_links = ["username"]
    # list_filter = ["tags"]
    search_fields = ["username"]
    list_editable = ["password"]
    readonly_fields = ["id"]
    list_per_page = 15
    date_hierarchy = "createTime"


admin.site.register(User,UserManage)


admin.site.site_header = '新能源汽车数据管理'
admin.site.site_title = '新能源汽车数据管理'
