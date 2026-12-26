import os
import xml.etree.ElementTree as ET
import cv2
import random
import shutil


def convert_xml_to_yolo(xml_path, output_dir, class_mapping):
    """
    将单个XML文件转换为YOLO格式的TXT文件

    参数:
        xml_path: XML文件路径
        output_dir: 输出TXT文件目录
        class_mapping: 类别名称到ID的映射字典
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()

    # 获取图像尺寸
    size = root.find('size')
    width_text = size.find('width').text.replace('[', '').replace(']', '')
    height_text = size.find('height').text.replace('[', '').replace(']', '')

    img_width = int(width_text)
    img_height = int(height_text)

    # 准备输出文件路径
    txt_filename = os.path.splitext(os.path.basename(xml_path))[0] + '.txt'
    txt_path = os.path.join(output_dir, txt_filename)

    with open(txt_path, 'w') as f:
        for obj in root.findall('object'):
            # 获取类别
            class_name = obj.find('name').text
            if class_name not in class_mapping:
                continue  # 跳过未映射的类别
            class_id = class_mapping[class_name]

            # 获取边界框坐标
            bbox = obj.find('bndbox')
            xmin = float(bbox.find('xmin').text)
            ymin = float(bbox.find('ymin').text)
            xmax = float(bbox.find('xmax').text)
            ymax = float(bbox.find('ymax').text)

            # 转换为YOLO格式
            center_x = (xmin + xmax) / 2 / img_width
            center_y = (ymin + ymax) / 2 / img_height
            width = (xmax - xmin) / img_width
            height = (ymax - ymin) / img_height

            # 写入文件
            f.write(f"{class_id} {center_x:.6f} {center_y:.6f} {width:.6f} {height:.6f}\n")


def batch_convert(xml_dir, output_dir, class_mapping):
    """
    批量转换XML文件为YOLO格式

    参数:
        xml_dir: 包含XML文件的目录
        output_dir: 输出TXT文件目录
        class_mapping: 类别名称到ID的映射字典
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for xml_file in os.listdir(xml_dir):
        if xml_file.endswith('.xml'):
            xml_path = os.path.join(xml_dir, xml_file)
            convert_xml_to_yolo(xml_path, output_dir, class_mapping)


# BITVehicle数据集的类别映射
# 根据实际数据集调整这个映射
bitvehicle_class_mapping = {
    'Bus': 0,
    'Microbus': 1,
    'Minivan': 2,
    'Sedan': 3,
    'SUV': 4,
    'Truck': 5,
}

# 使用示例
#xml_directory = 'D:/BaiduNetdiskDownload/Dataset/bit vehicle/annotations'  # XML文件所在目录
#output_directory = 'D:/BaiduNetdiskDownload/Dataset'  # 输出TXT文件目录

#batch_convert(xml_directory, output_directory, bitvehicle_class_mapping)
#print("转换完成!")


def visualize_yolo_annotation(image_path, label_path, class_names):
    # 读取图像
    image = cv2.imread(image_path)
    img_height, img_width = image.shape[:2]

    # 读取标注
    with open(label_path, 'r') as f:
        lines = f.readlines()

    # 绘制每个边界框
    for line in lines:
        class_id, cx, cy, w, h = map(float, line.strip().split())
        class_id = int(class_id)

        # 转换为绝对坐标
        x = int((cx - w / 2) * img_width)
        y = int((cy - h / 2) * img_height)
        width = int(w * img_width)
        height = int(h * img_height)

        # 绘制矩形和类别
        color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        cv2.rectangle(image, (x, y), (x + width, y + height), color, 2)
        cv2.putText(image, class_names[class_id], (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

    # 显示图像
    cv2.imshow('Annotation', image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


# 使用示例
class_names = ['bus', 'microbus', 'minivan', 'sedan', 'suv', 'truck', 'van']
#image_path = '.jpg'
#label_path = '.txt'
#visualize_yolo_annotation(image_path, label_path, class_names)

def split_dataset(image_dir, label_dir, output_dir, train_ratio=0.8):
    """
    拆分数据集为训练集和验证集

    参数:
        image_dir: 图像目录
        label_dir: 标注目录
        output_dir: 输出根目录
        train_ratio: 训练集比例
    """
    # 创建输出目录
    os.makedirs(os.path.join(output_dir, 'images', 'train'), exist_ok=True)
    os.makedirs(os.path.join(output_dir, 'images', 'val'), exist_ok=True)
    os.makedirs(os.path.join(output_dir, 'labels', 'train'), exist_ok=True)
    os.makedirs(os.path.join(output_dir, 'labels', 'val'), exist_ok=True)

    # 获取所有图像文件名（不带扩展名）
    filenames = [os.path.splitext(f)[0] for f in os.listdir(image_dir) if f.endswith('.jpg')]
    random.shuffle(filenames)

    # 计算分割点
    split_idx = int(len(filenames) * train_ratio)
    train_files = filenames[:split_idx]
    val_files = filenames[split_idx:]

    # 复制文件
    for filename in train_files:
        # 复制图像
        shutil.copy(
            os.path.join(image_dir, filename + '.jpg'),
            os.path.join(output_dir, 'images', 'train', filename + '.jpg')
        )
        # 复制标注
        shutil.copy(
            os.path.join(label_dir, filename + '.txt'),
            os.path.join(output_dir, 'labels', 'train', filename + '.txt')
        )

    for filename in val_files:
        # 复制图像
        shutil.copy(
            os.path.join(image_dir, filename + '.jpg'),
            os.path.join(output_dir, 'images', 'val', filename + '.jpg')
        )
        # 复制标注
        shutil.copy(
            os.path.join(label_dir, filename + '.txt'),
            os.path.join(output_dir, 'labels', 'val', filename + '.txt')
        )

    print(f"数据集拆分完成: {len(train_files)} 训练样本, {len(val_files)} 验证样本")


# 使用示例
#image_directory = '/images'
#label_directory = '/labels'
#output_directory = '/BITVehicle_YOLO'
#split_dataset(image_directory, label_directory, output_directory)
