import os
import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

def get_data_loaders(data_dir, batch_size=32, image_size=224):
    """
    创建训练集和验证集的 DataLoader
    
    参数:
    - data_dir: 数据集根目录，应包含 'train' 和 'val' 子目录
    - batch_size: 每个批次的大小
    - image_size: 输入模型的图像尺寸 (ResNet50 默认为 224x224)
    
    返回:
    - train_loader: 训练集数据加载器
    - val_loader: 验证集数据加载器
    - class_names: 类别名称列表
    """
    
    # 定义 ImageNet 的均值和标准差，用于标准化
    IMAGENET_MEAN = [0.485, 0.456, 0.406]
    IMAGENET_STD = [0.229, 0.224, 0.225]

    # 训练集的数据增强策略
    train_transforms = transforms.Compose([
        transforms.RandomResizedCrop(image_size),  # 随机裁剪并缩放到指定尺寸
        transforms.RandomHorizontalFlip(),         # 随机水平翻转
        transforms.ToTensor(),                     # 转换为 Tensor
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD)  # 标准化
    ])

    # 验证集仅做基本的缩放和标准化，不做增强
    val_transforms = transforms.Compose([
        transforms.Resize(256),                    # 先缩放到稍大尺寸
        transforms.CenterCrop(image_size),         # 中心裁剪
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD)
    ])

    # 加载数据集
    train_dataset = datasets.ImageFolder(os.path.join(data_dir, 'train'), transform=train_transforms)
    val_dataset = datasets.ImageFolder(os.path.join(data_dir, 'val'), transform=val_transforms)

    # 创建 DataLoader
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=4, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=4, pin_memory=True)

    class_names = train_dataset.classes
    
    print(f"✅ 数据加载完成！")
    print(f"   - 训练集样本数: {len(train_dataset)}")
    print(f"   - 验证集样本数: {len(val_dataset)}")
    print(f"   - 类别数量: {len(class_names)}")
    print(f"   - 类别名称: {class_names}")

    return train_loader, val_loader, class_names
