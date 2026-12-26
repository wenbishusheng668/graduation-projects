"""
数据集下载脚本
淘宝展示广告点击率预估数据集
数据来源：阿里云天池
链接：https://tianchi.aliyun.com/dataset/56
"""

import os
import requests
from pathlib import Path


def check_tianchi_login():
    """
    检查是否可以访问天池数据集
    注意：天池数据集需要登录后才能下载
    """
    print("=" * 80)
    print("数据集下载说明")
    print("=" * 80)
    print("\n⚠️  重要提示：阿里云天池数据集需要登录后才能下载")
    print("\n请按照以下步骤手动下载数据集：\n")
    print("1. 打开浏览器访问：https://tianchi.aliyun.com/dataset/56")
    print("2. 登录您的阿里云账号（如果没有需要先注册）")
    print("3. 点击页面中的'下载'按钮")
    print("4. 将下载的文件解压到当前目录下的 'data' 文件夹中\n")
    print("期望的文件结构：")
    print("  电商广告推广效果分析与可视化系统/")
    print("    ├── data/")
    print("    │   ├── train.csv      (训练集)")
    print("    │   └── test.csv       (测试集)")
    print("    └── download_dataset.py\n")
    
    # 创建 data 目录
    data_dir = Path(__file__).parent / "data"
    data_dir.mkdir(exist_ok=True)
    print(f"✓ 已创建数据目录：{data_dir}")
    print("\n" + "=" * 80)
    
    return False


def verify_dataset():
    """
    验证数据集是否已经下载
    """
    data_dir = Path(__file__).parent / "data"
    train_path = data_dir / "train.csv"
    test_path = data_dir / "test.csv"
    
    print("\n正在检查数据集...")
    
    if train_path.exists():
        print(f"✓ 训练集已存在：{train_path}")
        size_mb = train_path.stat().st_size / (1024 * 1024)
        print(f"  文件大小：{size_mb:.2f} MB")
        return True
    else:
        print(f"✗ 训练集不存在：{train_path}")
        
    if test_path.exists():
        print(f"✓ 测试集已存在：{test_path}")
        size_mb = test_path.stat().st_size / (1024 * 1024)
        print(f"  文件大小：{size_mb:.2f} MB")
    else:
        print(f"✗ 测试集不存在：{test_path}")
    
    return False


if __name__ == "__main__":
    # 检查数据集是否已存在
    if not verify_dataset():
        check_tianchi_login()
        print("\n请完成上述步骤后，再次运行此脚本或直接运行 main.py 开始分析")
