import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QLabel, QPushButton,
                             QVBoxLayout, QHBoxLayout, QWidget, QFileDialog,QSizePolicy,QMessageBox)
from PyQt5.QtGui import QPixmap, QImage, QPalette, QBrush
from PyQt5.QtCore import Qt
import cv2
import torch
from ultralytics import YOLO
import os

class VehicleDetectionApp(QMainWindow):
    def __init__(self, model_path, background_image=None):
        super().__init__()
        self.detector = Detector(model_path)  # 初始化检测器
        self.background_image = background_image  # 存储背景图片路径
        self.initUI()

    def initUI(self):
        self.setWindowTitle('车辆类别识别系统')
        self.setGeometry(100, 100, 1600, 800)
        self.setFixedSize(self.size())  # 锁定当前大小

        # 创建主部件和布局
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        # 如果有背景图片则设置背景
        if self.background_image:
            self.set_background(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(100, 200, 100, 200)  # 设置边距
        main_layout.setSpacing(15)  # 设置部件间距

        # 创建左侧图像区域（原始图像）
        left_panel = QVBoxLayout()
        left_panel.setSpacing(5)  # 设置内部间距

        self.original_label = QLabel()
        self.original_label.setAlignment(Qt.AlignCenter)
        self.original_label.setStyleSheet("""
            border: 2px solid #FF4500;
            background-color: #f8f9fa;
        """)
        self.original_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)


        # 添加"原始图像"文字说明
        original_text = QLabel("原始图像")
        original_text.setAlignment(Qt.AlignCenter)
        original_text.setStyleSheet("""
            font-size: 25px; 
            font-weight: bold; 
            color: #FF4500;
        """)

        left_panel.addWidget(self.original_label, stretch=5)  # 图像区域占5份空间
        left_panel.addWidget(original_text, stretch=1)  # 文字占1份空间

        # 创建右侧图像区域（检测结果）
        right_panel = QVBoxLayout()
        right_panel.setSpacing(5)

        self.result_label = QLabel()
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setStyleSheet("""
            border: 2px solid #00FF00;
            background-color: #f8f9fa;
        """)
        self.result_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)


        # 添加"检测结果"文字说明
        result_text = QLabel("检测结果")
        result_text.setAlignment(Qt.AlignCenter)
        result_text.setStyleSheet("""
            font-size: 25px; 
            font-weight: bold; 
            color: #00FF00;
        """)

        right_panel.addWidget(self.result_label, stretch=5)
        right_panel.addWidget(result_text, stretch=1)

        # 将左右面板添加到主布局
        main_layout.addLayout(left_panel, stretch=5)  # 左侧占5份空间
        main_layout.addLayout(right_panel, stretch=5)  # 右侧占5份空间

        # 创建底部按钮区域
        button_panel = QVBoxLayout()
        button_panel.setSpacing(10)

        # 按钮容器，使按钮居中
        button_container = QHBoxLayout()
        button_container.addStretch(1)

        button_widget = QWidget()
        button_widget.setLayout(QVBoxLayout())
        button_widget.layout().setAlignment(Qt.AlignCenter)
        button_widget.layout().setSpacing(10)

        self.select_button = QPushButton('选择图片')
        self.select_button.setFixedWidth(130)
        self.select_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.select_button.clicked.connect(self.select_image)

        self.detect_button = QPushButton('开始检测')
        self.detect_button.setFixedWidth(130)
        self.detect_button.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        self.detect_button.clicked.connect(self.detect_vehicles)
        self.detect_button.setEnabled(False)

        button_widget.layout().addWidget(self.select_button)
        button_widget.layout().addWidget(self.detect_button)
        button_container.addWidget(button_widget)
        button_container.addStretch(1)

        button_panel.addLayout(button_container)
        main_layout.addLayout(button_panel, stretch=1)  # 按钮区域占1份空间

        # 设置中心部件的布局
        central_widget.setLayout(main_layout)

    def set_background(self, widget):
        """设置背景图片"""
        palette = widget.palette()

        # 加载背景图片并缩放
        background = QPixmap(self.background_image)
        if not background.isNull():
            background = background.scaled(
                self.size(),
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation
            )

            # 设置背景
            palette.setBrush(QPalette.Window, QBrush(background))
            widget.setAutoFillBackground(True)
            widget.setPalette(palette)
        else:
            print(f"警告: 无法加载背景图片 {self.background_image}")


    def select_image(self):
        options = QFileDialog.Options()
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图片", "",
            "Images (*.png *.jpg *.jpeg *.bmp);;All Files (*)",
            options=options
        )

        if file_path:
            self.current_image_path = file_path
            # 显示原始图像
            pixmap = QPixmap(file_path)
            self.original_label.setPixmap(
                pixmap.scaled(
                    self.original_label.size(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            )
            # 清空之前的检测结果
            self.result_label.clear()
            # 重置按钮状态
            self.detect_button.setEnabled(True)

    def detect_vehicles(self):
        if hasattr(self, 'current_image_path'):
            try:
                # 使用模型进行检测（获取带中文标签的结果）
                result_image = self.detector.detect(
                    self.current_image_path,
                    conf_threshold=0.5,
                    save_result=False,
                    show_result=False
                )

                if result_image is None:
                    raise ValueError("检测结果为空")

                # 将OpenCV BGR图像转换为RGB格式
                result_image_rgb = cv2.cvtColor(result_image, cv2.COLOR_BGR2RGB)

                # 转换为QImage
                height, width, channel = result_image_rgb.shape
                bytes_per_line = 3 * width
                q_img = QImage(
                    result_image_rgb.data,
                    width,
                    height,
                    bytes_per_line,
                    QImage.Format_RGB888
                )

                # 显示在右侧结果区域
                pixmap = QPixmap.fromImage(q_img)
                self.result_label.setPixmap(
                    pixmap.scaled(
                        self.result_label.size(),
                        Qt.KeepAspectRatio,
                        Qt.SmoothTransformation
                    )
                )

            except Exception as e:
                QMessageBox.warning(self, "检测错误", f"检测失败: {str(e)}")
                print(f"检测过程中出现错误: {e}")


class Detector:
    def __init__(self, model_path):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = YOLO(model_path).to(self.device)
        self.model.fuse()

        # 中英文类别映射
        self.class_mapping = {
            'Bus': '巴士',
            'Microbus': '微型巴士',
            'Minivan': '小型货车',
            'Sedan': '轿车',
            'SUV': '越野车',
            'Truck': '卡车',
        }

    def detect(self, image_path, conf_threshold=0.5, save_result=False, show_result=False):
        """返回带中文标签的检测结果图像（RGB格式）"""
        from PIL import Image, ImageDraw, ImageFont
        import numpy as np

        try:
            results = self.model.predict(image_path, conf=conf_threshold)
            img = cv2.imread(image_path)
            if img is None:
                raise FileNotFoundError(f"无法加载图像: {image_path}")

            # 动态计算字体大小
            img_height = img.shape[0]
            font_size = max(20, int(img_height / 30))
            try:
                font = ImageFont.truetype("msyh.ttc", font_size)
            except:
                font = ImageFont.truetype("simhei.ttf", font_size)

            for result in results:
                boxes = result.boxes.xyxy.cpu().numpy()
                confs = result.boxes.conf.cpu().numpy()
                cls_ids = result.boxes.cls.cpu().numpy().astype(int)

                for box, conf, cls_id in zip(boxes, confs, cls_ids):
                    x1, y1, x2, y2 = map(int, box)
                    label = self.model.names[cls_id]
                    chinese_label = self.class_mapping.get(label, label)
                    text = f"{chinese_label}: {conf:.2f}"

                    # 新的获取文本尺寸方法（兼容Pillow 9.1.0+）
                    left, top, right, bottom = font.getbbox(text)  # 获取文本边界框
                    text_width = right - left
                    text_height = bottom - top

                    # 智能确定文字位置
                    if y1 < text_height + 15:  # 靠近顶部
                        text_pos = (x1, y2 + 10)
                    else:
                        text_pos = (x1, y1 - text_height - 5)

                    # 边界检查
                    if text_pos[1] + text_height > img.shape[0]:
                        text_pos = (text_pos[0], img.shape[0] - text_height - 5)

                    # 绘制检测框
                    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)

                    # 转换到Pillow绘制
                    img_pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
                    draw = ImageDraw.Draw(img_pil, 'RGBA')

                    # 绘制半透明背景
                    bg_pos = (
                        text_pos[0],
                        text_pos[1],
                        text_pos[0] + text_width,
                        text_pos[1] + text_height
                    )
                    draw.rectangle(bg_pos, fill=(0, 0, 0, 128))

                    # 绘制文本（调整位置补偿）
                    draw.text(
                        (text_pos[0] - left, text_pos[1] - top),  # 补偿bbox偏移
                        text,
                        font=font,
                        fill=(0, 255, 0))

                    img = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

            return img if results else None  # 确保有结果才返回

        except Exception as e:
            print(f"检测错误: {str(e)}")
            return None


if __name__ == '__main__':
    app = QApplication(sys.argv)
    # 替换为您的模型路径
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # 定义模型相对路径（假设模型位于项目下的 train_result/weights 目录）
    relative_pt_path = os.path.join('train_result', 'weights', 'best.pt')
    # 组合成完整路径
    model_path = os.path.join(script_dir, relative_pt_path)
    if not os.path.exists(model_path):
        print(f"错误: 模型不存在 {model_path}")
        background = None  # 不使用

    # 定义背景相对路径
    relative_background_path = os.path.join('Background', 'Background.jpg')
    background = os.path.join(script_dir, relative_background_path)
    if not os.path.exists(background):
        print(f"错误: 背景图片不存在 {background}")
        background = None  # 不使用背景

    window = VehicleDetectionApp(model_path, background_image=background)
    window.show()
    sys.exit(app.exec_())
