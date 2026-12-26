import os
import tkinter as tk
from tkinter import ttk, filedialog
from PIL import Image, ImageTk

from pred import pred
from pred2 import pred2
from pred3 import pred3

# 全局变量，存储图片路径
img_path = ''
photo_image = None  # 存储图片对象，用于后续清除

def load_image():
    global img_path, photo_image
    # 打开文件选择对话框，限制文件类型为图片
    file_selected = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.gif;*.bmp;*.webp")])
    if file_selected:
        global img_path
        img_path = file_selected  # 更新全局变量
        show_image(img_path)  # 显示新选择的图片

# 调整图像大小以适应最大宽度和高度
def resize_image(img, max_width, max_height):
    # 获取原始图片的宽度和高度
    width, height = img.size

    # 计算宽高比
    aspect_ratio = width / height

    if aspect_ratio > 1:  # 宽度大于高度
        new_width = min(width, max_width)
        new_height = int(new_width / aspect_ratio)
    else:  # 高度大于或等于宽度
        new_height = min(height, max_height)
        new_width = int(new_height * aspect_ratio)

    # 调整图像大小
    img.thumbnail((new_width, new_height), Image.Resampling.LANCZOS)
    return img

def show_image(image_path):
    global photo_image
    # 打开图片并调整大小
    image = Image.open(image_path)
    image = resize_image(image, 400, 400)
    # 转换为Tkinter可用的格式
    photo = ImageTk.PhotoImage(image)
    # 更新图片标签
    image_label.configure(image=photo)
    image_label.image = photo  # 保持对图像的引用
    image_label.pack(side=tk.RIGHT, expand=True)

def clear_image():
    global photo_image, img_path
    image_label.configure(image='')  # 清除图片
    img_path = ''  # 清除图片路径
    photo_image = None  # 清除图片对象

def exit_program():
    root.destroy()  # 退出程序

def predict():
    if img_path == '':
        result_label.config(state='normal')
        result_label.delete('1.0', tk.END)
        result_label.insert(tk.END, "请先加载图片")
        result_label.config(state='disabled')
        return
    choose = {
                0: '风铃草(Campanula)，风铃草是一种多年生草本植物，具有钟形或铃状的花朵，通常呈紫色、蓝色或白色。它的花朵优雅且清新，是许多花园中常见的植物。风铃草生长在温带地区，尤其是在欧洲和亚洲。'
                   '花语：风铃草的花语通常是「永恒的爱」、「不变的爱」以及「祝福」。它象征着爱与纯洁，是表达长久爱情与祝愿的美好花卉。',

                1: '雏菊(Daisy)，雏菊是一种常见的春季花卉，花瓣通常是白色的，中心为黄色或橙色。雏菊具有简单而明亮的外观，象征着天真无邪和纯真。它广泛分布于北半球温带地区。'
                   '花语：雏菊的花语是「纯真」、「无邪」、「新的开始」和「真爱」。它常用来表达纯洁的爱情与真诚的友谊，象征着心灵的纯净。',

                2: '蒲公英 (Dandelion)，蒲公英是一种常见的野花，具有黄色的花朵，成熟后形成白色的飞絮状种子，随着风飘散。蒲公英常见于草地、路边和田野。它的生命力极强，具有较强的适应性。'
                   '花语：蒲公英的花语是「自由」、「希望」和「愿望」。它代表着无拘无束的生活和追求梦想的勇气。此外，蒲公英的飞絮常被用来象征愿望的传递，当你吹散蒲公英的种子时，寓意着愿望能够实现。',

                3: '莲花(Lotus)，莲花是一种水生植物，常见于池塘和湖泊中，花朵洁白或粉红色。莲花的生长环境常见于泥潭，但它却能够在污浊的水面上盛开，因而被视为纯洁、高尚的象征。'
                   '花语：「纯洁」、「重生」、「宁静」和「神圣」。在佛教文化中，莲花象征着智慧与觉悟，代表着即使处于污浊的环境中，依然能够保持心灵的纯洁与清高。',

                4: '玫瑰(Rose)是最受欢迎的花卉之一，有着丰富的颜色和种类。玫瑰通常代表爱情和美丽，广泛用于表达情感。根据颜色的不同，玫瑰的象征意义也有所不同。'
                   '不同玫瑰花语不同，例如红玫瑰：代表「热烈的爱情」或「深情的爱」。白玫瑰：象征「纯洁」、「尊重」和「无私的爱」。黄玫瑰：常象征「友谊」和「祝福」，有时也与「嫉妒」联系在一起。',

                5: '向日葵(Sunflower)，向日葵是一种高大的花卉，以其黄色的花盘和绿色的茎叶而著名。它喜欢阳光，花盘总是朝向太阳，因此也象征着阳光与正能量。向日葵的种子在食用方面也非常有营养。'
                   '花语：向日葵的花语是「阳光」、「正能量」、「忠诚」和「崇拜」。它象征着坚定的信念和追求梦想的勇气。同时，向日葵也象征着爱与忠诚，传达着对一个人或事物坚定不移的支持与热爱。',

                6: '郁金香 (Tulip)，郁金香是一种春季盛开的花卉，花朵呈碗形，颜色丰富多样，从红色、黄色到紫色、白色等都有。郁金香原产于中亚地区，后传入欧洲和其他地区，成为世界各地广泛种植的花卉之一。'
                   '花语：红郁金香：代表「真爱」和「完美的爱」。白郁金香：象征「宽恕」和「纯洁」。黄郁金香：象征「阳光」、「快乐」和「友谊」。紫郁金香：象征「高贵」、「尊贵」和「荣耀」。粉郁金香：象征「温柔的爱」和「甜美」。'
            }

    selected_model = model_var.get()
    if selected_model != "选择模型":
        if selected_model == "resnet50":
            # 调用ResNet50模型进行预测
            res, confidence = pred(img_path)
        elif selected_model == "vgg16":
            # 调用VGG16模型进行预测
            res, confidence = pred2(img_path)
        elif selected_model == "densenet":
            # 调用DenseNet模型进行预测
            res, confidence = pred3(img_path)

        res_text = choose[res]
        result = f"结果为：{res_text}"
        result1 = f"置信度为：{confidence:.5f}"
        result_label.config(state='normal')
        result_label.delete('1.0', tk.END)
        result_label.insert(tk.END, result)
        result_label.insert(tk.END, "\n\n")
        result_label.insert(tk.END, result1)
        result_label.config(state='disabled')
    else:
        result_label.config(state='normal')
        result_label.delete('1.0', tk.END)
        result_label.insert(tk.END, "请选择一个模型")
        result_label.config(state='disabled')


