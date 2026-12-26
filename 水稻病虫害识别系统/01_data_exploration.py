"""
水稻病虫害数据集探索与可视化
分析数据集结构、类别分布、样本展示
"""

import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

from datasets import load_dataset
import matplotlib.pyplot as plt
import numpy as np
from collections import Counter
import torch
from torchvision import transforms

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False


def load_and_explore_dataset():
    """加载并探索数据集"""
    print("=" * 70)
    print("水稻病虫害数据集探索")
    print("=" * 70)
    
    # 加载数据集
    print("\n正在加载数据集...")
    ds = load_dataset("Subh775/Rice-Disease-Augmented")
    
    print(f"\n✓ 数据集加载成功！")
    print(f"\n数据集结构:")
    print(ds)
    
    return ds


def analyze_class_distribution(ds):
    """分析类别分布"""
    print("\n" + "=" * 70)
    print("类别分布分析")
    print("=" * 70)
    
    train_data = ds['train']
    
    # 获取所有标签
    labels = [example['label'] for example in train_data]
    
    # 统计每个类别的数量
    label_counter = Counter(labels)
    
    # 类别名称映射
    class_names = {
        0: 'Rice Brown Spot (稻褐斑病)',
        1: 'Rice Healthy (健康)',
        2: 'Rice Leaf Blast (叶瘟)',
        3: 'Rice Neck Blast (颈瘟)'
    }
    
    print(f"\n总样本数: {len(train_data)}")
    print(f"\n各类别样本数量:")
    print("-" * 70)
    for label, count in sorted(label_counter.items()):
        percentage = (count / len(train_data)) * 100
        print(f"{class_names[label]:30s}: {count:5d} ({percentage:5.2f}%)")
    
    # 绘制类别分布图
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # 柱状图
    labels_list = [class_names[l] for l in sorted(label_counter.keys())]
    counts = [label_counter[l] for l in sorted(label_counter.keys())]
    colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#ffa07a']
    
    ax1.bar(range(len(counts)), counts, color=colors, edgecolor='black', linewidth=1.5)
    ax1.set_xlabel('类别', fontsize=12, fontweight='bold')
    ax1.set_ylabel('样本数量', fontsize=12, fontweight='bold')
    ax1.set_title('水稻病虫害数据集类别分布', fontsize=14, fontweight='bold')
    ax1.set_xticks(range(len(counts)))
    ax1.set_xticklabels(['稻褐斑病', '健康', '叶瘟', '颈瘟'], rotation=15, ha='right')
    ax1.grid(axis='y', alpha=0.3, linestyle='--')
    
    # 在柱状图上添加数值标签
    for i, (count, name) in enumerate(zip(counts, labels_list)):
        ax1.text(i, count + 50, str(count), ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 饼图
    wedges, texts, autotexts = ax2.pie(counts, labels=['稻褐斑病', '健康', '叶瘟', '颈瘟'],
                                        autopct='%1.1f%%', colors=colors, startangle=90,
                                        textprops={'fontsize': 11, 'fontweight': 'bold'})
    ax2.set_title('类别占比', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('dataset_distribution.png', dpi=300, bbox_inches='tight')
    print(f"\n✓ 类别分布图已保存: dataset_distribution.png")
    plt.show()
    
    return label_counter, class_names


def visualize_samples(ds, num_samples_per_class=5):
    """可视化每个类别的样本"""
    print("\n" + "=" * 70)
    print("样本可视化")
    print("=" * 70)
    
    train_data = ds['train']
    class_names = {
        0: '稻褐斑病',
        1: '健康',
        2: '叶瘟',
        3: '颈瘟'
    }
    
    # 为每个类别收集样本
    samples_by_class = {0: [], 1: [], 2: [], 3: []}
    
    for example in train_data:
        label = example['label']
        if len(samples_by_class[label]) < num_samples_per_class:
            samples_by_class[label].append(example['image'])
        
        # 检查是否所有类别都已收集足够样本
        if all(len(v) >= num_samples_per_class for v in samples_by_class.values()):
            break
    
    # 创建可视化网格
    fig, axes = plt.subplots(4, num_samples_per_class, figsize=(15, 12))
    
    for class_id in range(4):
        for idx, image in enumerate(samples_by_class[class_id]):
            ax = axes[class_id, idx]
            
            # 转换PIL图像为numpy数组
            img_array = np.array(image)
            
            # 如果图像是RGBA，转换为RGB
            if img_array.shape[-1] == 4:
                img_array = img_array[:, :, :3]
            
            ax.imshow(img_array)
            ax.set_title(f'{class_names[class_id]}', fontsize=10, fontweight='bold')
            ax.axis('off')
    
    plt.suptitle('水稻病虫害数据集样本展示', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig('sample_visualization.png', dpi=300, bbox_inches='tight')
    print(f"\n✓ 样本可视化图已保存: sample_visualization.png")
    plt.show()


def analyze_image_properties(ds):
    """分析图像属性（尺寸、格式等）"""
    print("\n" + "=" * 70)
    print("图像属性分析")
    print("=" * 70)
    
    train_data = ds['train']
    
    widths = []
    heights = []
    
    # 采样分析前100张图片
    sample_size = min(100, len(train_data))
    
    for i in range(sample_size):
        image = train_data[i]['image']
        widths.append(image.width)
        heights.append(image.height)
    
    widths = np.array(widths)
    heights = np.array(heights)
    
    print(f"\n分析样本数: {sample_size}")
    print(f"\n图像宽度:")
    print(f"  最小值: {widths.min()} px")
    print(f"  最大值: {widths.max()} px")
    print(f"  平均值: {widths.mean():.2f} px")
    print(f"  标准差: {widths.std():.2f} px")
    
    print(f"\n图像高度:")
    print(f"  最小值: {heights.min()} px")
    print(f"  最大值: {heights.max()} px")
    print(f"  平均值: {heights.mean():.2f} px")
    print(f"  标准差: {heights.std():.2f} px")
    
    # 绘制尺寸分布
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    axes[0].hist(widths, bins=30, color='#4ecdc4', edgecolor='black', alpha=0.7)
    axes[0].set_xlabel('宽度 (px)', fontsize=12, fontweight='bold')
    axes[0].set_ylabel('频次', fontsize=12, fontweight='bold')
    axes[0].set_title('图像宽度分布', fontsize=14, fontweight='bold')
    axes[0].axvline(widths.mean(), color='red', linestyle='--', linewidth=2, label=f'均值: {widths.mean():.0f}')
    axes[0].legend(fontsize=10)
    axes[0].grid(alpha=0.3)
    
    axes[1].hist(heights, bins=30, color='#ffa07a', edgecolor='black', alpha=0.7)
    axes[1].set_xlabel('高度 (px)', fontsize=12, fontweight='bold')
    axes[1].set_ylabel('频次', fontsize=12, fontweight='bold')
    axes[1].set_title('图像高度分布', fontsize=14, fontweight='bold')
    axes[1].axvline(heights.mean(), color='red', linestyle='--', linewidth=2, label=f'均值: {heights.mean():.0f}')
    axes[1].legend(fontsize=10)
    axes[1].grid(alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('image_properties.png', dpi=300, bbox_inches='tight')
    print(f"\n✓ 图像属性分析图已保存: image_properties.png")
    plt.show()


def main():
    """主函数"""
    print("\n开始数据集探索...\n")
    
    # 1. 加载数据集
    ds = load_and_explore_dataset()
    
    # 2. 分析类别分布
    label_counter, class_names = analyze_class_distribution(ds)
    
    # 3. 可视化样本
    visualize_samples(ds, num_samples_per_class=5)
    
    # 4. 分析图像属性
    analyze_image_properties(ds)
    
    print("\n" + "=" * 70)
    print("✓ 数据集探索完成！")
    print("=" * 70)
    print("\n生成的文件:")
    print("  - dataset_distribution.png (类别分布图)")
    print("  - sample_visualization.png (样本可视化)")
    print("  - image_properties.png (图像属性分析)")
    print("\n下一步: 构建数据预处理和模型训练流程")


if __name__ == '__main__':
    main()
