# -*- coding: utf-8 -*-
import contextlib
import json
import os
import pathlib
import typing
from datetime import datetime
from itertools import chain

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
    ensure_dir(full_path)  # 确保目录存在
    with open(full_path, "w", encoding="utf-8") as fd:  # 指定编码为 utf-8
        fd.write(content)

# 稀土掘金热点文章的 API 地址
url = "https://api.juejin.cn/content_api/v1/content/article_rank?category_id=1&type=hot"
# 随机生成
# headers = {"User-Agent": UserAgent().random}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0"
}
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

# 稀土掘金数据处理类
class WebSiteJueJin:
    # 获取原始数据
    @staticmethod
    def get_raw() -> dict:
        ret = {}
        with request_session() as s:
            resp = s.get(url)
            ret = resp.json()
        return ret
# 清洗原始数据，提取标题和链接
    @staticmethod
    def clean_raw(raw_data: dict) -> typing.List[typing.Dict[str, typing.Any]]:
        ret: typing.List[typing.Dict[str, typing.Any]] = []
        for item in raw_data["data"]:
            ret.append(
                {"title": item["content"]["title"], "url": f"https://juejin.cn/post/{item['content']['content_id']}", })
        return ret
# 读取已下载的文件
    @staticmethod
    def read_already_download(full_path: str, ) -> typing.List[typing.Dict[str, typing.Any]]:
        content: typing.List[typing.Dict[str, typing.Any]] = []
        if pathlib.Path(full_path).exists():
            with open(full_path, "r", encoding="utf-8") as fd:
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
# 主运行逻辑
    def run(self):
        dir_name = "juejin"

        raw_data = self.get_raw()
        cleaned_data = self.clean_raw(raw_data)

        cur_date = current_date()
        # 写入原始数据
        raw_path = f"./data/{dir_name}/{cur_date}.json"
        already_download_data = self.read_already_download(raw_path)
        merged_data = self.merge_data(cleaned_data, already_download_data)

        self.create_raw(raw_path, json.dumps(merged_data, ensure_ascii=False))


if __name__ == "__main__":
    juejin_obj = WebSiteJueJin()
    juejin_obj.run()
