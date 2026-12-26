# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'form.ui'
##
## Created by: Qt User Interface Compiler version 6.8.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QComboBox, QDateEdit, QGraphicsView,
    QGridLayout, QGroupBox, QHBoxLayout, QLabel,
    QMainWindow, QPushButton, QSizePolicy, QTextBrowser,
    QVBoxLayout, QWidget)
from PySide6.QtCore import QDateTime

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1800, 900)
        MainWindow.setMinimumSize(QSize(1800, 900))
        MainWindow.setMaximumSize(QSize(1800, 900))
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.gridLayout = QGridLayout(self.centralwidget)
        self.gridLayout.setObjectName(u"gridLayout")
        self.groupBox_6 = QGroupBox(self.centralwidget)
        self.groupBox_6.setObjectName(u"groupBox_6")
        self.gridLayout_2 = QGridLayout(self.groupBox_6)
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.groupBox = QGroupBox(self.groupBox_6)
        self.groupBox.setObjectName(u"groupBox")
        self.gridLayout_7 = QGridLayout(self.groupBox)
        self.gridLayout_7.setObjectName(u"gridLayout_7")
        self.label_3 = QLabel(self.groupBox)
        self.label_3.setObjectName(u"label_3")
        font = QFont()
        font.setFamilies([u"\u6977\u4f53"])
        font.setPointSize(22)
        font.setBold(False)
        font.setItalic(False)
        font.setKerning(False)
        self.label_3.setFont(font)
        self.label_3.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayout_7.addWidget(self.label_3, 1, 0, 1, 1)


        self.gridLayout_2.addWidget(self.groupBox, 0, 0, 1, 1)

        self.groupBox_3 = QGroupBox(self.groupBox_6)
        self.groupBox_3.setObjectName(u"groupBox_3")
        self.groupBox_3.setStyleSheet(u"")
        self.horizontalLayout = QHBoxLayout(self.groupBox_3)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.groupBox_2 = QGroupBox(self.groupBox_3)
        self.groupBox_2.setObjectName(u"groupBox_2")
        self.groupBox_2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.gridLayout_6 = QGridLayout(self.groupBox_2)
        self.gridLayout_6.setObjectName(u"gridLayout_6")
        self.graphicsView = QGraphicsView(self.groupBox_2)
        self.graphicsView.setObjectName(u"graphicsView")

        self.gridLayout_6.addWidget(self.graphicsView, 0, 0, 1, 1)


        self.horizontalLayout.addWidget(self.groupBox_2)

        self.groupBox_5 = QGroupBox(self.groupBox_3)
        self.groupBox_5.setObjectName(u"groupBox_5")
        self.groupBox_5.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.verticalLayout = QVBoxLayout(self.groupBox_5)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.groupBox_7 = QGroupBox(self.groupBox_5)
        self.groupBox_7.setObjectName(u"groupBox_7")
        self.gridLayout_3 = QGridLayout(self.groupBox_7)
        self.gridLayout_3.setObjectName(u"gridLayout_3")
        self.comboBox = QComboBox(self.groupBox_7)
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.setObjectName(u"comboBox")

        self.gridLayout_3.addWidget(self.comboBox, 2, 0, 1, 1)

        self.label = QLabel(self.groupBox_7)
        self.label.setObjectName(u"label")

        self.gridLayout_3.addWidget(self.label, 0, 0, 1, 1)

        self.label_2 = QLabel(self.groupBox_7)
        self.label_2.setObjectName(u"label_2")

        self.gridLayout_3.addWidget(self.label_2, 1, 0, 1, 1)

        self.button = QPushButton(self.groupBox_7)
        self.button.setObjectName(u"button")

        self.gridLayout_3.addWidget(self.button, 2, 1, 1, 1)

        self.date1 = QDateEdit(self.groupBox_7)
        self.date1.setObjectName(u"date1")
        self.date1.setDateTime(QDateTime(QDate(2024, 12, 31), QTime(16, 0, 0)))

        self.gridLayout_3.addWidget(self.date1, 0, 1, 1, 1)

        self.date2 = QDateEdit(self.groupBox_7)
        self.date2.setObjectName(u"date2")
        self.date2.setDateTime(QDateTime(QDate(2024, 12, 31), QTime(16, 0, 0)))


        # 获取当前系统时间
        current_date_time = QDateTime.currentDateTime()

        self.date1.setDateTime(current_date_time)
        self.date2.setDateTime(current_date_time)

        self.gridLayout_3.addWidget(self.date2, 1, 1, 1, 1)


        self.verticalLayout.addWidget(self.groupBox_7)

        self.groupBox_8 = QGroupBox(self.groupBox_5)
        self.groupBox_8.setObjectName(u"groupBox_8")
        self.gridLayout_4 = QGridLayout(self.groupBox_8)
        self.gridLayout_4.setObjectName(u"gridLayout_4")
        self.text = QTextBrowser(self.groupBox_8)
        self.text.setObjectName(u"text")

        self.gridLayout_4.addWidget(self.text, 0, 0, 1, 1)


        self.verticalLayout.addWidget(self.groupBox_8)

        self.verticalLayout.setStretch(0, 1)
        self.verticalLayout.setStretch(1, 9)

        self.horizontalLayout.addWidget(self.groupBox_5)

        self.horizontalLayout.setStretch(0, 9)
        self.horizontalLayout.setStretch(1, 6)

        self.gridLayout_2.addWidget(self.groupBox_3, 1, 0, 1, 1)

        self.gridLayout_2.setRowStretch(0, 1)
        self.gridLayout_2.setRowStretch(1, 9)

        self.gridLayout.addWidget(self.groupBox_6, 1, 0, 2, 1)

        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.groupBox_6.setTitle("")
        self.groupBox.setTitle("")
        self.label_3.setText(QCoreApplication.translate("MainWindow", u"\u6bd5\u4e1a\u8bbe\u8ba1-\u57fa\u4e8e\u5927\u6570\u636e\u7684\u70ed\u70b9\u4e8b\u4ef6\u5206\u6790\u4e0e\u53ef\u89c6\u5316\u7cfb\u7edf\u7684\u5b9e\u73b0", None))
        self.groupBox_3.setTitle("")
        self.groupBox_2.setTitle(QCoreApplication.translate("MainWindow", u"\u56fe\u7247\u5c55\u793a\u533a", None))
        self.groupBox_5.setTitle(QCoreApplication.translate("MainWindow", u"\u8c03\u8bd5\u8bbe\u7f6e\u533a", None))
        self.groupBox_7.setTitle("")
        self.comboBox.setItemText(0, QCoreApplication.translate("MainWindow", u"\u8bf7\u9009\u62e9\u60a8\u8981\u6267\u884c\u7684\u4efb\u52a1", None))
        self.comboBox.setItemText(1, QCoreApplication.translate("MainWindow", u"\u5f00\u59cb\u722c\u866b", None))
        self.comboBox.setItemText(2, QCoreApplication.translate("MainWindow", u"\u5f00\u59cb\u5206\u6790", None))
        self.comboBox.setItemText(3, QCoreApplication.translate("MainWindow", u"\u5f00\u542f\u8bcd\u4e91\u56fe", None))
        self.comboBox.setItemText(4, QCoreApplication.translate("MainWindow", u"\u5f00\u542f\u70ed\u529b\u56fe", None))

        self.label.setText(QCoreApplication.translate("MainWindow", u"\u8bf7\u8bbe\u7f6e\u70ed\u70b9\u4e8b\u4ef6\u5f00\u59cb\u65f6\u95f4:", None))
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"\u8bf7\u8bbe\u7f6e\u70ed\u70b9\u4e8b\u4ef6\u7ed3\u675f\u65f6\u95f4:", None))
        self.button.setText(QCoreApplication.translate("MainWindow", u"\u5f00\u59cb\u4efb\u52a1", None))
        self.groupBox_8.setTitle(QCoreApplication.translate("MainWindow", u"\u70ed\u70b9\u4e8b\u4ef6\u533a", None))
    # retranslateUi

