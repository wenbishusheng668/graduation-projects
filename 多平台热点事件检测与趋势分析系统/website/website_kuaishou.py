# -*- coding: utf-8 -*-
import contextlib
import json
import os
import pathlib
import re
import typing
from datetime import datetime
from itertools import chain
import time  # 在文件顶部导入 time 模块
import requests
from fake_useragent import UserAgent
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 获取当前时间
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
    ensure_dir(full_path)
    with open(full_path, "w", encoding="utf-8") as fd:
        fd.write(content)

# 快手首页的URL
url = "https://www.kuaishou.com/?isHome=1"
# 随机生成# 强制使用桌面端 User-Agent
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0"
}
# headers = {"User-Agent": UserAgent().random}

# 设置请求重试策略
retries = Retry(total=3, backoff_factor=1, status_forcelist=[k for k in range(400, 600)])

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

# 快手数据处理类
class WebSiteKuaiShou:
    @staticmethod
    def get_raw() -> dict:
        ret = {}
        with request_session() as s:
            resp = s.get(url,timeout=10)
            content = resp.text
            # 使用正则表达式提取页面中的数据
            regex = r"window.__APOLLO_STATE__=(.*);\(function\(\)"
            result = re.search(regex, content, re.DOTALL)
            if result:
                ret = json.loads(result.group(1))["defaultClient"]
        return ret
    # 清洗原始数据，提取标题和链接
    @staticmethod
    def clean_raw(raw_data: dict) -> typing.List[typing.Dict[str, typing.Any]]:
        ret: typing.List[typing.Dict[str, typing.Any]] = []
        for item in raw_data['$ROOT_QUERY.visionHotRank({"page":"home"})']["items"]:
            image = raw_data[item["id"]]["poster"]
            _id = re.search(r"clientCacheKey=([A-Za-z0-9]+)", image).group(1)
            ret.append({"title": raw_data[item["id"]]["name"], "url": f"https://www.kuaishou.com/short-video/{_id}", })
        return ret
    # 读取已下载的数据
    @staticmethod
    def read_already_download(full_path: str, ) -> typing.List[typing.Dict[str, typing.Any]]:
        content: typing.List[typing.Dict[str, typing.Any]] = []
        if pathlib.Path(full_path).exists():
            with open(full_path , "r", encoding="utf-8") as fd:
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

    # def run(self):
    #     dir_name = "kuaishou"
    #     while True:  # 开始无限循环
    #         try:
    #             raw_data = self.get_raw()
    #             if not raw_data:  # 如果 raw_data 为空
    #                 print("未获取到数据，跳过本次处理...")
    #                 time.sleep(1)  # 每次处理完成后等待60秒再继续下一次请求
    #                 continue  # 跳过当前循环，进入下一次循环
    #             print("获取到数据")
    #             cleaned_data = self.clean_raw(raw_data)
    #
    #             cur_date = current_date()
    #             # 写入原始数据
    #             raw_path = f"./data/{dir_name}/{cur_date}.json"
    #             already_download_data = self.read_already_download(raw_path)
    #             merged_data = self.merge_data(cleaned_data, already_download_data)
    #
    #             self.create_raw(raw_path, json.dumps(merged_data, ensure_ascii=False))
    #
    #             time.sleep(1)  # 每次处理完成后等待60秒再继续下一次请求
    #
    #         except Exception as e:
    #             print(f"发生异常：{e}")
    #             time.sleep(1)  # 如果出现异常，等待一段时间后继续循环
    def run(self):
        dir_name = "kuaishou"

        raw_data = self.get_raw()
        cleaned_data = self.clean_raw(raw_data)

        cur_date = current_date()
        # 写入原始数据
        raw_path = f"./data/{dir_name}/{cur_date}.json"
        already_download_data = self.read_already_download(raw_path)
        merged_data = self.merge_data(cleaned_data, already_download_data)

        self.create_raw(raw_path, json.dumps(merged_data, ensure_ascii=False))


if __name__ == "__main__":
    kuaishou_obj = WebSiteKuaiShou()
    kuaishou_obj.run()
