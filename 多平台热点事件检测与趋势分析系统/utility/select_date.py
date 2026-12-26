import os
import json
from datetime import datetime

# 查找指定目录下的所有JSON文件
def find_json_files(directory):
    json_files = []
    for root, _, files in os.walk(directory):  # 遍历目录树
        for file in files:
            if file.endswith('.json'):  # 判断文件是否以.json结尾
                json_files.append(os.path.join(root, file))  # 将文件的完整路径添加到列表中
    return json_files
# 根据日期范围过滤JSON文件中的数据
def filter_data_by_date(json_files, start_date, end_date):
    filtered_data = []
    for json_file in json_files:
        with open(json_file, 'r', encoding='utf-8') as f:  # 以只读模式打开JSON文件，使用utf-8编码
            data = json.load(f)
            for item in data:
                time_info = item.get('time_info')
                try:
                    time_info_date = datetime.strptime(time_info, '%Y-%m-%d').date()  # 将时间信息字符串解析为日期对象
                    if start_date <= time_info_date <= end_date:  # 判断日期是否在指定范围内
                        filtered_data.append({
                            'time_info': time_info,
                            'url': item.get('url'),
                            'title': item.get('title'),
                            'text': item.get('text')
                        })
                except (ValueError, TypeError):
                    # 如果解析失败，跳过该条数据
                    continue
    return filtered_data