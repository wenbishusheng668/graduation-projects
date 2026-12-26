from django.contrib import admin

from .models import  *
from import_export.admin import ImportExportActionModelAdmin
from django.contrib import admin
from .models import *


# 教学资源管理
@admin.register(TeachingResource)
class TeachingResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')
    search_fields = ('title',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

# 案例分析管理
@admin.register(CaseAnalysis)
class CaseAnalysisAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')
    search_fields = ('title',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

# 案例分析管理
@admin.register(QuestionResult)
class QuestionResultAdmin(admin.ModelAdmin):
    list_display = ('exam','user','question','score','answer', 'created_at')
    search_fields = ('answer',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
# 案例分析管理
@admin.register(DownloadData)
class DownloadDataAdmin(admin.ModelAdmin):
    list_display = ('user', 'teaching_resource','created_at')
    search_fields = ('teaching_resource',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
# 在线学习视频管理
@admin.register(OnlineLearningVideo)
class OnlineLearningVideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')
    search_fields = ('title',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

# 视频收藏管理
@admin.register(VideoCollection)
class VideoCollectionAdmin(admin.ModelAdmin):
    list_display = ('user', 'video', 'collected_at')
    list_filter = ('user',)
    ordering = ('-collected_at',)
    readonly_fields = ('collected_at',)

# 互动交流帖子管理
@admin.register(InteractionPost)
class InteractionPostAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'created_at')
    list_filter = ('user',)
    search_fields = ('title',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

# 互动交流评论管理
@admin.register(InteractionComment)
class InteractionCommentAdmin(admin.ModelAdmin):
    list_display = ('interaction_post', 'user', 'created_at')
    list_filter = ('user',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

# 试题库管理
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('question_type', 'content', 'created_at')
    list_filter = ('question_type',)
    search_fields = ('content',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

# 随机组卷管理
@admin.register(RandomExam)
class RandomExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')
    search_fields = ('title',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

# 在线练习结果管理
@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ('user', 'exam', 'score', 'submitted_at')
    list_filter = ('user',)
    ordering = ('-submitted_at',)
    readonly_fields = ('submitted_at',)

# 算法库管理
@admin.register(AlgorithmLibrary)
class AlgorithmLibraryAdmin(admin.ModelAdmin):
    list_display = ('title', 'algorithm_type', 'created_at')
    list_filter = ('algorithm_type',)
    search_fields = ('title',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)