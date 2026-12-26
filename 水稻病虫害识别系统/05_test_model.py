"""
水稻病虫害识别系统 - 模型测试与评估
在独立的测试集上评估模型性能
"""

import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

import torch
import numpy as np
import json
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 导入自定义模块
import importlib.util
spec = importlib.util.spec_from_file_location("data_preprocessing", "02_data_preprocessing.py")
data_preprocessing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(data_preprocessing)
create_dataloaders = data_preprocessing.create_dataloaders
RiceDiseaseDataset = data_preprocessing.RiceDiseaseDataset
get_transforms = data_preprocessing.get_transforms

spec2 = importlib.util.spec_from_file_location("models", "03_models.py")
models_module = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(models_module)
ResNetModel = models_module.ResNetModel

from datasets import load_dataset
from sklearn.model_selection import train_test_split


class ModelTester:
    """模型测试器"""
    
    def __init__(self, model_path='best_model.pth', device=None):
        """
        初始化测试器
        
        Args:
            model_path: 模型权重文件路径
            device: 设备 ('cuda' 或 'cpu')
        """
        self.device = device or torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model_path = model_path
        
        # 类别名称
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
        
        print(f"[OK] 测试器初始化成功！设备: {self.device}")
    
    def _load_model(self):
        """加载训练好的模型"""
        try:
            checkpoint = torch.load(self.model_path, map_location=self.device, weights_only=False)
            
            model = ResNetModel(num_classes=4, pretrained=False)
            model.load_state_dict(checkpoint['model_state_dict'])
            model.to(self.device)
            model.eval()
            
            print(f"[OK] 模型加载成功！")
            print(f"   训练时验证准确率: {checkpoint.get('val_acc', 0):.2f}%")
            
            return model
            
        except Exception as e:
            print(f"[ERROR] 模型加载失败: {e}")
            raise
    
    def create_test_loader(self, batch_size=32, test_ratio=0.2):
        """
        创建测试集DataLoader
        
        Args:
            batch_size: 批次大小
            test_ratio: 测试集比例
        
        Returns:
            test_loader, class_names
        """
        print("\n正在创建测试集...")
        
        # 加载原始数据集
        ds = load_dataset("Subh775/Rice-Disease-Augmented")
        full_dataset = ds['train']
        
        # 划分训练集和测试集
        indices = list(range(len(full_dataset)))
        labels = [full_dataset[i]['label'] for i in indices]
        
        train_indices, test_indices = train_test_split(
            indices,
            test_size=test_ratio,
            stratify=labels,
            random_state=42
        )
        
        # 创建测试子集
        test_subset = full_dataset.select(test_indices)
        
        print(f"测试集大小: {len(test_subset)}")
        
        # 创建数据集对象
        test_dataset = RiceDiseaseDataset(
            test_subset,
            transform=get_transforms(mode='val', img_size=224)
        )
        
        # 创建DataLoader
        from torch.utils.data import DataLoader
        test_loader = DataLoader(
            test_dataset,
            batch_size=batch_size,
            shuffle=False,
            num_workers=0,
            pin_memory=True
        )
        
        print(f"[OK] 测试集DataLoader创建成功！")
        print(f"   Batch size: {batch_size}")
        print(f"   Batches: {len(test_loader)}")
        
        return test_loader
    
    def evaluate(self, test_loader):
        """
        在测试集上评估模型
        
        Args:
            test_loader: 测试集DataLoader
        
        Returns:
            评估结果字典
        """
        print("\n" + "=" * 70)
        print("开始模型测试")
        print("=" * 70)
        
        self.model.eval()
        
        all_preds = []
        all_labels = []
        all_probs = []
        
        correct = 0
        total = 0
        
        with torch.no_grad():
            for images, labels in tqdm(test_loader, desc="测试中"):
                images, labels = images.to(self.device), labels.to(self.device)
                
                # 推理
                outputs = self.model(images)
                probabilities = torch.softmax(outputs, dim=1)
                _, predicted = torch.max(outputs, 1)
                
                # 统计
                total += labels.size(0)
                correct += (predicted == labels).sum().item()
                
                all_preds.extend(predicted.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
                all_probs.extend(probabilities.cpu().numpy())
        
        # 计算准确率
        accuracy = 100. * correct / total
        
        print(f"\n{'='*70}")
        print(f"测试结果")
        print(f"{'='*70}")
        print(f"总样本数: {total}")
        print(f"正确预测: {correct}")
        print(f"测试准确率: {accuracy:.2f}%")
        
        # 生成分类报告
        target_names = [self.class_names_cn[self.class_names[i]] for i in range(4)]
        report = classification_report(
            all_labels, 
            all_preds, 
            target_names=target_names,
            digits=4
        )
        
        print(f"\n详细分类报告:")
        print(report)
        
        # 计算各类别准确率
        cm = confusion_matrix(all_labels, all_preds)
        class_accuracies = cm.diagonal() / cm.sum(axis=1) * 100
        
        print(f"\n各类别准确率:")
        for i, (name, acc) in enumerate(zip(target_names, class_accuracies)):
            print(f"  {name:10s}: {acc:.2f}%")
        
        # 保存结果
        results = {
            'accuracy': accuracy,
            'correct': correct,
            'total': total,
            'predictions': all_preds,
            'labels': all_labels,
            'probabilities': all_probs,
            'confusion_matrix': cm,
            'classification_report': report,
            'class_accuracies': class_accuracies
        }
        
        return results
    
    def plot_confusion_matrix(self, cm, save_path='test_confusion_matrix.png'):
        """绘制混淆矩阵"""
        target_names = [self.class_names_cn[self.class_names[i]] for i in range(4)]
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(
            cm, 
            annot=True, 
            fmt='d', 
            cmap='Blues',
            xticklabels=target_names,
            yticklabels=target_names,
            linewidths=2,
            linecolor='gray'
        )
        plt.xlabel('预测标签', fontsize=14, fontweight='bold')
        plt.ylabel('真实标签', fontsize=14, fontweight='bold')
        plt.title('测试集混淆矩阵', fontsize=16, fontweight='bold')
        plt.xticks(rotation=15, ha='right')
        plt.yticks(rotation=0)
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\n[OK] 混淆矩阵已保存: {save_path}")
        plt.show()
    
    def plot_class_accuracy(self, class_accuracies, save_path='test_class_accuracy.png'):
        """绘制各类别准确率"""
        target_names = [self.class_names_cn[self.class_names[i]] for i in range(4)]
        colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#ffa07a']
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(range(4), class_accuracies, color=colors, edgecolor='black', linewidth=1.5)
        
        # 添加数值标签
        for bar, acc in zip(bars, class_accuracies):
            plt.text(
                bar.get_x() + bar.get_width()/2.,
                bar.get_height() + 1,
                f'{acc:.1f}%',
                ha='center',
                va='bottom',
                fontsize=12,
                fontweight='bold'
            )
        
        plt.xlabel('病害类别', fontsize=14, fontweight='bold')
        plt.ylabel('准确率 (%)', fontsize=14, fontweight='bold')
        plt.title('各类别识别准确率', fontsize=16, fontweight='bold')
        plt.xticks(range(4), target_names, rotation=15, ha='right')
        plt.ylim(0, 110)
        plt.grid(axis='y', alpha=0.3, linestyle='--')
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"[OK] 各类别准确率图已保存: {save_path}")
        plt.show()
    
    def save_test_report(self, results, save_path='test_report.txt'):
        """保存测试报告"""
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("水稻病虫害识别系统 - 测试报告\n")
            f.write("=" * 70 + "\n\n")
            
            f.write(f"测试时间: {torch.__version__}\n")
            f.write(f"设备: {self.device}\n")
            f.write(f"模型: ResNet18\n\n")
            
            f.write(f"测试集大小: {results['total']}\n")
            f.write(f"正确预测: {results['correct']}\n")
            f.write(f"测试准确率: {results['accuracy']:.2f}%\n\n")
            
            f.write("详细分类报告:\n")
            f.write(results['classification_report'])
            f.write("\n")
            
            f.write("各类别准确率:\n")
            target_names = [self.class_names_cn[self.class_names[i]] for i in range(4)]
            for name, acc in zip(target_names, results['class_accuracies']):
                f.write(f"  {name:10s}: {acc:.2f}%\n")
            
            f.write("\n" + "=" * 70 + "\n")
            f.write("测试完成\n")
            f.write("=" * 70 + "\n")
        
        print(f"[OK] 测试报告已保存: {save_path}")
    
    def save_test_json(self, results, save_path='test_report.json'):
        """保存测试结果为JSON格式（用于Web展示）"""
        target_names = [self.class_names_cn[self.class_names[i]] for i in range(4)]
        
        # 计算各类别的精确率、召回率、F1分数
        cm = results['confusion_matrix']
        precision = []
        recall = []
        f1_scores = []
        
        for i in range(4):
            tp = cm[i][i]
            fp = cm[:, i].sum() - tp
            fn = cm[i, :].sum() - tp
            
            prec = tp / (tp + fp) * 100 if (tp + fp) > 0 else 0
            rec = tp / (tp + fn) * 100 if (tp + fn) > 0 else 0
            f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0
            
            precision.append(round(prec, 2))
            recall.append(round(rec, 2))
            f1_scores.append(round(f1, 2))
        
        # 构建JSON数据
        test_data = {
            "overall": {
                "accuracy": round(results['accuracy'], 2),
                "total_samples": results['total'],
                "correct_predictions": results['correct']
            },
            "class_metrics": {
                "classes": target_names,
                "precision": precision,
                "recall": recall,
                "f1_score": f1_scores,
                "support": cm.sum(axis=1).tolist()
            },
            "confusion_matrix": cm.tolist(),
            "class_accuracies": [round(acc, 2) for acc in results['class_accuracies'].tolist()]
        }
        
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(test_data, f, ensure_ascii=False, indent=2)
        
        print(f"[OK] JSON测试报告已保存: {save_path}")


def main():
    """主函数"""
    print("=" * 70)
    print("水稻病虫害识别系统 - 模型测试")
    print("=" * 70)
    
    # 创建设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"\n使用设备: {device}")
    
    # 创建测试器
    tester = ModelTester(model_path='best_model.pth', device=device)
    
    # 创建测试集
    test_loader = tester.create_test_loader(batch_size=32, test_ratio=0.2)
    
    # 评估模型
    results = tester.evaluate(test_loader)
    
    # 可视化结果
    tester.plot_confusion_matrix(results['confusion_matrix'])
    tester.plot_class_accuracy(results['class_accuracies'])
    
    # 保存报告
    tester.save_test_report(results)
    tester.save_test_json(results)  # 新增：保存JSON格式
    
    print("\n" + "=" * 70)
    print("[OK] 测试完成！")
    print("=" * 70)
    print("\n生成的文件:")
    print("  - test_confusion_matrix.png (测试集混淆矩阵)")
    print("  - test_class_accuracy.png (各类别准确率)")
    print("  - test_report.txt (测试报告)")


if __name__ == '__main__':
    main()
