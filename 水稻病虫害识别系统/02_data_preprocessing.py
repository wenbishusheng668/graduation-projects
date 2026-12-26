"""
水稻病虫害识别系统 - 数据预处理与数据加载
创建DataLoader用于模型训练
"""

import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

import torch
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms
from datasets import load_dataset
from PIL import Image
import numpy as np


class RiceDiseaseDataset(Dataset):
    """水稻病虫害数据集"""
    
    def __init__(self, dataset_split, transform=None):
        """
        初始化数据集
        
        Args:
            dataset_split: HuggingFace数据集的一个split (train/test/validation)
            transform: 图像变换
        """
        self.dataset = dataset_split
        self.transform = transform
        
        # 类别名称
        self.class_names = {
            0: 'Rice Brown Spot',
            1: 'Rice Healthy',
            2: 'Rice Leaf Blast',
            3: 'Rice Neck Blast'
        }
        
        self.num_classes = 4
    
    def __len__(self):
        return len(self.dataset)
    
    def __getitem__(self, idx):
        # 获取图像和标签
        example = self.dataset[idx]
        image = example['image']
        label = example['label']
        
        # 确保图像是RGB模式
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # 应用数据增强/变换
        if self.transform:
            image = self.transform(image)
        
        return image, label


def get_transforms(mode='train', img_size=224):
    """
    获取数据变换
    
    Args:
        mode: 'train' 或 'val/test'
        img_size: 图像大小
    
    Returns:
        transforms.Compose对象
    """
    if mode == 'train':
        # 训练集的数据增强
        return transforms.Compose([
            transforms.Resize((img_size, img_size)),
            transforms.RandomHorizontalFlip(p=0.5),  # 随机水平翻转
            transforms.RandomVerticalFlip(p=0.2),    # 随机垂直翻转
            transforms.RandomRotation(degrees=15),   # 随机旋转
            transforms.ColorJitter(                  # 颜色抖动
                brightness=0.2,
                contrast=0.2,
                saturation=0.2,
                hue=0.1
            ),
            transforms.RandomAffine(                 # 随机仿射变换
                degrees=0,
                translate=(0.1, 0.1),
                scale=(0.9, 1.1)
            ),
            transforms.ToTensor(),                   # 转换为tensor
            transforms.Normalize(                    # 标准化
                mean=[0.485, 0.456, 0.406],          # ImageNet均值
                std=[0.229, 0.224, 0.225]            # ImageNet标准差
            )
        ])
    else:
        # 验证集/测试集的变换（仅基本处理）
        return transforms.Compose([
            transforms.Resize((img_size, img_size)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])


def create_dataloaders(batch_size=32, img_size=224, val_ratio=0.2, num_workers=0):
    """
    创建训练集和验证集的DataLoader
    
    Args:
        batch_size: 批次大小
        img_size: 图像大小
        val_ratio: 验证集比例
        num_workers: 数据加载线程数
    
    Returns:
        train_loader, val_loader, class_names, num_classes
    """
    print("=" * 70)
    print("创建数据加载器")
    print("=" * 70)
    
    # 加载原始数据集
    print("\n正在加载数据集...")
    ds = load_dataset("Subh775/Rice-Disease-Augmented")
    train_ds = ds['train']
    
    # 划分训练集和验证集
    from sklearn.model_selection import train_test_split
    
    # 获取所有索引
    indices = list(range(len(train_ds)))
    labels = [train_ds[i]['label'] for i in indices]
    
    # 分层抽样
    train_indices, val_indices = train_test_split(
        indices, 
        test_size=val_ratio, 
        stratify=labels,
        random_state=42
    )
    
    # 创建子数据集
    train_subset = train_ds.select(train_indices)
    val_subset = train_ds.select(val_indices)
    
    print(f"\n训练集大小: {len(train_subset)}")
    print(f"验证集大小: {len(val_subset)}")
    
    # 创建数据集对象
    train_dataset = RiceDiseaseDataset(
        train_subset, 
        transform=get_transforms(mode='train', img_size=img_size)
    )
    
    val_dataset = RiceDiseaseDataset(
        val_subset, 
        transform=get_transforms(mode='val', img_size=img_size)
    )
    
    # 创建DataLoader
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=True,  # 加速GPU数据传输
        drop_last=True    # 丢弃最后一个不完整的batch
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True
    )
    
    class_names = train_dataset.class_names
    num_classes = train_dataset.num_classes
    
    print(f"\n[OK] 数据加载器创建成功！")
    print(f"  - Batch size: {batch_size}")
    print(f"  - Image size: {img_size}x{img_size}")
    print(f"  - Num classes: {num_classes}")
    print(f"  - Training batches: {len(train_loader)}")
    print(f"  - Validation batches: {len(val_loader)}")
    
    return train_loader, val_loader, class_names, num_classes


def test_dataloader():
    """测试数据加载器"""
    print("\n测试数据加载器...\n")
    
    # 创建数据加载器
    train_loader, val_loader, class_names, num_classes = create_dataloaders(
        batch_size=8,
        img_size=224,
        val_ratio=0.2
    )
    
    # 测试训练集
    print("\n从训练集获取一个batch:")
    images, labels = next(iter(train_loader))
    print(f"  Images shape: {images.shape}")
    print(f"  Labels shape: {labels.shape}")
    print(f"  Labels: {labels.tolist()}")
    print(f"  Class names: {[class_names[l.item()] for l in labels]}")
    
    # 测试验证集
    print("\n从验证集获取一个batch:")
    images, labels = next(iter(val_loader))
    print(f"  Images shape: {images.shape}")
    print(f"  Labels shape: {labels.shape}")
    
    print("\n✓ 数据加载器测试通过！")
    
    return train_loader, val_loader, class_names, num_classes


if __name__ == '__main__':
    train_loader, val_loader, class_names, num_classes = test_dataloader()
