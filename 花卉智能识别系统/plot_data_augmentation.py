# plot_data_augmentation.py
# -*- coding: utf-8 -*-

"""
生成论文图4-3：数据增强效果对比图
展示原图与经过不同增强处理后的图片对比
"""

import torch
from torchvision import transforms
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib
import random
from pathlib import Path

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei'] 
matplotlib.rcParams['axes.unicode_minus'] = False

def plot_augmentation_samples():
    # 1. 寻找一张示例图片
    train_dir = Path("flower_data/train")
    sample_img_path = None
    for class_folder in train_dir.iterdir():
        if class_folder.is_dir():
            imgs = list(class_folder.glob("*.jpg"))
            if imgs:
                sample_img_path = imgs[0]
                break
    
    if not sample_img_path:
        print("错误: 未在 flower_data/train 目录下找到图片")
        return

    # 2. 加载原始图片
    original_img = Image.open(sample_img_path).convert("RGB")
    
    # 3. 定义增强变换 (模拟训练时的 transforms)
    # 注意：为了演示效果，这里固定一些随机种子或使用确定性较强的变换
    augmentations = {
        "原始图像 (Original)": transforms.Compose([
            transforms.Resize((224, 224)),
        ]),
        "随机裁剪 (Random Resized Crop)": transforms.Compose([
            transforms.RandomResizedCrop(224, scale=(0.8, 1.0)),
        ]),
        "水平翻转 (Horizontal Flip)": transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.RandomHorizontalFlip(p=1.0), # 强制翻转以展示效果
        ]),
        "颜色抖动 (Color Jitter)": transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3, hue=0.1),
        ]),
        "随机旋转 (Random Rotation)": transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.RandomRotation(degrees=15),
        ]),
        "综合增强 (Combined)": transforms.Compose([
            transforms.RandomResizedCrop(224, scale=(0.8, 1.0)),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.ColorJitter(brightness=0.2, contrast=0.2),
        ])
    }

    # 4. 绘图
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes = axes.ravel()
    
    titles = list(augmentations.keys())
    
    for i, (title, transform) in enumerate(augmentations.items()):
        # 对原图应用变换
        aug_img = transform(original_img)
        
        axes[i].imshow(aug_img)
        axes[i].set_title(title, fontsize=12, fontweight='bold')
        axes[i].axis('off')

    # 隐藏最后一个多余的子图（如果有的话，这里正好6个）
    plt.suptitle('图4-3 数据增强效果对比示意图', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    
    # 保存图片
    output_path = "outputs/fig4-3_data_augmentation.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"[OK] 图4-3 已保存至: {output_path}")

if __name__ == "__main__":
    plot_augmentation_samples()