# 创建主窗口
root = tk.Tk()
root.title("花卉识别分类")
root.geometry("800x600")

# 设置背景颜色为粉色
root.configure(bg="pink")

# 创建主框架
main_frame = tk.Frame(root, bg="pink")
main_frame.pack(fill=tk.BOTH, expand=True)

# 左边框架：放置加载图片按钮、清空图片按钮、图片标签
left_frame = tk.Frame(main_frame, bg="pink")
left_frame.pack(side=tk.LEFT, padx=10, pady=10, anchor="nw")

# 加载图片按钮
load_button = ttk.Button(left_frame, text="加载图片", command=load_image)
load_button.pack(pady=10)

# 清空图片按钮
clear_button = ttk.Button(left_frame, text="清空图片", command=clear_image)
clear_button.pack(pady=10)

# 图片显示标签
image_label = tk.Label(left_frame)
image_label.pack(pady=10)

# 右边框架：包括模型选择、预测按钮、退出程序按钮和预测结果显示
right_frame = tk.Frame(main_frame, bg="pink")
right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

# 模型选择下拉菜单
model_var = tk.StringVar(value="选择模型")
model_menu = ttk.OptionMenu(right_frame, model_var, "选择模型", "resnet50", "vgg16", "densenet")
model_menu.pack(pady=10)

# 预测按钮
predict_button = ttk.Button(right_frame, text="预测", command=predict)
predict_button.pack(pady=10)

# 退出程序按钮
exit_button = ttk.Button(right_frame, text="退出程序", command=exit_program)
exit_button.pack(pady=10)

# 预测结果显示标签
result_label = tk.Text(right_frame, height=10, width=50, wrap=tk.WORD, state='disabled', bg="pink")
result_label.pack(pady=10)

# 滚动条
scrollbar = tk.Scrollbar(right_frame, command=result_label.yview)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
result_label.config(yscrollcommand=scrollbar.set)

# 运行主窗口循环
root.mainloop()