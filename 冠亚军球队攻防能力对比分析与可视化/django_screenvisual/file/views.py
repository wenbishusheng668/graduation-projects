from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework import status
from .models import CSVFile


class CSVUploadView(APIView):
    parser_classes = (MultiPartParser,)

    def post(self, request):
        if 'file' not in request.FILES:
            return Response({'error': '未上传文件'}, status=status.HTTP_400_BAD_REQUEST)

        csv_file = request.FILES['file']
        # 保存文件到数据库
        new_file = CSVFile.objects.create(file=csv_file)

        return Response({
            'message': '文件上传成功',
            'file_id': new_file.id,
            'file_url': new_file.file.url
        }, status=status.HTTP_201_CREATED)
