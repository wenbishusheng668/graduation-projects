# -*- coding: utf-8 -*-
import contextlib
import json
import os
import pathlib
import time
import typing
from datetime import datetime
from itertools import chain

import requests
from fake_useragent import UserAgent
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def current_time():
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")  # 返回当前的时间，格式为 "年-月-日 时:分:秒 时区偏移量"，时区为系统当前时区


def current_date():
    return datetime.now().astimezone().strftime("%Y-%m-%d")  # 返回当前的日期，格式为 "年-月-日"，时区为系统当前时区


def ensure_dir(file):
    directory = os.path.abspath(os.path.dirname(file))  # 获取文件的绝对目录路径
    if not os.path.exists(directory):  # 如果目录不存在，则创建该目录
        os.makedirs(directory)


def write_text_file(full_path: str, content: str) -> None:
    ensure_dir(full_path)  # 确保目录存在
    with open(full_path, "w", encoding="utf-8") as fd:  # 以写入模式打开文件，指定编码为 utf-8
        fd.write(content)  # 将内容写入文件

# 要请求的URL
url = "https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot"
# 请求头，设置随机
# headers = {"User-Agent": UserAgent().random}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0"
}
# 重试设置，总共重试 3 次，退避因子为 1，对 400 到 599 之间的状态码进行重试
retries = Retry(total=3, backoff_factor=1, status_forcelist=[k for k in range(400, 600)])


@contextlib.contextmanager
def request_session():
    s = requests.session()  # 创建一个 requests 会话对象
    try:
        s.headers.update(headers)  # 更新会话的请求头
        # 为 HTTP 和 HTTPS 请求设置适配器，配置重试策略
        s.mount("http://", HTTPAdapter(max_retries=retries))
        s.mount("https://", HTTPAdapter(max_retries=retries))
        yield s  # 将会话对象传递给 with 语句块使用
    finally:
        s.close()  # 关闭会话


class WebSite36Kr:
    @staticmethod
    def get_raw() -> dict:
        ret = {}  # 初始化返回结果字典
        # 构造请求的负载数据，包含合作伙伴 ID、参数和时间戳
        payload = {"partner_id": "wap", "param": {"siteId": 1, "platformId": 2}, "timestamp": int(time.time()), }
        with request_session() as s:
            resp = s.post(url, json=payload)
            ret = resp.json()  # 将响应内容解析为 JSON 格式并赋值给 ret
        return ret

    @staticmethod
    def clean_raw(raw_data: dict) -> typing.List[typing.Dict[str, typing.Any]]:
        ret: typing.List[typing.Dict[str, typing.Any]] = []  # 初始化返回的清洗后数据列表
        for item in raw_data["data"]["hotRankList"]:  # 遍历原始数据中热门排名列表的每个项目
            ret.append(
                {"title": item["templateMaterial"]["widgetTitle"], "url": f"https://36kr.com/p/{item['itemId']}", })
        return ret

    @staticmethod
    def read_already_download(full_path: str, ) -> typing.List[typing.Dict[str, typing.Any]]:
        content: typing.List[typing.Dict[str, typing.Any]] = []  # 初始化内容列表
        if pathlib.Path(full_path).exists():  # 如果文件存在
            with open(full_path,"r", encoding='utf-8') as fd:  # 以读取模式打开文件，指定编码为 utf-8
                content = json.loads(fd.read())  # 将文件内容解析为 JSON 格式并赋值给 content
        return content

    @staticmethod
    def create_raw(full_path: str, raw: str) -> None:
        write_text_file(full_path, raw)  # 将原始数据写入文件

    @staticmethod
    def merge_data(cur: typing.List[typing.Dict[str, typing.Any]],
                   another: typing.List[typing.Dict[str, typing.Any]], ):
        merged_dict: typing.Dict[str, typing.Any] = {}  # 初始化合并后的字典
        for item in chain(cur, another):  # 遍历当前数据列表和另一个数据列表的所有项目
            merged_dict[item["url"]] = item["title"]  # 将项目的 URL 作为键，标题作为值存入合并后的字典

        return [{"url": k, "title": v} for k, v in merged_dict.items()]

    def run(self):
        dir_name = "36kr"  # 定义目录名称

        raw_data = self.get_raw()  # 获取原始数据
        cleaned_data = self.clean_raw(raw_data)  # 清洗原始数据

        cur_date = current_date()  # 获取当前日期
        # 写入原始数据
        raw_path = f"./data/{dir_name}/{cur_date}.json"
        already_download_data = self.read_already_download(raw_path)  # 读取已下载的数据
        merged_data = self.merge_data(cleaned_data, already_download_data)  # 合并当前数据和已下载的数据

        self.create_raw(raw_path, json.dumps(merged_data, ensure_ascii=False))  # 将合并后的数据写入文件


if __name__ == "__main__":
    website_36kr_obj = WebSite36Kr()  # 创建WebSite36Kr类的实例
    website_36kr_obj.run()  # 运行
