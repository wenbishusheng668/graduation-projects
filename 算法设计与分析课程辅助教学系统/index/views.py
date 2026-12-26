import ast
import datetime
import json
import os
from collections import defaultdict

from django.core.paginator import Paginator
from django.db.models import Count, Prefetch
from django.http import HttpResponseRedirect, HttpResponse, HttpResponseForbidden, JsonResponse, FileResponse
from django.shortcuts import render
from user.models import User
from utils.common import get_recent_seven_day, login_request
from .models import *
from django.forms import model_to_dict

workdir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def login(request):
    """
    跳转登录
    :param request:
    :return:
    """
    return render(request, 'login.html')


def register(request):
    """
    跳转注册
    :param request:
    :return:
    """
    return render(request, 'register.html')


@login_request
def index(request):
    """
    跳转首页
    :param request:
    :return:
    """
    total_user = User.objects.count()

    date = datetime.datetime.today()
    month = date.month
    year = date.year
    day = date.day
    current_day = "{}-{}-{}".format(year, month, day)
    # 获取近七天的操作
    seven_days = get_recent_seven_day()
    seven_data_dict = dict.fromkeys(seven_days, 0)

    seven_count_list = [seven_data_dict[x] for x in seven_days]
    return render(request, 'index.html', locals())


def video(request):
    # 获取目录数据（示例查询）
    mulus = MuLu.objects.prefetch_related('video').order_by('mulunumber')

    # 构造层级数据结构
    mulu_dict = defaultdict(list)
    for mulu in mulus:
        mulu_dict[mulu.muluname].append(mulu.video)

    # 转换为模板需要的结构
    mulu_videos = [
        (mulu_name, sorted(videos, key=lambda v: v.videonumber))
        for mulu_name, videos in sorted(mulu_dict.items(),
                                        key=lambda x: MuLu.objects.filter(muluname=x[0]).first().mulunumber)
    ]


    return render(request, 'video.html', locals())


def to_sf(request, sf_id):
    sf_obj = AlgorithmLibrary.objects.get(id=sf_id)
    if sf_obj.title == '快速排序':
        return render(request, 'paixu1.html')
    elif sf_obj.title == '冒泡排序':
        return render(request, 'paixu2.html')
    elif sf_obj.title == '堆排序':
        return render(request, 'paixu3.html')
    else:
        return render(request,'tongyong.html',locals())


def download(request, video_id):
    card_obj = OnlineLearningVideo.objects.filter(id=video_id).first()
    file_obj = open(os.path.join(workdir,card_obj.video.url[1:]), 'rb')
    response = FileResponse(file_obj)
    response['Content-Type'] = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    response['Content-Disposition'] = 'attachment;filename= ' + os.path.basename(card_obj.video.url)
    DownloadData.objects.create(
        teaching_resource_id=video_id,
        user=request.user
    )
    return response

def sfxx(request):
    results = AlgorithmLibrary.objects.all()
    return render(request, 'introduce.html', locals())


def my_sc(request):
    sc_list = VideoCollection.objects.filter(user=request.user).all()
    return render(request, 'my_sc.html', locals())


def alfx(request):
    cases = CaseAnalysis.objects.all()
    return render(request, 'news.html', locals())


def sc(request):
    video_id = request.POST.get('video_id')
    VideoCollection.objects.create(
        video_id=video_id,
        user=request.user,
    )
    return JsonResponse({'msg': 'ok'})


@login_request
def login_out(request):
    """
    注销登录
    :param request:
    :return:
    """
    return HttpResponseRedirect('/')


@login_request
def personal(request):
    user = request.user
    return render(request, 'personal.html', locals())


def get_data(request):
    """
    获取列表信息 | 模糊查询
    :param request:
    :return:
    """
    keyword = request.GET.get('name')
    page = request.GET.get("page", '')
    limit = request.GET.get("limit", '')
    response_data = {}
    response_data['code'] = 0
    response_data['msg'] = ''
    data = []
    if keyword is None:
        results_obj = ExamResult.objects.filter(user=request.user).all()

    paginator = Paginator(results_obj, limit)
    results = paginator.page(page)
    if results:
        for result in results:
            record = {
                "id": result.id,
                "name": result.user.username,
                "score": result.score,
                "exam": result.exam.title,
                'create_time': result.submitted_at.strftime('%Y-%m-%d %H:%m:%S'),
                "status": result.status,
            }
            data.append(record)
        response_data['count'] = len(results_obj)
        response_data['data'] = data

    return JsonResponse(response_data)
def gen(request):
    return render(request,'gen.html')

@login_request
def data(request):
    """
    跳转页面
    """
    r = RandomExam.objects.all()
    u = User.objects.all()
    for i in r:
        for j in u:
            q = QuestionResult.objects.filter(exam=i,user=j).all()
            score = 0
            for m in q:
                score+=m.score
            a = ExamResult.objects.filter(exam=i,user=j,status='t').first()
            if a:
                a.score = a.score+score
                a.status= 't'
                a.save()
    return render(request, 'data.html', locals())


def edit_data(request):
    """
    修改信息
    """
    response_data = {}
    user_id = request.POST.get('id')
    username = request.POST.get('username')
    phone = request.POST.get('phone')

    response_data['msg'] = 'success'
    return JsonResponse(response_data, status=201)


def del_data(request):
    """
    删除信息
    """
    user_id = request.POST.get('id')

    return JsonResponse({}, status=403)


