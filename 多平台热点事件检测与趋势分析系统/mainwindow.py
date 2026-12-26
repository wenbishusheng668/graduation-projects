# This Python file uses the following encoding: utf-8
import json
import os
import random
import re
import sys
from datetime import datetime

import pandas as pd
from PySide6 import QtGui
from PySide6.QtCore import QThread, QCoreApplication, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication, QMainWindow, QGraphicsScene, QGraphicsPixmapItem

from ui_form import Ui_MainWindow
from utility.data_preprocessing import preprocess_json_file
from utility.hot_event_detection import calculate_tfidf, filter_dates, plot_keyword_trends, generate_wordcloud
from website.website_36kr import WebSite36Kr
from website.website_douyin import WebSiteDouYin
from website.website_juejin import WebSiteJueJin
from website.website_kuaishou import WebSiteKuaiShou
from website.website_sspai import WebSiteSSPai
from website.website_weread import WebSiteWeRead

# 在指定日期范围内查找json文件
def find_json_files_in_date_range(base_folder, start_date, end_date):
    found_files = []

    for root, dirs, files in os.walk(base_folder):
        for file in files:
            if file.endswith(".json"):
                try:
                    date_part = file.split('.')[0]
                    file_date = datetime.strptime(date_part, "%Y-%m-%d").date()

                    if start_date <= file_date <= end_date:
                        full_path = os.path.join(root, file)
                        found_files.append(full_path)
                except ValueError:
                    continue

    return found_files

