"""
数据探索分析脚本
用于观察和了解网络日志数据的结构、特征分布和质量
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from loguru import logger
import warnings
warnings.filterwarnings('ignore')

# 配置日志
logger.add("data_exploration.log", rotation="1 MB", retention="7 days")


def explore_dataset(file_path):
    """探索单个数据集"""
    print("\n" + "="*80)
    print(f"数据文件: {file_path}")
    print("="*80)
    
    # 读取数据（只读取前 10000 行用于快速预览）
    try:
        df = pd.read_csv(file_path, encoding='latin-1', nrows=10000)
    except Exception as e:
        logger.error(f"读取失败: {str(e)}")
        return None
    
    # 基本信息
    print(f"\n【基本信息】")
    print(f"数据形状: {df.shape[0]} 行 × {df.shape[1]} 列")
    print(f"内存占用: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    # 列名
    print(f"\n【特征列名单】")
    for i, col in enumerate(df.columns, 1):
        print(f"{i:2d}. {col}")
    
    # 数据类型
    print(f"\n【数据类型统计】")
    dtype_counts = df.dtypes.value_counts()
    for dtype, count in dtype_counts.items():
        print(f"{dtype}: {count} 列")
    
    # 数值型特征统计
    print(f"\n【数值型特征描述性统计】")
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    print(f"数值型特征数量: {len(numeric_cols)}")
    if len(numeric_cols) > 0:
        desc_stats = df[numeric_cols].describe()
        print(desc_stats.T.round(2))
    
    # 缺失值检查
    print(f"\n【缺失值检查】")
    missing = df.isnull().sum()
    missing_percent = (missing / len(df) * 100).round(2)
    missing_df = pd.DataFrame({
        '缺失数量': missing,
        '缺失比例 (%)': missing_percent
    })
    missing_df = missing_df[missing_df['缺失数量'] > 0]
    if len(missing_df) > 0:
        print("有缺失值的特征:")
        print(missing_df.sort_values('缺失数量', ascending=False))
    else:
        print("✓ 没有缺失值")
    
    # 标签分布
    if 'Label' in df.columns:
        print(f"\n【标签分布】")
        label_dist = df['Label'].value_counts()
        print(label_dist)
        print(f"\n各类别占比:")
        for label, count in label_dist.items():
            percent = count / len(df) * 100
            print(f"  {label}: {percent:.2f}%")
    
    # 重复值检查
    print(f"\n【重复值检查】")
    duplicate_rows = df.duplicated().sum()
    print(f"重复行数量: {duplicate_rows} ({duplicate_rows/len(df)*100:.2f}%)")
    
    # 前 5 行数据预览
    print(f"\n【数据预览 (前 5 行)】")
    print(df.head())
    
    # 唯一值统计
    print(f"\n【唯一值统计 (Top 10 特征)】")
    unique_counts = df.nunique().sort_values(ascending=False)
    print(unique_counts.head(10))
    
    return df


def main():
    """主函数"""
    print("="*80)
    print("网络日志数据探索分析")
    print("="*80)
    
    data_dir = Path('./data')
    csv_files = list(data_dir.glob('*.csv'))
    
    print(f"\n找到 {len(csv_files)} 个 CSV 文件:")
    for file in csv_files:
        file_size_mb = file.stat().st_size / 1024**2
        print(f"  - {file.name} ({file_size_mb:.2f} MB)")
    
    # 分析每个文件
    all_data_info = []
    for csv_file in csv_files:
        df = explore_dataset(str(csv_file))
        if df is not None:
            all_data_info.append({
                'file': csv_file.name,
                'rows': df.shape[0],
                'cols': df.shape[1],
                'memory_mb': df.memory_usage(deep=True).sum() / 1024**2
            })
    
    # 汇总信息
    print("\n" + "="*80)
    print("所有文件汇总")
    print("="*80)
    summary_df = pd.DataFrame(all_data_info)
    print(summary_df.to_string(index=False))
    
    print(f"\n总行数 (估计): {summary_df['rows'].sum():,}")
    print(f"总大小 (估计): {summary_df['memory_mb'].sum():.2f} MB")
    
    # 保存分析报告
    logger.info("数据探索完成，详情请查看上方输出")
    print("\n" + "="*80)
    print("分析完成! 日志已保存至 data_exploration.log")
    print("="*80)


if __name__ == '__main__':
    main()