def save_file(file):
    """
    保存文件
    """
    if file is not None:
        file_dir = os.path.join(workdir, 'static', 'uploadImg')
        if not os.path.exists(file_dir):
            os.mkdir(file_dir)
        file_name = os.path.join(file_dir, file.name)
        with open(file_name, 'wb')as f:
            # chunks()每次读取数据默认 我64k
            for chunk in file.chunks():
                f.write(chunk)
            f.close()
        return file_name
    else:
        return None


def predict(request):
    """
    预测代码
    """
    image = request.FILES.get('image')
    file_name = save_file(image)
    file_path = os.path.join(workdir, 'static', 'uploadImg', image.name)

    return JsonResponse({"error": 403})


def analysis(request):

    return render(request, 'analysis.html', locals())


def log_show(request):
    """
    跳转跳转日志管理页面
    """
    return render(request, 'logs.html', locals())


def log_data(request):
    """
    日志查询、删除
    """

    return JsonResponse()


import random
from django.db.models import Q
from .models import RandomExam, Question


def to_test_paper(request, exam_id):
    random_exam_obj = RandomExam.objects.get(id=exam_id)
    questions = random_exam_obj.questions.all().order_by('id')
    dxt = []
    sft = []
    for i in questions:
        print(i.question_type)
        if i.question_type == 'single_choice':
            dxt.append(i)
        else:
            sft.append(i)
    return render(request, 'timu.html', locals())


def hdjl(request):
    return render(request, 'msg.html', locals())


def add_msg(request):
    content = request.POST.get('content')
    InteractionPost.objects.create(
        user=request.user,
        content=content,
    )
    return JsonResponse({"msg": 'ok'})


def add_reply_msg(request):
    content = request.POST.get('content')
    msg_id = request.POST.get('msg_id')
    InteractionComment.objects.create(
        user=request.user,
        content=content,
        interaction_post_id=msg_id,
    )
    return JsonResponse({"msg": 'ok'})


def msg(request):
    msgs = InteractionPost.objects.all()
    result = []
    for i in msgs:
        r = InteractionComment.objects.filter(interaction_post=i).all()
        reply_data = []
        for j in r:
            data1 = {
                'id': j.id,
                'img': "../static/images/user.png",
                'replyName': i.user.username,
                'beReplyName': j.user.username,
                'content': j.content,
                'time': j.created_at.strftime('%Y-%m-%d %H:%m:%S'),
            }
            reply_data.append(data1)
        data = {
            'id': i.id,
            'img': "../static/images/user.png",
            'replyName': i.user.username,
            'beReplyName': "匿名",
            'content': i.content,
            'time': i.created_at.strftime('%Y-%m-%d %H:%m:%S'),
            'replyBody': reply_data
        }
        result.append(data)
    return render(request, 'msg.html', locals())


def shijuan(request):
    shijuan_querylist = RandomExam.objects.all()
    return render(request, 'test_paper.html', locals())


def inference(request):
    shijuan_id = request.POST.get('shijuan_id')
    ques1 = request.POST.get('question1')
    ques2 = request.POST.get('question2')
    ques3 = request.POST.get('question3')
    ques4 = request.POST.get('question4')
    ques5 = request.POST.get('question5')
    ques6 = request.POST.get('question6')
    ques7 = request.POST.get('question7')
    print(shijuan_id)
    ques = RandomExam.objects.filter(id=shijuan_id).first().questions.all().order_by('id')
    score = 0
    if ques1 == ques[0].answer:
        score += 10
    if ques2 == ques[1].answer:
        score += 10
    if ques3 == ques[2].answer:
        score += 10
    if ques4 == ques[3].answer:
        score += 10
    if ques5 == ques[4].answer:
        score += 10
    QuestionResult.objects.create(
        exam_id=shijuan_id,
        question = ques[5],
        user=request.user,
        answer=ques6
    )
    QuestionResult.objects.create(
        exam_id=shijuan_id,
        question=ques[6],
        user=request.user,
        answer=ques7
    )
    ExamResult.objects.create(
        exam_id=shijuan_id,
        user=request.user,
        score=score,
    )

    return JsonResponse({'msg': score})


def create_random_exam(request,title, question_counts):
    """
    创建随机试卷。

    :param title: 试卷标题
    :param question_counts: 各题型的数量，例如 {'single_choice': 5, 'multiple_choice': 3, 'algorithm': 2}
    :return: 创建的 RandomExam 实例
    """
    # 创建试卷
    exam = RandomExam.objects.create(title=title,owner=request.user)

    # 遍历题型及数量，随机抽取题目
    for question_type, count in question_counts.items():
        # 查询对应题型的所有题目
        questions = list(Question.objects.filter(question_type=question_type))

        if len(questions) < count:
            raise ValueError(f"题库中 {question_type} 类型的题目不足 {count} 道！")

        # 随机抽取指定数量的题目
        selected_questions = random.sample(questions, count)

        # 将题目与试卷关联
        exam.questions.add(*selected_questions)

    return exam


def generate_exam(request):
    """
    视图函数：生成随机试卷。
    """
    if request.method == 'POST':

        # 获取请求参数
        title = json.loads(request.body.decode('utf-8')).get('title')
        question_counts = {
            'single_choice': 5,
            'algorithm': 2,
        }

        # 调用服务函数生成试卷
        exam = create_random_exam(request,title, question_counts)

        # 返回成功响应
        return JsonResponse({'status': 'success', 'exam_id': exam.id})


    return JsonResponse({'status': 'error', 'message': '仅支持 POST 请求'}, status=405)
