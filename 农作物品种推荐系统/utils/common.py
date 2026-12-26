import datetime

from django.http import HttpResponseRedirect
from index.models import SysLog

def day_get():
    d = datetime.datetime.now()
    # 通过for 循环得到天数，如果想得到两周的时间，只需要把8改成15就可以了。
    for i in range(1, 8):
        oneday = datetime.timedelta(days=i)
        day = d - oneday
        date_to = datetime.datetime(day.year, day.month, day.day)
        yield str(date_to)[0:10]


def get_recent_seven_day():
    """
    获取最近的七天日期
    @return:
    """
    qq = day_get()
    day_list = []
    for obj in qq:
        day_list.append(obj)
    list_week_day = day_list[::-1]
    return list_week_day


# 登录认证装饰器
def login_request(func):
    def wrapper(request, *args, **kwargs):
        username = request.user
        if username:
            return func(request, *args, **kwargs)
        else:
            # return func(request, *args, **kwargs)
            return HttpResponseRedirect('/')

    return wrapper
def get_client_ip(request):
    """
    获取请求的客户端IP地址
    @param request:
    @return: ip地址
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
def create_log(request, action_type, action_name, action_obj, status,username=None):
    """
    创建日志
    @param request:
    @param action_type:操作类型
    @param action_name:操作名称
    @param action_obj:操作对象
    @return:
    """
    login_ip = get_client_ip(request)
    if username:
        account = username
    else:
        account = request.user.username
    text = account + action_name + '：《' + str(action_obj) + "》"
    bw = 'Chrome'
    os_name = 'Windows 10'
    SysLog.objects.create(account=account, type=action_type, msg=text, ipaddr=login_ip, browser=bw, system=os_name,
                          status=status)