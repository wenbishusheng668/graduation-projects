from django.contrib import admin

from .models import  *
from import_export.admin import ImportExportActionModelAdmin
@admin.register(Info)
class InfoAdmin(ImportExportActionModelAdmin):
    # 设置模型字段，用于Admin后台数据的表头设置
    list_display = ['id', 'name','result','status','owner','create_time']
    # 设置可搜索的字段并在Admin后台数据生成搜索框，如有外键应使用双下划线连接两个模型的字段
    search_fields = ['name']
    # 设置排序方式
    ordering = ['-id']
    list_display_links = ['name', ]



@admin.register(SysLog)
class SysLogAdmin(ImportExportActionModelAdmin):
    # 设置模型字段，用于Admin后台数据的表头设置
    list_display = ['id', 'account','msg','type','browser']
    # 设置可搜索的字段并在Admin后台数据生成搜索框，如有外键应使用双下划线连接两个模型的字段
    search_fields = ['account']
    # 设置排序方式
    ordering = ['-id']
    list_display_links = ['account', ]


@admin.register(CropCategory)
class CropCategoryAdmin(admin.ModelAdmin):
    list_display = ('name','create_time')
    search_fields = ('name',)

@admin.register(CropVariety)
class CropVarietyAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'growth_period', 'yield_info')
    list_filter = ('category',)
    search_fields = ('name', 'category__name')

@admin.register(MediaResource)
class MediaResourceAdmin(admin.ModelAdmin):
    list_display = ('crop_variety', 'media_type', 'url')
    list_filter = ('media_type',)
    search_fields = ('crop_variety__name',)

@admin.register(PlantingGuide)
class PlantingGuideAdmin(admin.ModelAdmin):
    list_display = ('crop_variety','fertilization_instructions','pest_control_instructions')
    search_fields = ('crop_variety__name',)