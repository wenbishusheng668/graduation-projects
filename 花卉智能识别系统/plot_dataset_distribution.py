# plot_dataset_distribution.py
# -*- coding: utf-8 -*-

"""
生成论文图4-2：各类别样本数量分布柱状图
"""

import json
import matplotlib.pyplot as plt
import matplotlib
from pathlib import Path

# 设置中文字体（Windows系统通常使用 SimHei）
matplotlib.rcParams['font.sans-serif'] = ['SimHei'] 
matplotlib.rcParams['axes.unicode_minus'] = False

def plot_distribution():
    # 1. 读取统计数据
    stats_file = Path("dataset_stats.json")
    if not stats_file.exists():
        print("错误: 请先运行 analyze_dataset.py 生成统计数据")
        return

    with open(stats_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    class_counts = data['class_counts']
    
    # 2. 准备数据：按类别ID排序
    # 将字符串键转换为整数并排序
    sorted_items = sorted(class_counts.items(), key=lambda x: int(x[0]))
    class_ids = [item[0] for item in sorted_items]
    counts = [item[1] for item in sorted_items]

    # 3. 绘图
    plt.figure(figsize=(16, 6))
    
    # 绘制柱状图
    bars = plt.bar(range(len(class_ids)), counts, color='#4A90E2', alpha=0.85, edgecolor='white')
    
    # 添加标题和标签
    plt.title('图4-2 Oxford 102 Flowers 训练集各类别样本数量分布', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('花卉类别 ID (Class ID)', fontsize=12)
    plt.ylabel('样本数量 (Number of Images)', fontsize=12)
    
    # 设置X轴刻度（每隔10个显示一个，避免拥挤）
    tick_positions = range(0, len(class_ids), 10)
    tick_labels = [class_ids[i] for i in tick_positions]
    plt.xticks(tick_positions, tick_labels, rotation=45, ha='right')
    
    # 添加网格线（仅Y轴）
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    
    # 标记最大值和最小值
    max_idx = counts.index(max(counts))
    min_idx = counts.index(min(counts))
    
    plt.annotate(f'Max: {max(counts)}', 
                 xy=(max_idx, max(counts)), 
                 xytext=(max_idx, max(counts) + 10),
                 ha='center', fontsize=9, color='red', fontweight='bold')
    
    plt.annotate(f'Min: {min(counts)}', 
                 xy=(min_idx, min(counts)), 
                 xytext=(min_idx, min(counts) - 15),
                 ha='center', fontsize=9, color='green', fontweight='bold')

    # 调整布局
    plt.tight_layout()
    
    # 保存图片
    output_path = "outputs/fig4-2_dataset_distribution.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"[OK] 图4-2 已保存至: {output_path}")
    
    # 显示图片（可选）
    # plt.show()

if __name__ == "__main__":
    plot_distribution()
