from django.contrib import admin
from .models import User
from import_export.admin import ImportExportActionModelAdmin
@admin.register(User)
class FruitAdmin(ImportExportActionModelAdmin):
    # 设置模型字段，用于Admin后台数据的表头设置
    list_display = ['id', 'username','phone','email','description']
    # 设置可搜索的字段并在Admin后台数据生成搜索框，如有外键应使用双下划线连接两个模型的字段
    search_fields = ['username']
    # 设置排序方式
    ordering = ['-id']
    list_display_links = ['username', ]


admin.site.site_header = '后台管理系统'
admin.site.site_title = '后台管理系统'
admin.site.index_title = '4'