# -*- coding: utf-8 -*-
import contextlib
import hashlib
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
    ensure_dir(full_path)
    with open(full_path, "w", encoding="utf-8") as fd:
        fd.write(content)

# 微信阅读热门文章的 API 地址
url = "https://weread.qq.com/web/bookListInCategory/rising?rank=1"
# 随机生成
# headers = {"User-Agent": UserAgent().random}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0"
}
# 设置请求重试策略
retries = Retry(total=3, backoff_factor=1, status_forcelist=[k for k in range(400, 600)])


def get_weread_id(book_id: str) -> str:
    try:
        # 创建 MD5 哈希对象
        hash_object = hashlib.md5()
        hash_object.update(book_id.encode("utf-8"))
        str_result = hash_object.hexdigest()

        # 取哈希结果的前三个字符作为初始值
        str_sub = str_result[:3]

        # 判断书籍 ID 的类型并进行转换
        fa = []
        if book_id.isdigit():
            # 如果书籍 ID 只包含数字，则将其拆分成长度为 9 的子字符串，并转换为十六进制表示
            chunks = [format(int(book_id[i: i + 9]), "x") for i in range(0, len(book_id), 9)]
            fa = ["3", chunks]
        else:
            # 如果书籍 ID 包含其他字符，则将每个字符的 Unicode 编码转换为十六进制表示
            hex_str = "".join(format(ord(char), "x") for char in book_id)
            fa = ["4", [hex_str]]

        # 将类型添加到初始值中
        str_sub += fa[0]

        # 将数字2和哈希结果的后两个字符添加到初始值中
        str_sub += "2" + str_result[-2:]

        # 处理转换后的子字符串数组
        for sub in fa[1]:
            sub_length = format(len(sub), "x").zfill(2)
            str_sub += sub_length + sub

            # 如果不是最后一个子字符串，则添加分隔符 'g'
            if sub != fa[1][-1]:
                str_sub += "g"

        # 如果初始值长度不足 20，从哈希结果中取足够的字符补齐
        if len(str_sub) < 20:
            str_sub += str_result[0: 20 - len(str_sub)]

        # 创建新的哈希对象
        final_hash_object = hashlib.md5()
        final_hash_object.update(str_sub.encode("utf-8"))
        final_str = final_hash_object.hexdigest()

        # 取最终哈希结果的前三个字符并添加到初始值的末尾
        str_sub += final_str[:3]

        return str_sub
    except Exception as error:
        print("处理微信读书 ID 时出现错误：" + str(error))
        return ""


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


class WebSiteWeRead:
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
        for item in raw_data["books"]:
            ret.append({"title": item["bookInfo"]["title"],
                "url": f"https://weread.qq.com/web/bookDetail/{get_weread_id(item['bookInfo']['bookId'])}", })
        return ret
# 读取已下载的数据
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
        dir_name = "weread"

        raw_data = self.get_raw()

        cleaned_data = self.clean_raw(raw_data)

        cur_date = current_date()
        # 写入原始数据
        raw_path = f"./data/{dir_name}/{cur_date}.json"
        already_download_data = self.read_already_download(raw_path)
        merged_data = self.merge_data(cleaned_data, already_download_data)

        self.create_raw(raw_path, json.dumps(merged_data, ensure_ascii=False))


if __name__ == "__main__":
    weread_obj = WebSiteWeRead()
    weread_obj.run()
