# analyze_dataset.py
# -*- coding: utf-8 -*-

"""
数据集分布统计分析脚本
用于生成论文第四章所需的真实统计数据
"""

import os
from pathlib import Path
import json

def analyze_distribution():
    base_dir = Path("flower_data")
    train_dir = base_dir / "train"
    valid_dir = base_dir / "valid"
    test_dir = base_dir / "test"
    
    # 1. 统计训练集各类别数量
    class_counts = {}
    total_train = 0
    
    if train_dir.exists():
        for class_folder in sorted(train_dir.iterdir()):
            if class_folder.is_dir():
                count = len(list(class_folder.glob("*")))
                class_counts[class_folder.name] = count
                total_train += count
    
    # 2. 计算统计指标
    counts = list(class_counts.values())
    num_classes = len(counts)
    
    if counts:
        mean_val = sum(counts) / len(counts)
        median_val = sorted(counts)[len(counts) // 2]
        min_val = min(counts)
        max_val = max(counts)
        
        # 计算标准差
        variance = sum((x - mean_val) ** 2 for x in counts) / len(counts)
        std_dev = variance ** 0.5
        
        min_class = [k for k, v in class_counts.items() if v == min_val][0]
        max_class = [k for k, v in class_counts.items() if v == max_val][0]
    else:
        mean_val = median_val = min_val = max_val = std_dev = 0
        min_class = max_class = "N/A"

    # 3. 统计验证集和测试集
    total_valid = sum(len(list(f.glob("*"))) for f in valid_dir.iterdir() if f.is_dir()) if valid_dir.exists() else 0
    total_test = len(list(test_dir.iterdir())) if test_dir.exists() else 0
    grand_total = total_train + total_valid + total_test

    # 4. 输出报告
    print("="*60)
    print("Oxford 102 Flowers 数据集分布统计报告")
    print("="*60)
    print(f"类别总数: {num_classes}")
    print(f"\n--- 训练集 (Train) ---")
    print(f"总图片数: {total_train}")
    print(f"平均每类: {mean_val:.1f} 张")
    print(f"中位数:   {median_val} 张")
    print(f"标准差:   {std_dev:.1f}")
    print(f"最少样本: {min_val} 张 (类别ID: {min_class})")
    print(f"最多样本: {max_val} 张 (类别ID: {max_class})")
    
    print(f"\n--- 验证集 (Valid) ---")
    print(f"总图片数: {total_valid}")
    
    print(f"\n--- 测试集 (Test) ---")
    print(f"总图片数: {total_test}")
    
    print(f"\n--- 总计 (Grand Total) ---")
    print(f"总图片数: {grand_total}")
    print("="*60)

    # 5. 生成 JSON 供绘图使用
    report = {
        "class_counts": class_counts,
        "stats": {
            "mean": mean_val,
            "median": median_val,
            "std_dev": std_dev,
            "min": min_val,
            "max": max_val
        },
        "totals": {
            "train": total_train,
            "valid": total_valid,
            "test": total_test
        }
    }
    
    with open("dataset_stats.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4, ensure_ascii=False)
    
    print("\n[OK] 详细数据已保存至 dataset_stats.json")

if __name__ == "__main__":
    analyze_distribution()
