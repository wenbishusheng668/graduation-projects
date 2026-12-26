# plot_gradcam_samples.py
# -*- coding: utf-8 -*-

"""
生成论文图6-4：Grad-CAM 可解释性分析图
选取三张典型图片展示模型关注区域
"""

import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import cv2
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from pathlib import Path

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei'] 
matplotlib.rcParams['axes.unicode_minus'] = False

class GradCAM:
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
        # 注册钩子
        def forward_hook(module, input, output):
            self.activations = output
            
        def backward_hook(module, grad_in, grad_out):
            self.gradients = grad_out[0]
            
        self.target_layer.register_forward_hook(forward_hook)
        self.target_layer.register_backward_hook(backward_hook)
        
    def generate_cam(self, input_tensor, class_idx=None):
        self.model.eval()
        input_tensor.requires_grad = True
        
        # 前向传播
        output = self.model(input_tensor)
        if class_idx is None:
            class_idx = output.argmax(dim=1).item()
            
        # 反向传播
        self.model.zero_grad()
        one_hot = torch.zeros_like(output)
        one_hot[0, class_idx] = 1
        output.backward(gradient=one_hot, retain_graph=True)
        
        # 计算 CAM
        pooled_gradients = torch.mean(self.gradients, dim=[0, 2, 3])
        activations = self.activations.squeeze(0)
        
        for i in range(activations.size(0)):
            activations[i, :, :] *= pooled_gradients[i]
            
        heatmap = torch.mean(activations, dim=0).detach().cpu()
        heatmap = torch.relu(heatmap)
        heatmap /= torch.max(heatmap) + 1e-8
        
        return heatmap.numpy(), class_idx

def load_model():
    """加载训练好的 ResNet50 模型"""
    ckpt_path = "outputs/resnet50/best_model_resnet50.pt"
    if not Path(ckpt_path).exists():
        print(f"错误: 未找到模型文件 {ckpt_path}")
        return None
        
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # 使用 model_zoo 中的 build_model 确保架构一致
    import sys
    sys.path.append('.')
    from model_zoo import build_model
    
    # 先加载 checkpoint 获取类别数
    ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
    num_classes = len(ckpt['class_to_idx'])
    
    # 构建模型
    model = build_model(backbone="resnet50", num_classes=num_classes)
    model.load_state_dict(ckpt['model'])
    model = model.to(device)
    model.eval()
    
    return model, device

def process_image(img_path, device):
    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    img = Image.open(img_path).convert("RGB")
    tensor = transform(img).unsqueeze(0).to(device)
    return img, tensor

def plot_gradcam_triplet(model, device, img_paths, titles, output_path):
    cam_extractor = GradCAM(model, model.layer4[-1].conv3)
    
    fig, axes = plt.subplots(3, 3, figsize=(15, 15))
    
    for i, (img_path, title) in enumerate(zip(img_paths, titles)):
        if not Path(img_path).exists():
            continue
            
        original_img, input_tensor = process_image(img_path, device)
        heatmap, pred_class = cam_extractor.generate_cam(input_tensor)
        
        # 调整 heatmap 尺寸
        img_np = np.array(original_img)
        heatmap_resized = cv2.resize(heatmap, (img_np.shape[1], img_np.shape[0]))
        
        # 归一化并着色
        heatmap_norm = np.uint8(255 * heatmap_resized)
        heatmap_color = cv2.applyColorMap(heatmap_norm, cv2.COLORMAP_JET)
        heatmap_color = cv2.cvtColor(heatmap_color, cv2.COLOR_BGR2RGB)
        
        # 叠加
        overlay = 0.6 * img_np + 0.4 * heatmap_color
        
        # 绘图
        axes[i, 0].imshow(img_np)
        axes[i, 0].set_title(f"{title} (原图)", fontsize=11)
        axes[i, 0].axis('off')
        
        axes[i, 1].imshow(heatmap_color)
        axes[i, 1].set_title(f"Grad-CAM 热力图", fontsize=11)
        axes[i, 1].axis('off')
        
        axes[i, 2].imshow(np.uint8(overlay))
        axes[i, 2].set_title(f"预测结果: Class {pred_class}", fontsize=11)
        axes[i, 2].axis('off')
        
    plt.suptitle('图6-4 ResNet50 Grad-CAM 热力图可视化效果', fontsize=16, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"[OK] 图6-4 已保存至: {output_path}")

if __name__ == "__main__":
    # 1. 加载模型
    model, device = load_model()
    if model is None:
        exit()
        
    # 2. 选取三张测试集图片 (请根据实际路径修改，这里假设 test 目录下有子文件夹或直接用图片)
    # 为了演示，我们从 train 目录找三张不同的花，因为 test 目录结构可能不同
    sample_paths = []
    targets = ["1", "51", "74"] # 随便选三个类别ID
    
    for tid in targets:
        p = Path(f"flower_data/train/{tid}")
        if p.exists():
            imgs = list(p.glob("*.jpg"))
            if imgs:
                sample_paths.append(str(imgs[0]))
                
    if len(sample_paths) < 3:
        print("警告: 未找到足够的示例图片，请检查 flower_data 目录")
    else:
        plot_gradcam_triplet(
            model, 
            device, 
            sample_paths[:3], 
            ["案例1: 粉报春", "案例2: 雏菊", "案例3: 玫瑰"],
            "outputs/fig6-4_gradcam_visualization.png"
        )
