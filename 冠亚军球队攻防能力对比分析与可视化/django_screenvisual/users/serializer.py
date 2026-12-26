from django.contrib.auth.hashers import make_password
from rest_framework import serializers
from users.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
        extra_kwargs = {
            # 如果 userId 由后端生成，设为只读
            'userId': {'read_only': True},
            'password': {'write_only': True}
        }
    # def create(self, validated_data):
    #     # 提取明文密码并加密
    #     raw_password = validated_data.pop('password')
    #     validated_data['password'] = make_password(raw_password)
    #
    #     #  创建用户
    #     return User.objects.create(**validated_data)