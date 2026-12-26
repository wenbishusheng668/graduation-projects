"""
水稻病虫害识别系统 - 模型定义
包含自定义CNN模型和基于迁移学习的预训练模型
"""

import torch
import torch.nn as nn
import torchvision.models as models


class SimpleCNN(nn.Module):
    """
    自定义简单CNN模型
    适合从头开始训练，理解CNN基本原理
    """
    
    def __init__(self, num_classes=4):
        super(SimpleCNN, self).__init__()
        
        # 第一个卷积块
        self.conv_block1 = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            nn.Dropout2d(0.25)
        )
        
        # 第二个卷积块
        self.conv_block2 = nn.Sequential(
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.Conv2d(64, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            nn.Dropout2d(0.25)
        )
        
        # 第三个卷积块
        self.conv_block3 = nn.Sequential(
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.Conv2d(128, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            nn.Dropout2d(0.25)
        )
        
        # 全连接层
        self.fc_block = nn.Sequential(
            nn.Flatten(),
            nn.Linear(128 * 28 * 28, 512),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5),
            nn.Linear(256, num_classes)
        )
    
    def forward(self, x):
        x = self.conv_block1(x)
        x = self.conv_block2(x)
        x = self.conv_block3(x)
        x = self.fc_block(x)
        return x


class ResNetModel(nn.Module):
    """
    基于ResNet18的迁移学习模型
    使用预训练权重，适合小数据集
    """
    
    def __init__(self, num_classes=4, pretrained=True):
        super(ResNetModel, self).__init__()
        
        # 加载预训练的ResNet18
        self.resnet = models.resnet18(weights=models.ResNet18_Weights.DEFAULT if pretrained else None)
        
        # 冻结前面的层（可选）
        # for param in self.resnet.parameters():
        #     param.requires_grad = False
        
        # 替换最后的全连接层
        num_features = self.resnet.fc.in_features
        self.resnet.fc = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(num_features, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes)
        )
    
    def forward(self, x):
        return self.resnet(x)


class EfficientNetModel(nn.Module):
    """
    基于EfficientNet-B0的迁移学习模型
    参数量少，性能好
    """
    
    def __init__(self, num_classes=4, pretrained=True):
        super(EfficientNetModel, self).__init__()
        
        # 加载预训练的EfficientNet-B0
        self.efficientnet = models.efficientnet_b0(
            weights=models.EfficientNet_B0_Weights.DEFAULT if pretrained else None
        )
        
        # 替换分类器
        num_features = self.efficientnet.classifier[1].in_features
        self.efficientnet.classifier = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(num_features, num_classes)
        )
    
    def forward(self, x):
        return self.efficientnet(x)


class MobileNetModel(nn.Module):
    """
    基于MobileNetV2的轻量级模型
    适合部署到移动设备
    """
    
    def __init__(self, num_classes=4, pretrained=True):
        super(MobileNetModel, self).__init__()
        
        # 加载预训练的MobileNetV2
        self.mobilenet = models.mobilenet_v2(
            weights=models.MobileNet_V2_Weights.DEFAULT if pretrained else None
        )
        
        # 替换分类器
        num_features = self.mobilenet.classifier[1].in_features
        self.mobilenet.classifier = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(num_features, num_classes)
        )
    
    def forward(self, x):
        return self.mobilenet(x)


def get_model(model_name='resnet', num_classes=4, pretrained=True):
    """
    获取模型实例
    
    Args:
        model_name: 模型名称 ('simple_cnn', 'resnet', 'efficientnet', 'mobilenet')
        num_classes: 类别数
        pretrained: 是否使用预训练权重
    
    Returns:
        模型实例
    """
    models_dict = {
        'simple_cnn': lambda: SimpleCNN(num_classes=num_classes),
        'resnet': lambda: ResNetModel(num_classes=num_classes, pretrained=pretrained),
        'efficientnet': lambda: EfficientNetModel(num_classes=num_classes, pretrained=pretrained),
        'mobilenet': lambda: MobileNetModel(num_classes=num_classes, pretrained=pretrained)
    }
    
    if model_name not in models_dict:
        raise ValueError(f"Unknown model: {model_name}. Choose from {list(models_dict.keys())}")
    
    model = models_dict[model_name]()
    
    # 打印模型信息
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    
    print(f"\n模型: {model_name.upper()}")
    print(f"  总参数量: {total_params:,}")
    print(f"  可训练参数: {trainable_params:,}")
    
    return model


if __name__ == '__main__':
    print("=" * 70)
    print("模型测试")
    print("=" * 70)
    
    # 测试所有模型
    model_names = ['simple_cnn', 'resnet', 'efficientnet', 'mobilenet']
    
    for model_name in model_names:
        print(f"\n{'-' * 70}")
        print(f"测试模型: {model_name}")
        print('-' * 70)
        
        try:
            model = get_model(model_name=model_name, num_classes=4, pretrained=False)
            
            # 创建一个dummy输入
            dummy_input = torch.randn(1, 3, 224, 224)
            
            # 前向传播
            output = model(dummy_input)
            print(f"  输入形状: {dummy_input.shape}")
            print(f"  输出形状: {output.shape}")
            print(f"  ✓ 模型测试通过")
            
        except Exception as e:
            print(f"  ✗ 模型测试失败: {e}")
    
    print("\n" + "=" * 70)
    print("所有模型测试完成！")
    print("=" * 70)
