"""
水稻病虫害识别系统 - 模型对比可视化
读取多模型训练结果并生成对比图表
"""

import json
import os
import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def load_comparison_report(report_path='model_comparison_report.json'):
    """加载对比报告"""
    if not os.path.exists(report_path):
        print(f"错误: 找不到文件 {report_path}")
        return None
    
    with open(report_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def plot_accuracy_comparison(report):
    """绘制准确率对比图"""
    models = []
    accuracies = []
    training_times = []
    
    for model_name, data in report['models'].items():
        if 'error' not in data:
            models.append(model_name)
            accuracies.append(data['best_val_acc'])
            training_times.append(data['training_time_minutes'])
    
    if not models:
        print("没有可用的模型数据")
        return
    
    # 创建图形
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # 准确率对比柱状图
    colors = ['#2ecc71' if acc == max(accuracies) else '#3498db' for acc in accuracies]
    bars = ax1.bar(range(len(models)), accuracies, color=colors, edgecolor='black', linewidth=1.5)
    
    # 添加数值标签
    for bar, acc in zip(bars, accuracies):
        ax1.text(
            bar.get_x() + bar.get_width()/2.,
            bar.get_height() + 0.5,
            f'{acc:.2f}%',
            ha='center',
            va='bottom',
            fontsize=12,
            fontweight='bold'
        )
    
    ax1.set_xlabel('模型', fontsize=14, fontweight='bold')
    ax1.set_ylabel('验证准确率 (%)', fontsize=14, fontweight='bold')
    ax1.set_title('各模型验证准确率对比', fontsize=16, fontweight='bold')
    ax1.set_xticks(range(len(models)))
    ax1.set_xticklabels([m.upper() for m in models], rotation=15, ha='right')
    ax1.set_ylim(0, 110)
    ax1.grid(axis='y', alpha=0.3, linestyle='--')
    
    # 训练时间对比
    colors_time = ['#e74c3c' if t == max(training_times) else '#f39c12' for t in training_times]
    bars2 = ax2.bar(range(len(models)), training_times, color=colors_time, edgecolor='black', linewidth=1.5)
    
    for bar, t in zip(bars2, training_times):
        ax2.text(
            bar.get_x() + bar.get_width()/2.,
            bar.get_height() + 0.3,
            f'{t:.1f}分',
            ha='center',
            va='bottom',
            fontsize=12,
            fontweight='bold'
        )
    
    ax2.set_xlabel('模型', fontsize=14, fontweight='bold')
    ax2.set_ylabel('训练时间 (分钟)', fontsize=14, fontweight='bold')
    ax2.set_title('各模型训练时间对比', fontsize=16, fontweight='bold')
    ax2.set_xticks(range(len(models)))
    ax2.set_xticklabels([m.upper() for m in models], rotation=15, ha='right')
    ax2.grid(axis='y', alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    plt.savefig('model_comparison_accuracy.png', dpi=300, bbox_inches='tight')
    print("✓ 准确率对比图已保存: model_comparison_accuracy.png")
    plt.show()


def plot_training_curves_comparison():
    """绘制多个模型的训练曲线对比"""
    # 查找所有训练历史文件
    history_files = [f for f in os.listdir('.') if f.startswith('training_history_') and f.endswith('.json')]
    
    if not history_files:
        print("未找到训练历史文件")
        return
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    
    for idx, history_file in enumerate(history_files):
        model_name = history_file.replace('training_history_', '').replace('.json', '')
        
        with open(history_file, 'r', encoding='utf-8') as f:
            history = json.load(f)
        
        epochs = range(1, history['epochs'] + 1)
        color = colors[idx % len(colors)]
        
        # 损失曲线
        ax1.plot(epochs, history['train_loss'], label=f'{model_name.upper()} Train', 
                linestyle='-', color=color, linewidth=2, alpha=0.7)
        ax1.plot(epochs, history['val_loss'], label=f'{model_name.upper()} Val', 
                linestyle='--', color=color, linewidth=2, alpha=0.7)
        
        # 准确率曲线
        ax2.plot(epochs, history['train_acc'], label=f'{model_name.upper()} Train', 
                linestyle='-', color=color, linewidth=2, alpha=0.7)
        ax2.plot(epochs, history['val_acc'], label=f'{model_name.upper()} Val', 
                linestyle='--', color=color, linewidth=2, alpha=0.7)
    
    # 损失曲线配置
    ax1.set_xlabel('Epoch', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Loss', fontsize=14, fontweight='bold')
    ax1.set_title('多模型训练损失对比', fontsize=16, fontweight='bold')
    ax1.legend(fontsize=9, loc='upper right')
    ax1.grid(alpha=0.3)
    
    # 准确率曲线配置
    ax2.set_xlabel('Epoch', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Accuracy (%)', fontsize=14, fontweight='bold')
    ax2.set_title('多模型训练准确率对比', fontsize=16, fontweight='bold')
    ax2.legend(fontsize=9, loc='lower right')
    ax2.grid(alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('model_comparison_curves.png', dpi=300, bbox_inches='tight')
    print("✓ 训练曲线对比图已保存: model_comparison_curves.png")
    plt.show()


def generate_summary_table(report):
    """生成对比总结表格"""
    print("\n" + "=" * 100)
    print("模型对比总结")
    print("=" * 100)
    
    print(f"\n{'模型':<20} {'准确率':<12} {'训练时间':<12} {'参数量':<15} {'效率(%/分)':<12}")
    print("-" * 100)
    
    results = []
    for model_name, data in report['models'].items():
        if 'error' not in data:
            efficiency = data['best_val_acc'] / data['training_time_minutes'] if data['training_time_minutes'] > 0 else 0
            print(f"{model_name:<20} {data['best_val_acc']:>10.2f}%  {data['training_time_minutes']:>10.2f}分  "
                  f"{data['total_params']:>15,}  {efficiency:>10.2f}")
            results.append({
                'name': model_name,
                'accuracy': data['best_val_acc'],
                'time': data['training_time_minutes'],
                'params': data['total_params'],
                'efficiency': efficiency
            })
    
    if results:
        print("-" * 100)
        
        # 各项最佳
        best_acc = max(results, key=lambda x: x['accuracy'])
        best_time = min(results, key=lambda x: x['time'])
        best_efficiency = max(results, key=lambda x: x['efficiency'])
        
        print(f"\n🏆 最高准确率: {best_acc['name'].upper()} ({best_acc['accuracy']:.2f}%)")
        print(f"⚡ 最快训练: {best_time['name'].upper()} ({best_time['time']:.2f} 分钟)")
        print(f"💪 最高效率: {best_efficiency['name'].upper()} ({best_efficiency['efficiency']:.2f} %/分钟)")
        
        if 'best_model' in report:
            print(f"\n⭐ 推荐模型: {report['best_model'].upper()}")
    
    print("=" * 100)


def main():
    """主函数"""
    print("=" * 80)
    print("模型对比可视化")
    print("=" * 80)
    
    # 加载对比报告
    report = load_comparison_report()
    if not report:
        return
    
    print(f"\n报告时间: {report['timestamp']}")
    
    # 生成总结表格
    generate_summary_table(report)
    
    # 绘制准确率对比图
    print("\n正在生成准确率对比图...")
    plot_accuracy_comparison(report)
    
    # 绘制训练曲线对比
    print("\n正在生成训练曲线对比图...")
    plot_training_curves_comparison()
    
    print("\n" + "=" * 80)
    print("✓ 可视化完成！")
    print("=" * 80)
    print("\n生成的文件:")
    print("  - model_comparison_accuracy.png (准确率对比)")
    print("  - model_comparison_curves.png (训练曲线对比)")


if __name__ == '__main__':
    main()
