from django.db import models

from django.db import models
from user.models import User


# 教学资源模型
class TeachingResource(models.Model):
    """
    教学资源模型。
    """
    title = models.CharField(max_length=255, verbose_name="标题")
    file = models.FileField(upload_to='resources/', verbose_name="文件")
    description = models.TextField(verbose_name="描述")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="上传时间")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "教学资源"
        verbose_name_plural = "教学资源管理"


# 案例分析模型
class CaseAnalysis(models.Model):
    """
    案例分析模型。
    """
    title = models.CharField(max_length=255, verbose_name="标题")
    content = models.TextField(verbose_name="内容")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "案例分析"
        verbose_name_plural = "案例分析管理"


# 在线学习视频模型
class OnlineLearningVideo(models.Model):
    """
    在线学习视频模型。
    """
    title = models.CharField(max_length=255, verbose_name="标题")
    video = models.FileField(upload_to='videos/', verbose_name="视频文件")
    description = models.TextField(verbose_name="描述")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="上传时间")
    videonumber=models.IntegerField(verbose_name="视频编号",default=1)
    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "在线学习视频"
        verbose_name_plural = "在线学习管理"


class DownloadData(models.Model):
    teaching_resource = models.ForeignKey(OnlineLearningVideo, verbose_name="关联资源", on_delete=models.CASCADE)
    user = models.ForeignKey(User, verbose_name="下载用户", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="上传时间")

    def __str__(self):
        return self.user.username

    class Meta:
        verbose_name = "教学资源下载"
        verbose_name_plural = "教学资源下载"


# 视频收藏模型
class VideoCollection(models.Model):
    """
    学生收藏的视频模型。
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="学生")
    video = models.ForeignKey(OnlineLearningVideo, on_delete=models.CASCADE, verbose_name="视频")
    collected_at = models.DateTimeField(auto_now_add=True, verbose_name="收藏时间")

    def __str__(self):
        return f"{self.user.username} 收藏了 {self.video.title}"

    class Meta:
        verbose_name = "视频收藏"
        verbose_name_plural = "视频收藏管理"


# 互动交流模型（类似于论坛）
class InteractionPost(models.Model):
    """
    互动交流帖子模型。
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="学生")
    title = models.CharField(max_length=255, verbose_name="标题")
    content = models.TextField(verbose_name="内容")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="发布时间")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "互动交流帖子"
        verbose_name_plural = "互动交流管理"


# 互动交流评论模型
class InteractionComment(models.Model):
    """
    互动交流评论模型。
    """
    interaction_post = models.ForeignKey(InteractionPost, on_delete=models.CASCADE, verbose_name="帖子")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="学生")
    content = models.TextField(verbose_name="评论内容")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="评论时间")

    def __str__(self):
        return f"评论: {self.content[:20]}..."

    class Meta:
        verbose_name = "互动交流评论"
        verbose_name_plural = "互动交流评论管理"


# 试题库模型
class Question(models.Model):
    """
    试题库模型。
    """
    QUESTION_TYPES = [
        ('single_choice', '单选题'),
        ('algorithm', '算法题')
    ]
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, verbose_name="题目类型")
    content = models.TextField(verbose_name="题目内容")
    options = models.TextField(null=True, blank=True, verbose_name="选项（仅适用于单选题）")
    answer = models.CharField(max_length=255, verbose_name="答案")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    def __str__(self):
        return f"{self.question_type}: {self.content[:50]}..."

    class Meta:
        verbose_name = "试题"
        verbose_name_plural = "试题库管理"


# 随机组卷模型
class RandomExam(models.Model):
    """
    随机组卷模型。
    """
    title = models.CharField(max_length=255, verbose_name="试卷标题")
    questions = models.ManyToManyField(Question, verbose_name="题目")
    owner = models.ForeignKey(User, verbose_name="出卷人", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "随机试卷"
        verbose_name_plural = "随机组卷管理"


class QuestionResult(models.Model):
    exam = models.ForeignKey(RandomExam, on_delete=models.CASCADE, verbose_name="试卷")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="学生")
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    status = models.BooleanField(default=False,verbose_name='是否评分')
    answer = models.TextField(verbose_name="学生作答结果", default='')
    score = models.IntegerField(verbose_name="分数", default=0)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    def __str__(self):
        return self.exam.title

    class Meta:
        verbose_name = "学生作答题目答案"
        verbose_name_plural = "学生作答题目答案"


# 在线练习结果模型
class ExamResult(models.Model):
    """
    在线练习结果模型。
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="学生")
    exam = models.ForeignKey(RandomExam, on_delete=models.CASCADE, verbose_name="试卷")
    score = models.FloatField(default=0, verbose_name="得分")
    status = models.CharField(verbose_name="状态", default='', max_length=100)
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name="提交时间")

    def __str__(self):
        return f"{self.user.username} 的考试结果：{self.score} 分"

    class Meta:
        verbose_name = "考试结果"
        verbose_name_plural = "在线练习结果管理"


# 算法库模型
class AlgorithmLibrary(models.Model):
    """
    算法库模型。
    """
    ALGORITHM_TYPES = [
        ('graphical', '图形化动态展示'),
        ('textual', '文字说明+图片展示')
    ]
    title = models.CharField(max_length=255, verbose_name="算法名称")
    algorithm_type = models.CharField(max_length=20, choices=ALGORITHM_TYPES, verbose_name="展示类型")
    description = models.TextField(verbose_name="算法描述")
    image = models.ImageField(upload_to='algorithms/', null=True, blank=True, verbose_name="图片（可选）")
    graphical_representation = models.FileField(upload_to='algorithms/graphical/', null=True, blank=True,
                                                verbose_name="图形化展示文件（可选）")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "算法"
        verbose_name_plural = "算法库管理"
class MuLu(models.Model):
    muluname = models.CharField(max_length=255, verbose_name="目录名")
    mulunumber=models.IntegerField(verbose_name="目录编号")
    video=models.ForeignKey(OnlineLearningVideo,on_delete=models.CASCADE, verbose_name="视频",default=None)

