from PyQt5.QtWidgets import QWidget
from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtCore import Qt


class BackgroundWidget(QWidget):
    def __init__(self, bg_path=None, parent=None):
        super().__init__(parent)
        self.bg_path = bg_path
        self.bg_pixmap = None
        if bg_path:
            self.load_background()

    def load_background(self):
        """加载背景图片"""
        self.bg_pixmap = QPixmap(self.bg_path)
        if self.bg_pixmap.isNull():
            print(f"无法加载背景图片: {self.bg_path}")
            return False
        return True

    def set_background(self, bg_path):
        """设置新的背景图片"""
        self.bg_path = bg_path
        self.load_background()
        self.update()

    def paintEvent(self, event):
        """重绘事件 - 绘制背景"""
        if self.bg_pixmap and not self.bg_pixmap.isNull():
            painter = QPainter(self)
            # 缩放图片适应窗口
            scaled_bg = self.bg_pixmap.scaled(
                self.size(),
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation
            )
            # 居中显示
            x = (self.width() - scaled_bg.width()) / 2
            y = (self.height() - scaled_bg.height()) / 2
            painter.drawPixmap(x, y, scaled_bg)
        super().paintEvent(event)