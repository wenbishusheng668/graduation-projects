"""
水稻病虫害识别系统 - 多模型对比训练
同时训练多个模型并进行性能对比
"""

import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

import torch
import torch.nn as nn
import json
import time
from datetime import datetime

# 导入自定义模块
import importlib.util

spec = importlib.util.spec_from_file_location("data_preprocessing", "02_data_preprocessing.py")
data_preprocessing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(data_preprocessing)
create_dataloaders = data_preprocessing.create_dataloaders

spec2 = importlib.util.spec_from_file_location("models", "03_models.py")
models_module = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(models_module)
get_model = models_module.get_model

# 导入Trainer类
spec3 = importlib.util.spec_from_file_location("training", "04_training.py")
training_module = importlib.util.module_from_spec(spec3)
spec3.loader.exec_module(training_module)
Trainer = training_module.Trainer


class MultiModelComparison:
    """多模型对比训练器"""
    
    def __init__(self, model_configs, device='cuda'):
        """
        初始化多模型对比器
        
        Args:
            model_configs: 模型配置列表，每个元素是字典
                {
                    'name': 'resnet',
                    'epochs': 20,
                    'learning_rate': 0.001,
                    'weight_decay': 1e-4
                }
            device: 设备
        """
        self.model_configs = model_configs
        self.device = device
        self.results = {}
        
    def train_all_models(self, train_loader, val_loader, class_names):
        """
        训练所有配置的模型
        
        Args:
            train_loader: 训练数据加载器
            val_loader: 验证数据加载器
            class_names: 类别名称
        """
        print("\n" + "=" * 80)
        print("开始多模型对比训练")
        print("=" * 80)
        print(f"\n将训练 {len(self.model_configs)} 个模型:")
        for i, config in enumerate(self.model_configs, 1):
            print(f"  {i}. {config['name']} (epochs={config['epochs']}, lr={config['learning_rate']})")
        print()
        
        total_start_time = time.time()
        
        for idx, config in enumerate(self.model_configs, 1):
            model_name = config['name']
            epochs = config['epochs']
            learning_rate = config['learning_rate']
            weight_decay = config.get('weight_decay', 1e-4)
            
            print("\n" + "=" * 80)
            print(f"[{idx}/{len(self.model_configs)}] 训练模型: {model_name.upper()}")
            print("=" * 80)
            
            try:
                # 创建模型
                model = get_model(
                    model_name=model_name,
                    num_classes=len(class_names),
                    pretrained=True
                )
                
                # 创建训练器
                trainer = Trainer(
                    model=model,
                    train_loader=train_loader,
                    val_loader=val_loader,
                    class_names=class_names,
                    device=self.device
                )
                
                # 训练模型
                model_start_time = time.time()
                trainer.train(
                    epochs=epochs,
                    learning_rate=learning_rate,
                    weight_decay=weight_decay,
                    scheduler_type='reduce_lr'
                )
                model_training_time = time.time() - model_start_time
                
                # 保存结果
                self.results[model_name] = {
                    'best_val_acc': trainer.best_val_acc,
                    'training_time': model_training_time,
                    'history': trainer.history,
                    'model_path': f'best_model_{model_name}.pth'
                }
                
                # 重命名最佳模型文件
                if os.path.exists('best_model.pth'):
                    os.rename('best_model.pth', f'best_model_{model_name}.pth')
                
                # 保存训练历史JSON
                trainer.save_training_history_json(f'training_history_{model_name}.json')
                
                print(f"\n✓ 模型 {model_name} 训练完成!")
                print(f"  最佳验证准确率: {trainer.best_val_acc:.2f}%")
                print(f"  训练耗时: {model_training_time/60:.2f} 分钟")
                
            except Exception as e:
                print(f"\n✗ 模型 {model_name} 训练失败: {e}")
                import traceback
                traceback.print_exc()
                self.results[model_name] = {
                    'error': str(e),
                    'best_val_acc': 0,
                    'training_time': 0
                }
        
        total_time = time.time() - total_start_time
        print("\n" + "=" * 80)
        print(f"所有模型训练完成！总耗时: {total_time/60:.2f} 分钟")
        print("=" * 80)
        
        # 生成对比报告
        self.generate_comparison_report()
    
    def generate_comparison_report(self):
        """生成模型对比报告"""
        print("\n" + "=" * 80)
        print("模型对比报告")
        print("=" * 80)
        
        # 准备对比数据
        comparison_data = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'models': {}
        }
        
        print(f"\n{'模型名称':<20} {'最佳准确率':<15} {'训练时间(分)':<15} {'参数量':<15}")
        print("-" * 80)
        
        for model_name, result in self.results.items():
            if 'error' not in result:
                # 计算参数量
                model = get_model(model_name=model_name, num_classes=4, pretrained=False)
                total_params = sum(p.numel() for p in model.parameters())
                
                print(f"{model_name:<20} {result['best_val_acc']:>12.2f}%  {result['training_time']/60:>12.2f}  {total_params:>15,}")
                
                comparison_data['models'][model_name] = {
                    'best_val_acc': round(result['best_val_acc'], 2),
                    'training_time_minutes': round(result['training_time']/60, 2),
                    'total_params': total_params,
                    'model_path': result['model_path']
                }
            else:
                print(f"{model_name:<20} {'训练失败':<15} {'N/A':<15} {'N/A':<15}")
                comparison_data['models'][model_name] = {
                    'error': result['error']
                }
        
        # 找出最佳模型
        successful_models = {k: v for k, v in self.results.items() if 'error' not in v}
        if successful_models:
            best_model = max(successful_models.items(), key=lambda x: x[1]['best_val_acc'])
            print("\n" + "-" * 80)
            print(f"🏆 最佳模型: {best_model[0].upper()}")
            print(f"   验证准确率: {best_model[1]['best_val_acc']:.2f}%")
            print(f"   训练时间: {best_model[1]['training_time']/60:.2f} 分钟")
            
            comparison_data['best_model'] = best_model[0]
        
        # 保存对比报告
        report_path = 'model_comparison_report.json'
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(comparison_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✓ 对比报告已保存: {report_path}")
        print("=" * 80)


def main():
    """主函数"""
    # 设置设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"使用设备: {device}")
    
    if device.type == 'cuda':
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    
    # 创建数据加载器
    print("\n正在加载数据集...")
    train_loader, val_loader, class_names, num_classes = create_dataloaders(
        batch_size=32,
        img_size=224,
        val_ratio=0.2,
        num_workers=0
    )
    
    # 定义要训练的模型配置
    model_configs = [
        {
            'name': 'resnet',
            'epochs': 20,
            'learning_rate': 0.001,
            'weight_decay': 1e-4
        },
        {
            'name': 'efficientnet',
            'epochs': 20,
            'learning_rate': 0.001,
            'weight_decay': 1e-4
        },
        {
            'name': 'mobilenet',
            'epochs': 20,
            'learning_rate': 0.001,
            'weight_decay': 1e-4
        }
        # 可以取消注释来训练SimpleCNN（从头训练需要更多epoch）
        # {
        #     'name': 'simple_cnn',
        #     'epochs': 50,
        #     'learning_rate': 0.001,
        #     'weight_decay': 1e-4
        # }
    ]
    
    # 创建多模型对比器
    comparator = MultiModelComparison(
        model_configs=model_configs,
        device=device
    )
    
    # 开始训练所有模型
    comparator.train_all_models(
        train_loader=train_loader,
        val_loader=val_loader,
        class_names=class_names
    )
    
    print("\n" + "=" * 80)
    print("✓ 多模型对比训练流程完成！")
    print("=" * 80)
    print("\n生成的文件:")
    print("  - best_model_<model_name>.pth (各模型权重)")
    print("  - training_history_<model_name>.json (各模型训练历史)")
    print("  - model_comparison_report.json (对比报告)")
    print("  - 各类可视化图表")


if __name__ == '__main__':
    main()
