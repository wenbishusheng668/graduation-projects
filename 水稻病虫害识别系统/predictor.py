"""
水稻病虫害识别系统 - 模型预测模块
加载训练好的模型进行图片识别
"""

import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image
import numpy as np
import time
import os

# 导入模型定义
import importlib.util
spec = importlib.util.spec_from_file_location("models", "03_models.py")
models_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(models_module)
ResNetModel = models_module.ResNetModel
EfficientNetModel = models_module.EfficientNetModel
MobileNetModel = models_module.MobileNetModel


class RiceDiseasePredictor:
    """水稻病虫害预测器"""
    
    def __init__(self, model_path='best_model.pth', device=None, model_type='auto'):
        """
        初始化预测器
        
        Args:
            model_path: 模型权重文件路径
            device: 设备 ('cuda' 或 'cpu')
            model_type: 模型类型 ('auto', 'resnet', 'efficientnet', 'mobilenet')
                       'auto' 会根据文件名自动判断
        """
        self.device = device or torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model_path = model_path
        self.model_type = model_type
        
        # 类别名称映射
        self.class_names = {
            0: 'Rice Brown Spot',
            1: 'Rice Healthy',
            2: 'Rice Leaf Blast',
            3: 'Rice Neck Blast'
        }
        
        self.class_names_cn = {
            'Rice Brown Spot': '稻褐斑病',
            'Rice Healthy': '健康水稻',
            'Rice Leaf Blast': '叶瘟',
            'Rice Neck Blast': '颈瘟'
        }
        
        # 加载模型
        self.model = self._load_model()
        
        # 图像预处理
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
        
        print(f"[OK] 预测器初始化成功！设备: {self.device}")
    
    def _load_model(self):
        """加载训练好的模型"""
        try:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"模型文件不存在: {self.model_path}")
            
            # 自动判断模型类型
            if self.model_type == 'auto':
                if 'efficientnet' in self.model_path.lower():
                    model_type = 'efficientnet'
                elif 'mobilenet' in self.model_path.lower():
                    model_type = 'mobilenet'
                else:
                    model_type = 'resnet'
            else:
                model_type = self.model_type
            
            # 加载checkpoint
            checkpoint = torch.load(self.model_path, map_location=self.device)
            
            # 根据类型创建模型
            if model_type == 'efficientnet':
                model = EfficientNetModel(num_classes=4, pretrained=False)
                model_name = 'EfficientNet-B0'
            elif model_type == 'mobilenet':
                model = MobileNetModel(num_classes=4, pretrained=False)
                model_name = 'MobileNetV2'
            else:
                model = ResNetModel(num_classes=4, pretrained=False)
                model_name = 'ResNet18'
            
            # 加载权重
            model.load_state_dict(checkpoint['model_state_dict'])
            model.to(self.device)
            model.eval()
            
            val_acc = checkpoint.get('val_acc', 0)
            print(f"[OK] 模型加载成功！")
            print(f"   模型类型: {model_name}")
            print(f"   验证准确率: {val_acc:.2f}%")
            
            return model
            
        except Exception as e:
            print(f"[ERROR] 模型加载失败: {e}")
            raise
    
    def predict_image(self, image_path, return_processing_time=True):
        """
        预测单张图片
        
        Args:
            image_path: 图片路径或PIL Image对象
            return_processing_time: 是否返回处理时间
        
        Returns:
            预测结果字典
        """
        start_time = time.time()
        
        try:
            # 加载图片
            if isinstance(image_path, str):
                image = Image.open(image_path).convert('RGB')
            else:
                image = image_path.convert('RGB')
            
            original_size = f"{image.width}x{image.height}"
            
            # 预处理
            input_tensor = self.transform(image).unsqueeze(0).to(self.device)
            
            # 推理
            with torch.no_grad():
                outputs = self.model(input_tensor)
                probabilities = torch.softmax(outputs, dim=1)[0]
                predicted_idx = torch.argmax(probabilities).item()
                confidence = probabilities[predicted_idx].item()
            
            # 构建结果
            predicted_class = self.class_names[predicted_idx]
            predicted_class_cn = self.class_names_cn[predicted_class]
            
            # 所有类别的概率
            all_probabilities = {
                self.class_names[i]: float(probabilities[i]) 
                for i in range(len(self.class_names))
            }
            
            processing_time = time.time() - start_time
            
            result = {
                'success': True,
                'predicted_class': predicted_class,
                'predicted_class_cn': predicted_class_cn,
                'confidence': confidence,
                'probabilities': all_probabilities,
                'original_size': original_size,
                'processing_time': processing_time if return_processing_time else None
            }
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def predict_batch(self, image_paths):
        """
        批量预测
        
        Args:
            image_paths: 图片路径列表
        
        Returns:
            预测结果列表
        """
        results = []
        for img_path in image_paths:
            result = self.predict_image(img_path)
            results.append(result)
        
        return results
    
    def get_prediction_summary(self, result):
        """
        获取预测结果摘要（用于显示）
        
        Args:
            result: 预测结果字典
        
        Returns:
            摘要字符串
        """
        if not result['success']:
            return f"预测失败: {result.get('error', '未知错误')}"
        
        summary = f"""
预测结果:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
病害类型: {result['predicted_class_cn']} ({result['predicted_class']})
置信度: {result['confidence']:.2%}
处理时间: {result['processing_time']:.3f}秒
原始尺寸: {result['original_size']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

各类别概率:
"""
        
        for class_name, prob in sorted(result['probabilities'].items(), 
                                       key=lambda x: x[1], reverse=True):
            cn_name = self.class_names_cn[class_name]
            bar = '█' * int(prob * 30)
            summary += f"  {cn_name:10s}: {prob:6.2%} {bar}\n"
        
        return summary


# 测试预测功能
if __name__ == '__main__':
    print("=" * 70)
    print("预测器测试")
    print("=" * 70)
    
    # 创建预测器
    predictor = RiceDiseasePredictor(model_path='best_model.pth')
    
    # 如果有测试图片，可以取消注释进行测试
    # test_image = 'path/to/test/image.jpg'
    # result = predictor.predict_image(test_image)
    # print(predictor.get_prediction_summary(result))
    
    print("\n[OK] 预测器测试完成！")
    print("提示: 准备就绪，可以进行图片识别")