# 主窗口类
class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.button.clicked.connect(self.buttons)
        self.current_image_type = None
    # 按钮点击事件处理
    def buttons(self):
        if self.ui.comboBox.currentText() == "请选择您要执行的任务":
            print("请选择您要执行的任务!!!")
        elif self.ui.comboBox.currentText() == "开始爬虫":
            self.ui.text.setPlainText("开始爬虫...\n正在启动各网站爬虫：")

            def append_log(message):
                self.ui.text.moveCursor(QtGui.QTextCursor.End)
                self.ui.text.insertPlainText(message + "\n")
                self.ui.text.ensureCursorVisible()

            append_log("开始爬虫")

            append_log(" - 正在运行 WebSiteSSPai...")
            WebSiteSSPai().run()
            append_log(" - 已完成 WebSiteSSPai")

            append_log(" - 正在运行 WebSite36Kr...")
            WebSite36Kr().run()
            append_log(" - 已完成 WebSite36Kr")

            append_log(" - 正在运行 WebSiteDouYin...")
            WebSiteDouYin().run()
            append_log(" - 已完成 WebSiteDouYin")

            append_log(" - 正在运行 WebSiteJueJin...")
            WebSiteJueJin().run()
            append_log(" - 已完成 WebSiteJueJin")

            append_log(" - 正在运行 WebSiteWeRead...")
            WebSiteWeRead().run()
            append_log(" - 已完成 WebSiteWeRead")

            append_log(" - 正在运行 WebSiteKuaiShou...")
            WebSiteKuaiShou().run()
            append_log(" - 已完成 WebSiteKuaiShou")

            append_log("结束爬虫")
            append_log("所有爬虫任务已完成！")
        elif self.ui.comboBox.currentText() == "开始分析":
            start_date = self.ui.date1.date().toPython()
            end_date = self.ui.date2.date().toPython()
            self.analyzer(start_date, end_date)
        elif self.ui.comboBox.currentText() == "开启词云图":
            self.wordcloud()
        elif self.ui.comboBox.currentText() == "开启热力图":
            print(1)
            self.heatmap()
    # 显示词云图
    def wordcloud(self):
        if self.current_image_type == "wordcloud":
            self.ui.graphicsView.setScene(None)
            self.current_image_type = None
            self.update_log("查看词云图")
            return
        image_path = os.path.join("output", "wordcloud.png")
        pixmap = QPixmap(image_path)

        scaled_pixmap = pixmap.scaled(1022, 714, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)

        scene = QGraphicsScene()
        pixmap_item = QGraphicsPixmapItem(scaled_pixmap)
        scene.addItem(pixmap_item)
        scene.setSceneRect(0, 0, 1022, 714)
        self.ui.graphicsView.setScene(scene)
        self.current_image_type = "wordcloud"
    # 显示热力图
    def heatmap(self):
        print(2)
        if self.current_image_type == "heatmap":
            self.ui.graphicsView.setScene(None)
            self.current_image_type = None
            return
        image_path = os.path.join("output", "keyword_trends.png")
        pixmap = QPixmap(image_path)

        scaled_pixmap = pixmap.scaled(1022, 714, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)

        scene = QGraphicsScene()
        pixmap_item = QGraphicsPixmapItem(scaled_pixmap)
        scene.addItem(pixmap_item)
        scene.setSceneRect(0, 0, 1022, 714)
        self.ui.graphicsView.setScene(scene)
        self.current_image_type = "heatmap"
    # 数据分析逻辑
    def analyzer(self, start_date, end_date):
        print(f"正在开始分析从 {start_date} 到 {end_date} 的热点事件...")
        data_folder = 'data'
        temp_file_name = "process/data.json"
        os.makedirs(os.path.dirname(temp_file_name), exist_ok=True)
        results = find_json_files_in_date_range(data_folder, start_date, end_date)
        final_data = []
        for result in results:
            time_info = re.findall(r'\b\d{4}-\d{2}-\d{2}\b', result)
            with open(result, 'r', encoding='utf-8') as file:
                datas = json.load(file)
                for data in datas:
                    final_data.append({"url": data["url"], "title": data["title"], "time_info": time_info[-1]})

        with open(temp_file_name, "w", encoding="utf-8") as output_file:
            json.dump(final_data, output_file, ensure_ascii=False, indent=4)
        stopwords_folder = 'utility/stopwords'
        output_folder = 'output'
        preprocess_json_file(temp_file_name, stopwords_folder, output_folder)
        processed_data_file = os.path.join(output_folder, 'processed_data.csv')
        df = pd.read_csv(processed_data_file, parse_dates=['time_info'])
        df['filtered_text'] = df['filtered_text'].astype(str).fillna('')
        daily_keywords = {}
        groups = list(df.groupby(df['time_info'].dt.date))
        total_groups = len(groups)
        if total_groups == 0:
            print("没有找到有效的分组数据。")
        for idx, (date, group) in enumerate(groups):
            if not group.empty:
                keywords = calculate_tfidf(group, 'filtered_text', num_keywords=5)
                if keywords:
                    daily_keywords[date] = keywords

        filtered_daily_keywords = filter_dates(daily_keywords, start_date, end_date)
        if not filtered_daily_keywords:
            print("指定日期范围内未找到数据。")
            return

        plot_keyword_trends(filtered_daily_keywords, output_folder)
        mask_df = df[(df['time_info'].dt.date >= start_date) & (df['time_info'].dt.date <= end_date)]
        text_for_wordcloud = ' '.join(mask_df['filtered_text'])
        generate_wordcloud(text_for_wordcloud, output_folder, filename='wordcloud.png')

        try:
            print("开始热点事件及事件分析...")
            from utility.hot_event_detection import hot_event_analysis
            hot_event_results = hot_event_analysis(start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))
            hot_event_summaries = hot_event_results.get('hot_event_summaries', {})
            if hot_event_summaries:
                for date, details in hot_event_summaries.items():
                    print(f"日期 {date} 的热点事件分析：")
                    print(f"摘要: {details.get('summary', '')}")
                    print(f"情感分析: {details.get('sentiment', {})}")
                    print(f"关联规则: {details.get('association_rules', {})}")
        except Exception as e:
            print(f"热点事件及事件分析失败: {e}")
        with open("process/data.json", 'r', encoding='utf-8') as file:
            max_title_length = 45  # 设置你期望的最大长度
            self.ui.text.setPlainText(
                "\n".join(f"{i},\t {data['title'][:max_title_length] + '...' if len(data['title']) > max_title_length else data['title']}" for i, data in enumerate(json.load(file)[:random.randint(6, 10)])))
        self.heatmap()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = MainWindow()
    widget.show()
    sys.exit(app.exec())
