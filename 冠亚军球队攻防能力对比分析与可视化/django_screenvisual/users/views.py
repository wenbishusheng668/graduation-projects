from django.contrib.auth import authenticate
from django.contrib.auth.hashers import check_password, make_password
from django.shortcuts import render
from rest_framework import generics, permissions, status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from users.models import User
from users.serializer import UserSerializer


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    # permission_classes = (permissions.IsAuthenticatedOrReadOnly, )
    def create(self, request, *args, **kwargs):
        # 检查用户名是否已存在
        username = request.data.get('name')
        password = request.data.get('password')
        if User.objects.filter(name=username).exists():
            # 如果用户名已存在，返回 400 错误和自定义消息
            return Response({'username': ''}, status=status.HTTP_400_BAD_REQUEST)
        # 如果用户名不存在，正常创建用户
        hashed_password = make_password(password)
        request.data['password'] = hashed_password

        response = super().create(request, *args, **kwargs)
        response.data['msg'] = '注册成功'  # 通过response.data 添加额外信息
        return response


class LoginView(generics.CreateAPIView):
    serializer_class = UserSerializer

    # permission_classes = (IsAuthenticated,)
    def post(self, request, *args, **kwargs):
        # 从前端获取字段（假设字段名为 name 和 password）
        username = request.data.get('name')
        password = request.data.get('password')
        # print(f"🔍 前端传来的用户名: {username}")
        #
        # # ✅ 打印数据库里的所有用户
        # all_users = User.objects.all()
        # print("📌 数据库中的用户列表:", [user.name for user in all_users])
        try:
            # 手动查询用户
            user = User.objects.get(name=username)
        except User.DoesNotExist:
            return Response({'msg': '用户不存在'}, status=status.HTTP_400_BAD_REQUEST)
        # 手动验证密码（需确保密码存储时已哈希）
        if check_password(password, user.password):
            # 生成 Token（需要用户模型有主键 id）
            refresh = RefreshToken.for_user(user)
            return Response({
                'msg': '登录成功',
                'refresh': str(refresh),
                'access': str(refresh.access_token),  # 必须返回 access token
            }, status=status.HTTP_200_OK)
        else:
            return Response({'msg': '密码错误'}, status=status.HTTP_400_BAD_REQUEST)
