import os
import threading
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.service import Service
import json
from pymongo import MongoClient
import time

# 下载图片并保存到本地的函数
def download_image(url, save_path):
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()  # 检查 HTTP 请求是否成功
        with open(save_path, 'wb') as file:
            for chunk in response.iter_content(1024):
                file.write(chunk)
        print(f"图片已保存到 {save_path}")
    except Exception as e:
        print(f"下载图片时出错：{e}")

# 定义监控验证码的函数
def monitor_captcha(driver):
    while True:
        try:
            # 检查验证码框是否出现
            captcha_element = driver.find_element(By.CLASS_NAME, "captcha-box")
            print("检测到验证码，等待用户处理...")
            input("请解决验证码后按 Enter 键继续...")
            break
        except:
            # 没有检测到验证码，继续监控
            pass
        time.sleep(0.1)  # 每隔 0.1 秒检查一次

# 提取价格信息函数
def extract_price_info(driver, parent_selector):
    try:
        # 定位价格区域
        price_block = driver.find_element(By.CSS_SELECTOR, parent_selector)
        # 初始化结果
        main_price = ""
        main_unit = ""
        new_price = ""

        # 尝试提取主价格和单位
        try:
            main_price = price_block.find_element(By.CSS_SELECTOR, ".main-price, .show-price__number").text
            main_unit = price_block.find_element(By.CSS_SELECTOR, ".main-price-unit, .show-price__unit").text.strip()
        except:
            print("主价格或单位未找到，跳过处理。")

        # 尝试提取新车含税价
        try:
            new_price = price_block.find_element(By.CSS_SELECTOR, ".new-price__coupon, .show-price__desc").text
        except:
            print("新车含税价未找到，跳过处理。")

        # 返回提取的值
        return main_price, main_unit, new_price

    except Exception as e:
        print(f"提取价格信息时出错: {e}")
        return "", "", ""

# 目标网站的URL
url = 'https://m.guazi.com/list?tk_p_mti=5.1.guazi_mall.app_index.gold_fixed-fixed.0'

# 初始化 WebDriver
driver = webdriver.Edge(service=Service(executable_path='./msedgedriver.exe'))

# 示例：在运行脚本的同时启动监控
monitor_thread = threading.Thread(target=monitor_captcha, args=(driver,))
monitor_thread.start()

# 如果没有 MongoDB，可以跳过这部分
# 连接到 MongoDB
# client = MongoClient('mongodb://localhost:27017/')
# db = client["Car"]
# collection = db["carInfoPICyangzhou"]
# BATCH_SIZE = 50  # 定义一个批量大小
# datas = []
# car_paras = {}

try:
    time.sleep(5)
    driver.get(url)
    time.sleep(20)
    # 等待 "跳转" 元素可点击
    trans_button = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'header-selector__item') and contains(., '筛选')]"))
    )
    trans_button.click()
    print("跳转选项已点击")
    # 等待筛选选项加载并点击汽油按钮
    filter_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'c-item-select__item') and span[text()='汽油']]"))
    )
    filter_button.click()
    print("筛选选项已点击")
    # 等待确认按钮加载并点击
    confirm_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "btn-confirm"))
    )
    confirm_button.click()
    print("确认选项已点击")
except Exception as e:
    print(f"加载页面或筛选时出错: {e}")

import csv

# 定义保存数据的函数
def save_to_csv(data, filename):
    with open(filename, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=data.keys())
        writer.writerow(data)

try:
    car_index = 0
    while True:
        print(car_index)
        last_height = driver.execute_script("return document.body.scrollHeight")  # 获取页面初始高度
        car_cards = WebDriverWait(driver, 3600).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "car-card"))
        )
        if car_index >= len(car_cards):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            continue
        car_card = car_cards[car_index]
        try:
            data_beseen = car_card.get_attribute("data-beseen")
            data_beseen_json = json.loads(data_beseen)
            carid = data_beseen_json.get("carids")
            car_paras = {"汽车号": carid}
            WebDriverWait(driver, 3600).until(
                EC.element_to_be_clickable(car_card)
            ).click()
            WebDriverWait(driver, 3600).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".curr-price, .base-info__show-price"))
            )
            try:
                img_elements = WebDriverWait(driver, 10).until(
                    EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'img.m-car-swiper__inner-img'))
                )
                img_url = img_elements[1].get_attribute('src')
                output_dir = "./dataPicyangzhou"
                os.makedirs(output_dir, exist_ok=True)
                if img_url:
                    image_filename = os.path.join(output_dir, f"{carid}.jpg")
                    download_image(img_url, image_filename)
            except:
                print('获取图片错误')
            price_info = extract_price_info(driver, ".curr-price, .base-info__show-price")
            main_price, main_unit, new_price = price_info
            car_paras["现价格"] = f"{main_price}{main_unit}"
            car_paras["新车含税价"] = f"{new_price}"
            element = WebDriverWait(driver, 3600).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".base-info__summary"))
            )
            element.click()
            items = WebDriverWait(driver, 3600).until(
                EC.presence_of_all_elements_located((By.XPATH, "//div[@class='item']"))
            )
            for item in items[:2]:
                try:
                    data_blocks = item.find_elements(By.CLASS_NAME, "item-main_data")
                    for block in data_blocks:
                        title = block.find_element(By.CLASS_NAME, "title").text.strip()
                        text = block.find_element(By.CLASS_NAME, "text").text.strip()
                        car_paras[f"{title}"] = f"{text}"
                except Exception as e:
                    print(f"提取时发生错误: {e}")
            allElement = WebDriverWait(driver, 3600).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".tab-Name"))
            )
            allElement[1].click()
            allItems = WebDriverWait(driver, 3600).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, '.record-body__list__item'))
            )
            for allItem in allItems:
                title = allItem.find_element(By.CSS_SELECTOR, '.list-item__title__text').text
                rows = allItem.find_elements(By.CSS_SELECTOR, '.list-item__body__row')
                rowKV = {}
                for row in rows:
                    key = row.find_element(By.CSS_SELECTOR, '.list-item__body__row__title').text
                    content_element = row.find_element(By.CSS_SELECTOR, '.list-item__body__row__content')
                    if content_element.find_elements(By.CSS_SELECTOR, "span"):
                        child_div = content_element.find_element(By.CSS_SELECTOR, "span")
                        unitClass = child_div.get_attribute('class')
                        if 'list-item__body__row__content--standard' in unitClass:
                            value = "标配"
                        elif 'list-item__body__row__content--config' in unitClass:
                            value = "选配"
                        else:
                            value = content_element.text.strip()
                    else:
                        value = content_element.text.strip()
                    rowKV[f"{key}"] = f"{value}"
                car_paras[f"{title}"] = rowKV
            driver.back()
            driver.back()
            if car_index >= 800:
                break
            car_index += 1
            save_to_csv(car_paras, 'car_info.csv')
        except Exception as e:
            print(f"处理卡片时出错: {e}")
            driver.back()
            driver.back()
finally:
    driver.quit()
    print("结束")

