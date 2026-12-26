import time

from django.contrib.auth import authenticate, login,logout
from django.shortcuts import render

from .models import User
from django.http import JsonResponse, HttpResponseRedirect
from django.core.paginator import Paginator

from utils.common import login_request
from utils import common


def verif_has_username(id, name):
    # 判断是否用重复的用户名
    user = User.objects.exclude(id=id).filter(username=name)
    return True if len(user) > 0 else False


def register(request):
    """
    注册账号
    :return:
    """
    username = request.POST.get('username')
    sign = verif_has_username(None, username)
    password = request.POST.get('password')
    phone = request.POST.get('phone')
    email = request.POST.get('email', 'example@example.org')
    role = request.POST.get('role', '用户')
    zzqy = request.POST.get('zzqy')
    zzgm = request.POST.get('zzgm')
    zzjy = request.POST.get('zzjy')
    if sign:
        return JsonResponse({"statusCode": '500', "msg": "用户名重复！"})
    response_data = {
        "statusCode": '200',
        "msg": "用户" + request.POST["username"] + "新增成功！",
    }
    if password == "" or username == "":
        response_data["statusCode"] = '403'
        response_data["msg"] = "用户名或密码为空，注册失败！"
    # 新增用户
    if role == 1:
        is_superuser = 't'
    else:
        is_superuser= 'f'
    try:
        User.objects.create_user(
            username=username,
            password=password,
            is_superuser=is_superuser,
            is_active='t',
            area=zzqy,
            scale=zzgm,
            description=zzjy,
            email=email,
            phone=phone
        )
        common.create_log(request, '新增', '创建用户', username, 1)
    except Exception as e:
        print(e)
        common.create_log(request, '新增', '创建用户失败', '', 0)
        response_data["statusCode"] = '500'
        response_data["msg"] = "用户新增失败"
    return JsonResponse(response_data)


@login_request
def password(request):
    return render(request, 'modify_password.html', locals())


def get_user(request):
    """
    获取用户列表信息 | 模糊查询
    :param request:
    :return:
    """
    page = request.GET.get("page", '')
    keyword = request.GET.get("name", '')
    limit = request.GET.get("limit", '')

    response_data = {}
    response_data['code'] = 0
    response_data['msg'] = ''
    data = []
    if keyword is None:
        results_obj = User.objects.all()
    else:
        results_obj = User.objects.filter(username__contains=keyword).all()
    paginator = Paginator(results_obj, limit)
    results = paginator.page(page)
    if results:
        for result in results:
            record = {
                "id": result.id,
                "name": result.username,
                "password": result.password,
                "email": result.email,
                "phone": result.phone,
                "role": "管理员" if result.is_superuser else "普通用户",
                'create_time': result.date_joined.strftime('%Y-%m-%d %H:%m:%S'),
                "desc": result.description,
            }
            data.append(record)
        response_data['count'] = len(results_obj)
        response_data['data'] = data

    return JsonResponse(response_data)


@login_request
def user(request):
    """
    跳转用户页面
    """
    return render(request, 'user.html', locals())


def login_check(request):
    """
    登录校验
    """
    response_data = {}
    username = request.POST.get('username')
    password = request.POST.get('password')
    if len(username) == 11:
        user_obj  = User.objects.filter(phone=username).first()
        if user_obj:
            username = user_obj.username
        else:
            return JsonResponse({'msg': '手机号不存在！', 'statusCode': '500'}, status=401)
    elif "@" in username:
        user_obj = User.objects.filter(email=username).first()
        if user_obj:
            username = user_obj.username
        else:
            return JsonResponse({'msg': '邮箱不存在！', 'statusCode': '500'}, status=401)
    user_obj = authenticate(username=username, password=password)
    if user_obj:
        # 将用户名存入session中
        response_data['msg'] = '登录成功'
        response_data['statusCode'] = '200'


        login(request, user_obj)
        common.create_log(request, '登录', '登录系统', '', 1)
        return JsonResponse(response_data, status=201)
    else:
        common.create_log(request, '登录', '登录系统', username, 0)
        return JsonResponse({'msg': '用户名或者密码不正确', 'statusCode': '500'}, status=401)


def edit_user(request):
    """
    修改用户
    """
    response_data = {}
    user_id = request.POST.get('id')
    username = request.POST.get('username', '')
    phone = request.POST.get('phone', '')
    email = request.POST.get('email', '')
    description = request.POST.get('desc', '')
    role = request.POST.get('role', '')
    if role == '1':
        User.objects.filter(id=user_id).update(
            username=username,
            email=email,
            is_superuser='t',
            description=description,
            phone=phone)
    elif role == '2':
        User.objects.filter(id=user_id).update(
            username=username,
            email=email,
            is_superuser='f',
            description=description,
            phone=phone)
    else:
        User.objects.filter(id=user_id).update(
            username=username,
            email=email,
            description=description,
            phone=phone)
    response_data['msg'] = '编辑成功！'
    response_data['error'] = 0
    common.create_log(request, '修改', '修改用户', username, 1)
    return JsonResponse(response_data, status=201)


def del_user(request):
    """
    删除用户
    """
    user_id = request.POST.get('id')
    result = User.objects.filter(id=user_id).first()
    try:
        if not result:
            response_data = {'error': '删除失败！', 'message': '找不到id为%s' % user_id}
            return JsonResponse(response_data, status=403)
        common.create_log(request, '删除', '删除用户', result.username, 1)

        result.delete()
        response_data = {'message': '删除成功！'}
        return JsonResponse(response_data, status=201)
    except Exception as e:
        common.create_log(request, '删除', '删除用户', result.username, 0)

        response_data = {'message': '删除失败！'}
        return JsonResponse(response_data, status=403)


def change_password(request):
    """
    修改密码
    """

    current_user = request.user
    if current_user.password == request.POST.get('password3'):
        # 修改的密码与原密码重复不予修改
        return JsonResponse({"msg": "修改密码与原密码重复"}), 406
    else:
        # 不重复，予以修改
        current_user.set_password(request.POST.get('password3'))
        current_user.save()
        # 清除session回到login界面
        logout(request)
        return JsonResponse({"msg": "success"})
