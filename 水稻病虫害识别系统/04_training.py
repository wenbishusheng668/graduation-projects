"""
水稻病虫害识别系统 - 模型训练
包含完整的训练流程、评估和可视化
"""

import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import ReduceLROnPlateau, CosineAnnealingLR
import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm
import time
import json
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns

import sys
import importlib.util

# 动态导入模块
spec = importlib.util.spec_from_file_location("data_preprocessing", "02_data_preprocessing.py")
data_preprocessing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(data_preprocessing)
create_dataloaders = data_preprocessing.create_dataloaders

spec2 = importlib.util.spec_from_file_location("models", "03_models.py")
models_module = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(models_module)
get_model = models_module.get_model


class Trainer:
    """模型训练器"""
    
    def __init__(self, model, train_loader, val_loader, class_names, device='cuda'):
        """
        初始化训练器
        
        Args:
            model: 模型实例
            train_loader: 训练数据加载器
            val_loader: 验证数据加载器
            class_names: 类别名称字典
            device: 设备 ('cuda' 或 'cpu')
        """
        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.class_names = class_names
        self.device = device
        
        # 训练历史记录
        self.history = {
            'train_loss': [],
            'val_loss': [],
            'train_acc': [],
            'val_acc': []
        }
        
        # 最佳模型保存路径
        self.best_model_path = 'best_model.pth'
        self.best_val_acc = 0.0
    
    def train_epoch(self, optimizer, criterion, epoch, total_epochs):
        """训练一个epoch"""
        self.model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        
        progress_bar = tqdm(self.train_loader, desc=f'Epoch {epoch+1}/{total_epochs} [Train]')
        
        for images, labels in progress_bar:
            images, labels = images.to(self.device), labels.to(self.device)
            
            # 前向传播
            optimizer.zero_grad()
            outputs = self.model(images)
            loss = criterion(outputs, labels)
            
            # 反向传播
            loss.backward()
            optimizer.step()
            
            # 统计
            running_loss += loss.item() * images.size(0)
            _, predicted = torch.max(outputs, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            
            # 更新进度条
            progress_bar.set_postfix({
                'loss': f'{loss.item():.4f}',
                'acc': f'{100.*correct/total:.2f}%'
            })
        
        epoch_loss = running_loss / total
        epoch_acc = 100. * correct / total
        
        return epoch_loss, epoch_acc
    
    def validate(self, criterion):
        """验证模型"""
        self.model.eval()
        running_loss = 0.0
        correct = 0
        total = 0
        
        all_preds = []
        all_labels = []
        
        with torch.no_grad():
            for images, labels in tqdm(self.val_loader, desc='Validating'):
                images, labels = images.to(self.device), labels.to(self.device)
                
                outputs = self.model(images)
                loss = criterion(outputs, labels)
                
                running_loss += loss.item() * images.size(0)
                _, predicted = torch.max(outputs, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()
                
                all_preds.extend(predicted.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        epoch_loss = running_loss / total
        epoch_acc = 100. * correct / total
        
        return epoch_loss, epoch_acc, all_preds, all_labels
    
    def train(self, epochs=20, learning_rate=0.001, weight_decay=1e-4, scheduler_type='reduce_lr'):
        """
        完整训练流程
        
        Args:
            epochs: 训练轮数
            learning_rate: 学习率
            weight_decay: 权重衰减
            scheduler_type: 学习率调度器类型 ('reduce_lr' 或 'cosine')
        """
        print("\n" + "=" * 70)
        print("开始训练")
        print("=" * 70)
        
        # 定义损失函数和优化器
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(self.model.parameters(), lr=learning_rate, weight_decay=weight_decay)
        
        # 学习率调度器
        if scheduler_type == 'reduce_lr':
            scheduler = ReduceLROnPlateau(optimizer, mode='max', factor=0.5, patience=3, verbose=True)
        else:
            scheduler = CosineAnnealingLR(optimizer, T_max=epochs)
        
        start_time = time.time()
        
        for epoch in range(epochs):
            print(f"\n{'='*70}")
            print(f"Epoch {epoch+1}/{epochs}")
            print('='*70)
            
            # 训练
            train_loss, train_acc = self.train_epoch(optimizer, criterion, epoch, epochs)
            
            # 验证
            val_loss, val_acc, val_preds, val_labels = self.validate(criterion)
            
            # 更新学习率
            if scheduler_type == 'reduce_lr':
                scheduler.step(val_acc)
            else:
                scheduler.step()
            
            # 记录历史
            self.history['train_loss'].append(train_loss)
            self.history['val_loss'].append(val_loss)
            self.history['train_acc'].append(train_acc)
            self.history['val_acc'].append(val_acc)
            
            # 打印结果
            print(f"\nTrain Loss: {train_loss:.4f} | Train Acc: {train_acc:.2f}%")
            print(f"Val Loss:   {val_loss:.4f} | Val Acc:   {val_acc:.2f}%")
            
            # 保存最佳模型
            if val_acc > self.best_val_acc:
                self.best_val_acc = val_acc
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': self.model.state_dict(),
                    'optimizer_state_dict': optimizer.state_dict(),
                    'val_acc': val_acc,
                    'class_names': self.class_names
                }, self.best_model_path)
                print(f"✓ 保存最佳模型 (Val Acc: {val_acc:.2f}%)")
        
        training_time = time.time() - start_time
        print(f"\n{'='*70}")
        print(f"训练完成！")
        print(f"总耗时: {training_time/60:.2f} 分钟")
        print(f"最佳验证准确率: {self.best_val_acc:.2f}%")
        print(f"{'='*70}")
        
        # 绘制训练曲线
        self.plot_training_history()
        
        # 生成分类报告
        self.generate_classification_report(val_preds, val_labels)
        
        # 绘制混淆矩阵
        self.plot_confusion_matrix(val_preds, val_labels)
        
        # 保存训练历史JSON
        self.save_training_history_json()
    
    def plot_training_history(self):
        """绘制训练历史曲线"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        # 损失曲线
        ax1.plot(self.history['train_loss'], label='Train Loss', linewidth=2)
        ax1.plot(self.history['val_loss'], label='Val Loss', linewidth=2)
        ax1.set_xlabel('Epoch', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Loss', fontsize=12, fontweight='bold')
        ax1.set_title('Training and Validation Loss', fontsize=14, fontweight='bold')
        ax1.legend(fontsize=11)
        ax1.grid(alpha=0.3)
        
        # 准确率曲线
        ax2.plot(self.history['train_acc'], label='Train Accuracy', linewidth=2)
        ax2.plot(self.history['val_acc'], label='Val Accuracy', linewidth=2)
        ax2.set_xlabel('Epoch', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Accuracy (%)', fontsize=12, fontweight='bold')
        ax2.set_title('Training and Validation Accuracy', fontsize=14, fontweight='bold')
        ax2.legend(fontsize=11)
        ax2.grid(alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('training_history.png', dpi=300, bbox_inches='tight')
        print("\n✓ 训练历史图已保存: training_history.png")
        plt.show()
    
    def generate_classification_report(self, y_pred, y_true):
        """生成分类报告"""
        print("\n" + "=" * 70)
        print("分类报告")
        print("=" * 70)
        
        target_names = list(self.class_names.values())
        report = classification_report(y_true, y_pred, target_names=target_names)
        print(report)
        
        # 保存到文件
        with open('classification_report.txt', 'w', encoding='utf-8') as f:
            f.write(report)
        print("✓ 分类报告已保存: classification_report.txt")
    
    def plot_confusion_matrix(self, y_pred, y_true):
        """绘制混淆矩阵"""
        cm = confusion_matrix(y_true, y_pred)
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=list(self.class_names.values()),
                   yticklabels=list(self.class_names.values()))
        plt.xlabel('Predicted Label', fontsize=12, fontweight='bold')
        plt.ylabel('True Label', fontsize=12, fontweight='bold')
        plt.title('Confusion Matrix', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        plt.tight_layout()
        plt.savefig('confusion_matrix.png', dpi=300, bbox_inches='tight')
        print("✓ 混淆矩阵图已保存: confusion_matrix.png")
        plt.show()
    
    def save_training_history_json(self, save_path='training_history.json'):
        """保存训练历史为JSON格式"""
        history_data = {
            'epochs': len(self.history['train_loss']),
            'train_loss': [round(x, 4) for x in self.history['train_loss']],
            'val_loss': [round(x, 4) for x in self.history['val_loss']],
            'train_acc': [round(x, 2) for x in self.history['train_acc']],
            'val_acc': [round(x, 2) for x in self.history['val_acc']],
            'best_val_acc': round(self.best_val_acc, 2)
        }
        
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(history_data, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 训练历史JSON已保存: {save_path}")


def main():
    """主函数"""
    # 设置设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"使用设备: {device}")
    
    if device.type == 'cuda':
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    
    # 创建数据加载器
    train_loader, val_loader, class_names, num_classes = create_dataloaders(
        batch_size=32,
        img_size=224,
        val_ratio=0.2,
        num_workers=0  # Windows下建议设为0
    )
    
    # 选择模型
    model_name = 'resnet'  # 可选: 'simple_cnn', 'resnet', 'efficientnet', 'mobilenet'
    print(f"\n选择模型: {model_name}")
    
    model = get_model(model_name=model_name, num_classes=num_classes, pretrained=True)
    
    # 创建训练器
    trainer = Trainer(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        class_names=class_names,
        device=device
    )
    
    # 开始训练
    trainer.train(
        epochs=20,

        learning_rate=0.001,
        weight_decay=1e-4,
        scheduler_type='reduce_lr'
    )
    
    print("\n" + "=" * 70)
    print("✓ 训练流程完成！")
    print("=" * 70)
    print("\n生成的文件:")
    print("  - best_model.pth (最佳模型权重)")
    print("  - training_history.png (训练曲线)")
    print("  - classification_report.txt (分类报告)")
    print("  - confusion_matrix.png (混淆矩阵)")


if __name__ == '__main__':
    main()
