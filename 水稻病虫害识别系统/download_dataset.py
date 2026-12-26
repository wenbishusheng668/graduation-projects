"""
基于神经网络的水稻病虫害识别系统 - 数据集加载
使用国内镜像加速HuggingFace数据集下载
"""

import os
import sys

# 设置HuggingFace国内镜像（必须在导入datasets之前设置）
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '0'  # 禁用hf_transfer避免兼容性问题
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'  # 禁用符号链接警告

from datasets import load_dataset


def download_with_mirror():
    """使用国内镜像下载数据集"""
    print("=" * 60)
    print("水稻病虫害数据集下载工具")
    print("使用镜像: https://hf-mirror.com")
    print("=" * 60)
    
    print("\n正在连接国内镜像站点...")
    print(f"HF_ENDPOINT: {os.environ.get('HF_ENDPOINT')}")
    
    try:
        print("\n开始下载数据集: Subh775/Rice-Disease-Augmented")
        print("这可能需要几分钟时间，请耐心等待...\n")
        
        # 加载数据集
        ds = load_dataset("Subh775/Rice-Disease-Augmented")
        
        print("\n" + "=" * 60)
        print("✓ 数据集下载成功！")
        print("=" * 60)
        
        # 显示数据集信息
        print(f"\n数据集结构:")
        print(ds)
        
        # 显示详细信息
        if 'train' in ds:
            print(f"\n训练集样本数: {len(ds['train'])}")
        if 'test' in ds:
            print(f"测试集样本数: {len(ds['test'])}")
        if 'validation' in ds:
            print(f"验证集样本数: {len(ds['validation'])}")
        
        # 显示样本信息
        if 'train' in ds and len(ds['train']) > 0:
            sample = ds['train'][0]
            print(f"\n数据字段: {list(sample.keys())}")
            if 'label' in sample:
                print(f"标签示例: {sample['label']}")
        
        print("\n" + "=" * 60)
        print("数据集已缓存到本地，下次加载会更快")
        print("=" * 60)
        
        return ds
        
    except Exception as e:
        print(f"\n✗ 下载失败: {str(e)}")
        print("\n可能的解决方案:")
        print("1. 检查网络连接")
        print("2. 尝试使用本地ZIP文件（运行 python main_local.py）")
        print("3. 手动设置代理或更换网络环境")
        return None


if __name__ == '__main__':
    dataset = download_with_mirror()
    
    if dataset is not None:
        print("\n✓ 完成！可以开始模型训练了")
    else:
        print("\n✗ 请检查错误信息后重试")
        sys.exit(1)