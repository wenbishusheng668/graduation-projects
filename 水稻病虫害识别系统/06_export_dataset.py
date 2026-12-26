"""
水稻病虫害数据集 - 按类别导出到本地
将HuggingFace数据集按照类别分别保存为图片文件
目录结构：
dataset_export/
├── train/
│   ├── Rice_Brown_Spot/
│   ├── Rice_Healthy/
│   ├── Rice_Leaf_Blast/
│   └── Rice_Neck_Blast/
└── test/
    ├── Rice_Brown_Spot/
    ├── Rice_Healthy/
    ├── Rice_Leaf_Blast/
    └── Rice_Neck_Blast/
"""

import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

from datasets import load_dataset
from PIL import Image
from sklearn.model_selection import train_test_split
from tqdm import tqdm


def export_dataset_by_class(output_dir='dataset_export', test_ratio=0.2):
    """
    将数据集按类别导出到本地文件夹
    
    Args:
        output_dir: 输出目录
        test_ratio: 测试集比例
    """
    print("=" * 70)
    print("水稻病虫害数据集 - 按类别导出")
    print("=" * 70)
    
    # 加载数据集
    print("\n正在加载数据集...")
    ds = load_dataset("Subh775/Rice-Disease-Augmented")
    full_dataset = ds['train']
    
    print(f"数据集总大小: {len(full_dataset)}")
    
    # 类别名称映射
    class_names = {
        0: 'Rice_Brown_Spot',
        1: 'Rice_Healthy',
        2: 'Rice_Leaf_Blast',
        3: 'Rice_Neck_Blast'
    }
    
    class_names_cn = {
        0: '稻褐斑病',
        1: '健康水稻',
        2: '叶瘟',
        3: '颈瘟'
    }
    
    # 划分训练集和测试集
    print("\n正在划分训练集和测试集...")
    indices = list(range(len(full_dataset)))
    labels = [full_dataset[i]['label'] for i in indices]
    
    train_indices, test_indices = train_test_split(
        indices,
        test_size=test_ratio,
        stratify=labels,
        random_state=42
    )
    
    print(f"训练集大小: {len(train_indices)}")
    print(f"测试集大小: {len(test_indices)}")
    
    # 创建目录结构
    print("\n正在创建目录结构...")
    base_dirs = ['train', 'test']
    
    for base_dir in base_dirs:
        for class_id, class_name in class_names.items():
            dir_path = os.path.join(output_dir, base_dir, class_name)
            os.makedirs(dir_path, exist_ok=True)
    
    print(f"[OK] 目录结构创建完成: {output_dir}/")
    
    # 导出训练集
    print("\n" + "=" * 70)
    print("导出训练集...")
    print("=" * 70)
    
    train_stats = {i: 0 for i in range(4)}
    
    for idx in tqdm(train_indices, desc="训练集"):
        example = full_dataset[idx]
        image = example['image']
        label = example['label']
        
        # 确保图片是RGB模式
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # 构建文件路径
        class_name = class_names[label]
        filename = f"{class_name}_{idx:05d}.jpg"
        filepath = os.path.join(output_dir, 'train', class_name, filename)
        
        # 保存图片
        image.save(filepath, 'JPEG', quality=95)
        train_stats[label] += 1
    
    print("\n训练集导出统计:")
    for class_id, count in train_stats.items():
        print(f"  {class_names_cn[class_id]:10s} ({class_names[class_id]}): {count} 张")
    
    # 导出测试集
    print("\n" + "=" * 70)
    print("导出测试集...")
    print("=" * 70)
    
    test_stats = {i: 0 for i in range(4)}
    
    for idx in tqdm(test_indices, desc="测试集"):
        example = full_dataset[idx]
        image = example['image']
        label = example['label']
        
        # 确保图片是RGB模式
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # 构建文件路径
        class_name = class_names[label]
        filename = f"{class_name}_{idx:05d}.jpg"
        filepath = os.path.join(output_dir, 'test', class_name, filename)
        
        # 保存图片
        image.save(filepath, 'JPEG', quality=95)
        test_stats[label] += 1
    
    print("\n测试集导出统计:")
    for class_id, count in test_stats.items():
        print(f"  {class_names_cn[class_id]:10s} ({class_names[class_id]}): {count} 张")
    
    # 生成说明文件
    readme_path = os.path.join(output_dir, 'README.txt')
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write("=" * 70 + "\n")
        f.write("水稻病虫害数据集 - 按类别导出\n")
        f.write("=" * 70 + "\n\n")
        
        f.write(f"数据来源: HuggingFace - Subh775/Rice-Disease-Augmented\n")
        f.write(f"导出时间: 2026-04-17\n")
        f.write(f"测试集比例: {test_ratio*100:.0f}%\n\n")
        
        f.write("目录结构:\n")
        f.write("dataset_export/\n")
        f.write("├── train/              # 训练集\n")
        f.write("│   ├── Rice_Brown_Spot/    # 稻褐斑病\n")
        f.write("│   ├── Rice_Healthy/       # 健康水稻\n")
        f.write("│   ├── Rice_Leaf_Blast/    # 叶瘟\n")
        f.write("│   └── Rice_Neck_Blast/    # 颈瘟\n")
        f.write("└── test/               # 测试集\n")
        f.write("    ├── Rice_Brown_Spot/\n")
        f.write("    ├── Rice_Healthy/\n")
        f.write("    ├── Rice_Leaf_Blast/\n")
        f.write("    └── Rice_Neck_Blast/\n\n")
        
        f.write("数据统计:\n")
        f.write(f"  训练集总数: {sum(train_stats.values())}\n")
        for class_id, count in train_stats.items():
            f.write(f"    - {class_names_cn[class_id]}: {count}\n")
        
        f.write(f"\n  测试集总数: {sum(test_stats.values())}\n")
        for class_id, count in test_stats.items():
            f.write(f"    - {class_names_cn[class_id]}: {count}\n")
        
        f.write(f"\n  总计: {sum(train_stats.values()) + sum(test_stats.values())}\n\n")
        
        f.write("类别说明:\n")
        f.write("  0 - Rice_Brown_Spot (稻褐斑病)\n")
        f.write("  1 - Rice_Healthy (健康水稻)\n")
        f.write("  2 - Rice_Leaf_Blast (叶瘟)\n")
        f.write("  3 - Rice_Neck_Blast (颈瘟)\n\n")
        
        f.write("图片格式: JPEG (质量95%)\n")
        f.write("图片尺寸: 256x256 像素\n")
    
    print(f"\n[OK] 说明文件已生成: {readme_path}")
    
    # 总结
    print("\n" + "=" * 70)
    print("导出完成！")
    print("=" * 70)
    print(f"\n输出目录: {os.path.abspath(output_dir)}")
    print(f"总图片数: {sum(train_stats.values()) + sum(test_stats.values())}")
    print(f"  - 训练集: {sum(train_stats.values())}")
    print(f"  - 测试集: {sum(test_stats.values())}")
    print("\n目录结构:")
    print(f"  {output_dir}/")
    print(f"  ├── train/")
    for class_name in class_names.values():
        print(f"  │   └── {class_name}/ ({train_stats[list(class_names.keys())[list(class_names.values()).index(class_name)]]} 张)")
    print(f"  └── test/")
    for class_name in class_names.values():
        print(f"      └── {class_name}/ ({test_stats[list(class_names.keys())[list(class_names.values()).index(class_name)]]} 张)")


if __name__ == '__main__':
    export_dataset_by_class(output_dir='dataset_export', test_ratio=0.2)
