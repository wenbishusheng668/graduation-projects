# -*- coding: utf-8 -*-
import contextlib
import json
import os
import pathlib
import re
import typing
from datetime import datetime
from itertools import chain

import requests
from fake_useragent import UserAgent
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 获取当前时间（带时区）
def current_time():
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")

# 获取当前日期
def current_date():
    return datetime.now().astimezone().strftime("%Y-%m-%d")

# 确保文件所在的目录存在
def ensure_dir(file):
    directory = os.path.abspath(os.path.dirname(file))
    if not os.path.exists(directory):
        os.makedirs(directory)

# 将内容写入文本文件
def write_text_file(full_path: str, content: str) -> None:
    ensure_dir(full_path)  # 确保目录存在
    with open(full_path, "w",  encoding="utf-8") as fd:  # 默认编码为系统默认编码
        fd.write(content)

# 抖音热点数据的 API 地址
url = "https://www.douyin.com/aweme/v1/web/hot/search/list/?device_platform=webapp&aid=6383&channel=channel_pc_web&detail_list=1&round_trip_time=50"
cookie_url = "https://www.douyin.com/passport/general/login_guiding_strategy/?aid=6383"  # 获取 Cookie 的 URL
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0"
}
# headers = {"User-Agent": UserAgent().random}  # 随机生成

retries = Retry(total=3, backoff_factor=1, status_forcelist=[k for k in range(400, 600)])  # 设置请求重试策略

# 创建一个带有重试机制的请求会话
@contextlib.contextmanager
def request_session():
    s = requests.session()
    try:
        s.headers.update(headers)
        s.mount("http://", HTTPAdapter(max_retries=retries))
        s.mount("https://", HTTPAdapter(max_retries=retries))
        yield s
    finally:
        s.close()


class WebSiteDouYin:  # 抖音数据处理类
    # 获取原始数据
    @staticmethod
    def get_raw(cookie: str) -> dict:
        ret = {}
        with request_session() as s:
            s.headers.update({"Cookie": f"passport_csrf_token={cookie}"})  # 更新 Cookie
            resp = s.get(url)
            ret = resp.json()  # 解析JSON数据
        return ret
# 获取 Cookie
    @staticmethod
    def get_cookie() -> str:
        cookie_data = ""
        with request_session() as s:
            resp = s.get(cookie_url)
            regex = re.compile(r"passport_csrf_token=(.*?); Path=/;")
            result = re.match(regex, resp.headers["Set-Cookie"])
            if result:
                cookie_data = result.group(1)  # 获取值
            return cookie_data
        return cookie_data
    # 清洗原始数据，提取标题和链接
    @staticmethod
    def clean_raw(raw_data: dict) -> typing.List[typing.Dict[str, typing.Any]]:
        ret: typing.List[typing.Dict[str, typing.Any]] = []
        for item in raw_data["data"]["word_list"]:
            ret.append({"title": item["word"], "url": f"https://www.douyin.com/hot/{item['sentence_id']}", })
        return ret
    # 读取已下载的数据
    @staticmethod
    def read_already_download(full_path: str, ) -> typing.List[typing.Dict[str, typing.Any]]:
        content: typing.List[typing.Dict[str, typing.Any]] = []
        if pathlib.Path(full_path).exists():
            with open(full_path, "r", encoding="utf-8") as fd:  # 指定编码为 utf-8
                content = json.loads(fd.read())
        return content
# 创建原始数据文件
    @staticmethod
    def create_raw(full_path: str, raw: str) -> None:
        write_text_file(full_path, raw)
# 合并数据，去重
    @staticmethod
    def merge_data(cur: typing.List[typing.Dict[str, typing.Any]],
            another: typing.List[typing.Dict[str, typing.Any]], ):
        merged_dict: typing.Dict[str, typing.Any] = {}
        for item in chain(cur, another):
            merged_dict[item["url"]] = item["title"]

        return [{"url": k, "title": v} for k, v in merged_dict.items()]

    def run(self):
        dir_name = "douyin"
        cookie_data = self.get_cookie()  # 获取cookie

        raw_data = self.get_raw(cookie_data)  # 获取原始数据
        cleaned_data = self.clean_raw(raw_data)  # 清洗数据

        cur_date = current_date()  # 获取当前日期
        # 写入原始数据
        raw_path = f"./data/{dir_name}/{cur_date}.json"
        already_download_data = self.read_already_download(raw_path)  # 读取已下载的文件
        merged_data = self.merge_data(cleaned_data, already_download_data)  # 合并数据

        self.create_raw(raw_path, json.dumps(merged_data, ensure_ascii=False))  # 创建原始数据文件


if __name__ == "__main__":
    douyin_obj = WebSiteDouYin()  # 创建抖音对象
    douyin_obj.run()  # 运行主逻辑
