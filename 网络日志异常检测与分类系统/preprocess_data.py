"""
数据预处理和合并脚本
1. 合并所有 5 个 CSV 文件
2. 清洗列名（去除空格）
3. 处理数据类型混合问题
4. 保存为统一的数据集
"""

import pandas as pd
import numpy as np
from pathlib import Path
from loguru import logger
import warnings
warnings.filterwarnings('ignore')

# 配置日志
logger.add("data_preprocessing.log", rotation="1 MB", retention="7 days")


def load_and_clean_data(file_path):
    """加载并清洗单个文件"""
    print(f"\n处理文件：{file_path.name}")
    
    try:
        # 读取数据
        df = pd.read_csv(file_path, encoding='latin-1', low_memory=False)
        
        # 清洗列名（去除首尾空格）
        df.columns = df.columns.str.strip()
        
        # 记录原始信息
        original_shape = df.shape
        print(f"  原始数据形状：{original_shape}")
        
        # 检查并处理重复列
        duplicate_cols = df.columns[df.columns.duplicated()].unique()
        if len(duplicate_cols) > 0:
            print(f"  ⚠️ 发现重复列：{duplicate_cols.tolist()}")
            # 保留第一个，删除其他
            df = df.loc[:, ~df.columns.duplicated()]
        
        # 检查缺失值
        missing = df.isnull().sum()
        missing_percent = (missing / len(df) * 100).round(2)
        missing_df = pd.DataFrame({
            '缺失数量': missing,
            '缺失比例 (%)': missing_percent
        })
        missing_df = missing_df[missing_df['缺失数量'] > 0]
        
        if len(missing_df) > 0:
            print(f"  ⚠️ 有缺失值的特征数：{len(missing_df)}")
            # 对于缺失比例超过 50% 的列，考虑删除
            high_missing = missing_df[missing_df['缺失比例 (%)'] > 50].index.tolist()
            if high_missing:
                print(f"  删除高缺失率列：{high_missing}")
                df = df.drop(columns=high_missing)
        
        # 填充剩余的缺失值
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        # 数值型用中位数填充
        for col in numeric_cols:
            if df[col].isnull().any():
                df[col] = df[col].fillna(df[col].median())
        
        # 分类型用众数填充
        for col in categorical_cols:
            if df[col].isnull().any():
                df[col] = df[col].fillna(df[col].mode()[0])
        
        # 确保 Label 列存在
        if 'Label' not in df.columns:
            print(f"  ❌ 未找到 Label 列，跳过此文件")
            return None
        
        # 转换 Label 列为字符串
        df['Label'] = df['Label'].astype(str)
        
        new_shape = df.shape
        print(f"  清洗后数据形状：{new_shape}")
        print(f"  唯一标签类型：{df['Label'].nunique()}")
        
        logger.info(f"{file_path.name}: {original_shape} -> {new_shape}, 标签数：{df['Label'].nunique()}")
        
        return df
        
    except Exception as e:
        logger.error(f"处理 {file_path.name} 失败：{str(e)}")
        print(f"  ❌ 错误：{str(e)}")
        return None


def main():
    """主函数"""
    print("="*80)
    print("数据预处理和合并")
    print("="*80)
    
    data_dir = Path('./data')
    csv_files = sorted(data_dir.glob('*.csv'))
    
    print(f"\n找到 {len(csv_files)} 个 CSV 文件:")
    for file in csv_files:
        print(f"  - {file.name}")
    
    # 加载并清洗所有文件
    all_dataframes = []
    for csv_file in csv_files:
        df = load_and_clean_data(csv_file)
        if df is not None:
            all_dataframes.append(df)
    
    if not all_dataframes:
        print("\n❌ 没有成功加载任何数据!")
        return
    
    # 合并所有数据
    print("\n" + "="*80)
    print("合并所有数据")
    print("="*80)
    
    combined_df = pd.concat(all_dataframes, ignore_index=True)
    print(f"\n合并后总行数: {len(combined_df):,}")
    print(f"合并后总列数: {combined_df.shape[1]}")
    
    # 检查内存占用
    memory_mb = combined_df.memory_usage(deep=True).sum() / 1024**2
    print(f"估计内存占用: {memory_mb:.2f} MB")
    
    # 统计标签分布
    print("\n【标签分布统计】")
    label_counts = combined_df['Label'].value_counts()
    print(f"唯一标签数量: {len(label_counts)}")
    print("\n各标签分布:")
    for label, count in label_counts.items():
        percent = count / len(combined_df) * 100
        bar_length = int(percent / 2)  # 每 2% 用一个█
        bar = "█" * bar_length
        print(f"  {label:30s}: {count:8d} ({percent:5.2f}%) {bar}")
    
    # 保存合并后的数据
    print("\n【保存数据】")
    output_file = 'data/combined_network_logs.csv'
    print(f"正在保存至 {output_file} ...")
    
    combined_df.to_csv(output_file, index=False)
    print(f"✓ 数据已保存!")
    
    # 保存标签映射
    label_mapping = {label: i for i, label in enumerate(sorted(label_counts.index))}
    print(f"\n标签映射 (共 {len(label_mapping)} 类):")
    for label, idx in sorted(label_mapping.items(), key=lambda x: x[1]):
        print(f"  {idx:2d}. {label}")
    
    # 保存标签映射到文件
    mapping_df = pd.DataFrame(list(label_mapping.items()), columns=['Label', 'Encoded'])
    mapping_df.to_csv('data/label_mapping.csv', index=False)
    print(f"\n✓ 标签映射已保存至 data/label_mapping.csv")
    
    # 生成数据统计报告
    stats_report = {
        'total_samples': len(combined_df),
        'total_features': combined_df.shape[1],
        'total_classes': len(label_mapping),
        'class_distribution': label_counts.to_dict(),
        'memory_mb': memory_mb
    }
    
    import json
    with open('data/data_statistics.json', 'w', encoding='utf-8') as f:
        json.dump(stats_report, f, indent=2, ensure_ascii=False)
    print(f"✓ 数据统计报告已保存至 data/data_statistics.json")
    
    logger.info(f"预处理完成！总计：{len(combined_df):,} 样本，{len(label_mapping)} 类别")
    
    print("\n" + "="*80)
    print("预处理完成!")
    print("="*80)
    print("\n生成的文件:")
    print(f"  1. {output_file} - 合并后的完整数据集")
    print(f"  2. data/label_mapping.csv - 标签编码映射")
    print(f"  3. data/data_statistics.json - 数据统计报告")
    print(f"  4. data_preprocessing.log - 预处理日志")


if __name__ == '__main__':
    main()
