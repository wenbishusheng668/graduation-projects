from ultralytics import YOLO
import cv2
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os

class_mapping = {
                    'Bus': '巴士',
                    'Microbus': '微型巴士',
                    'Minivan': '小型货车',
                    'Sedan': '轿车',
                    'SUV': '越野车',
                    'Truck': '卡车',
                }

def train_model():
    model = YOLO('yolov8n.pt')  # 可以选择yolov8s/m/l/x等不同大小模型
    # 训练模型
    results = model.train(
        data='BITVehicle_YOLO/dataset.yaml',
        epochs=150,
        batch=32,
        imgsz=640,
        device='0',  # 使用GPU
        lr0=0.01,
        lrf=0.1,
        optimizer='AdamW',  # 可选：'SGD', 'Adam', 'AdamW'
        close_mosaic=10,  # 最后10个epoch关闭mosaic增强
        pretrained=True  # 使用预训练权重
    )
    return model


def evaluate_model(model):
    """评估模型性能"""
    metrics = model.val(
        data='BITVehicle_YOLO/dataset.yaml',
        batch=16,
        imgsz=640,
        conf=0.5,
        iou=0.6
    )
    print(f"mAP50-95: {metrics.box.map:.4f}")
    print(f"mAP50: {metrics.box.map50:.4f}")


def export_model(model):
    """导出模型为ONNX格式"""
    model.export(
        format='onnx',
        imgsz=(640, 640),
        simplify=True,
        opset=12,
        dynamic=False  # 固定输入尺寸以获得更好性能
    )


def predict_image(model, image_path, conf_threshold=0.5, save_result=False, show_result=True):
    """
    执行单张图像预测并返回结果

    参数:
        model: 加载的YOLO模型
        image_path: 图像路径
        conf_threshold: 置信度阈值
        save_result: 是否保存结果图像
        show_result: 是否显示结果图像

    返回:
        results: Ultralytics检测结果对象
    """
    try:
        # 执行预测
        results = model.predict(image_path, conf=conf_threshold)

        # 读取原始图像用于可视化
        img = cv2.imread(image_path)
        if img is None:
            raise FileNotFoundError(f"无法加载图像: {image_path}")

        # 转换为Pillow格式以支持中文
        img_pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(img_pil)

        # 加载中文字体（Windows用msyh.ttc，Linux用simhei.ttf）
        try:
            font = ImageFont.truetype("msyh.ttc", 30)  # 微软雅黑
        except:
            font = ImageFont.truetype("simhei.ttf", 30)  # 黑体

        # 打印检测结果详情
        print("\n检测结果详情:")
        print(f"{'类别':<10} | {'置信度':<8} | {'位置(x1,y1,x2,y2)':<25}")
        print("-" * 50)

        for result in results:
            boxes = result.boxes.xyxy.cpu().numpy()  # 转换为numpy数组
            confs = result.boxes.conf.cpu().numpy()
            cls_ids = result.boxes.cls.cpu().numpy().astype(int)

            names = model.names
            for box, conf, cls_id in zip(boxes, confs, cls_ids):
                label = names[cls_id]
                chinese_label = class_mapping.get(label, label)

                print(f"{label:<10} | {conf:.4f} | {box.tolist()}")

                # 在图像上绘制检测框
                x1, y1, x2, y2 = map(int, box)
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                img_pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
                draw = ImageDraw.Draw(img_pil)
                draw.text(
                    (x1, y1 - 35),  # 文字位置
                    f"{chinese_label}: {conf:.2f}",
                    font=font,
                    fill=(0, 255, 0))  # 绿色
                img = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
                #cv2.putText(img, f"{chinese_label}: {conf:.2f}", (x1, y1 - 10),cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)  显示英文字体时使用



        # 保存结果
        if save_result:
            output_path = image_path.replace(".jpg", "_result.jpg")
            cv2.imwrite(output_path, img)
            print(f"\n结果已保存至: {output_path}")

        # 显示结果
        if show_result:
            cv2.imshow("Detection Results", img)
            cv2.waitKey(0)
            cv2.destroyAllWindows()

        return results

    except Exception as e:
        print(f"预测过程中发生错误: {str(e)}")
        return None


if __name__ == '__main__':


    # 1. 训练模型
    trained_model = train_model()

    # 2. 加载最佳模型（可选）
    # trained_model = YOLO('.pt')

    # 3. 评估模型
    evaluate_model(trained_model)

    # 4. 导出模型
    export_model(trained_model)
    '''
    # 5. 执行预测
    #选择图片路径
    test_image = '.jpg'     
    if not os.path.exists(test_image):
        print(f"错误: 图片不存在 {test_image}")
        background = None 
        
    predict_image(trained_model, test_image)
    '''
