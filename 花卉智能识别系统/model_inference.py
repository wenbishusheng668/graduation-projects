# -*- coding: utf-8 -*-
"""
模型推理模块
负责加载模型、预处理图片、执行预测
"""

import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image
import numpy as np
import time
from pathlib import Path
from typing import Dict, List, Tuple
from model_zoo import build_model


class FlowerClassifier:
    """花卉分类器（支持多模型）"""
    
    def __init__(self):
        self.models = {}
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"[INFO] 使用设备: {self.device}")
        
        # 图像预处理
        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])
        
        # 类别映射（从数据集加载）
        self.class_to_idx = {}
        self.idx_to_class = {}
    
    def load_model(self, backbone: str, ckpt_path: str) -> bool:
        """加载指定模型"""
        try:
            if not Path(ckpt_path).exists():
                print(f"[WARNING] 模型文件不存在: {ckpt_path}")
                return False
            
            # 加载 checkpoint
            ckpt = torch.load(ckpt_path, map_location=self.device, weights_only=False)
            
            # 构建模型
            num_classes = len(ckpt['class_to_idx'])
            model = build_model(backbone=backbone, num_classes=num_classes)
            model.load_state_dict(ckpt['model'], strict=True)
            model = model.to(self.device)
            model.eval()
            
            # 保存模型和类别映射
            self.models[backbone] = {
                'model': model,
                'class_to_idx': ckpt['class_to_idx'],
                'idx_to_class': {v: k for k, v in ckpt['class_to_idx'].items()}
            }
            
            print(f"[OK] 模型加载成功: {backbone}")
            return True
            
        except Exception as e:
            print(f"[ERROR] 模型加载失败 ({backbone}): {e}")
            return False
    
    def load_all_models(self, models_config: List[Dict]):
        """批量加载所有模型"""
        print("\n🔄 正在加载模型...")
        for config in models_config:
            backbone = config['backbone_name']
            ckpt_path = config['ckpt_path']
            self.load_model(backbone, ckpt_path)
        print(f"✅ 已加载 {len(self.models)} 个模型\n")
    
    def predict(self, image: Image.Image, backbone: str = "resnet50", top_k: int = 5) -> Dict:
        """
        单图预测
        
        Args:
            image: PIL Image 对象
            backbone: 使用的模型名称
            top_k: 返回 Top-K 结果
        
        Returns:
            包含预测结果的字典
        """
        if backbone not in self.models:
            raise ValueError(f"模型 {backbone} 未加载")
        
        model_info = self.models[backbone]
        model = model_info['model']
        idx_to_class = model_info['idx_to_class']
        
        # 预处理
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)
        
        # 推理
        start_time = time.time()
        with torch.no_grad():
            logits = model(input_tensor)[0]
            probabilities = torch.softmax(logits, dim=0)
        inference_time = (time.time() - start_time) * 1000  # 转换为毫秒
        
        # 获取 Top-K
        top_probs, top_indices = torch.topk(probabilities, min(top_k, len(probabilities)))
        
        # 构建结果
        results = []
        for prob, idx in zip(top_probs.cpu().numpy(), top_indices.cpu().numpy()):
            class_id_str = idx_to_class[int(idx)]
            class_id = int(class_id_str)
            results.append({
                'class_id': class_id,
                'probability': float(prob),
                'rank': len(results) + 1
            })
        
        return {
            'backbone': backbone,
            'inference_time_ms': round(inference_time, 2),
            'predictions': results,
            'top1_class_id': results[0]['class_id'],
            'top1_confidence': results[0]['probability']
        }
    
    def predict_batch(self, images: List[Image.Image], backbone: str = "resnet50") -> List[Dict]:
        """批量预测"""
        results = []
        for i, img in enumerate(images):
            try:
                result = self.predict(img, backbone, top_k=1)
                result['image_index'] = i
                results.append(result)
            except Exception as e:
                print(f"[ERROR] 第 {i+1} 张图片预测失败: {e}")
                results.append({
                    'image_index': i,
                    'error': str(e)
                })
        return results
    
    def get_available_models(self) -> List[str]:
        """获取已加载的模型列表"""
        return list(self.models.keys())
    
    def extract_features(self, image: Image.Image, backbone: str = "resnet50") -> np.ndarray:
        """提取图像特征向量（用于图像检索）"""
        if backbone not in self.models:
            raise ValueError(f"模型 {backbone} 未加载")
        
        model_info = self.models[backbone]
        model = model_info['model']
        
        # 根据模型类型选择特征提取层
        if backbone == "resnet50":
            # 移除最后的全连接层
            features_model = nn.Sequential(*list(model.children())[:-1])
        elif backbone == "desnet101":
            features_model = nn.Sequential(
                model.features,
                nn.ReLU(inplace=True),
                nn.AdaptiveAvgPool2d((1, 1))
            )
        elif backbone == "vgg16":
            features_model = model.features
        else:
            raise ValueError(f"不支持的模型: {backbone}")
        
        # 提取特征
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)
        with torch.no_grad():
            features = features_model(input_tensor)
            features = features.view(features.size(0), -1)
        
        # L2 归一化
        features_np = features.cpu().numpy()
        norms = np.linalg.norm(features_np, axis=1, keepdims=True)
        features_normalized = features_np / (norms + 1e-8)
        
        return features_normalized[0]


# 全局分类器实例
classifier = FlowerClassifier()
