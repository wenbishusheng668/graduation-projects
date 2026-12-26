"""
数据探索和分析脚本
用于了解 Greenhouse.csv 数据集的基本信息
"""
import pandas as pd
import numpy as np


def analyze_data(file_path):
    """分析数据集"""
    print("=" * 60)
    print("Greenhouse Plant Growth 数据集分析")
    print("=" * 60)
    
    # 1. 加载数据
    df = pd.read_csv(file_path, encoding='utf-8')
    
    print("\n【基本信息】")
    print(f"数据形状：{df.shape[0]} 行 × {df.shape[1]} 列")
    print(f"\n列名:")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i}. {col}")
    
    # 2. 数据类型
    print("\n【数据类型】")
    print(df.dtypes)
    
    # 3. 前几行预览
    print("\n【数据预览 (前 5 行)】")
    print(df.head())
    
    # 4. 描述性统计
    print("\n【描述性统计】")
    print(df.describe())
    
    # 5. 缺失值检查
    print("\n【缺失值检查】")
    missing = df.isnull().sum()
    missing_rate = (df.isnull().sum() / len(df) * 100).round(2)
    missing_df = pd.DataFrame({
        '缺失数量': missing,
        '缺失率 (%)': missing_rate
    })
    print(missing_df[missing_df['缺失数量'] > 0])
    
    if missing.sum() == 0:
        print("✓ 无缺失值")
    
    # 6. 目标变量分布
    if 'Class' in df.columns:
        print("\n【目标变量 (Class) 分布】")
        class_dist = df['Class'].value_counts()
        print(class_dist)
        
        print("\n类别比例:")
        for cls, count in class_dist.items():
            rate = count / len(df) * 100
            print(f"  {cls}: {count} ({rate:.2f}%)")
    
    # 7. 数值列分布
    print("\n【数值列统计分析】")
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        print(f"\n{col}:")
        print(f"  最小值：{df[col].min():.2f}")
        print(f"  最大值：{df[col].max():.2f}")
        print(f"  平均值：{df[col].mean():.2f}")
        print(f"  中位数：{df[col].median():.2f}")
        print(f"  标准差：{df[col].std():.2f}")
    
    # 8. 异常值检测 (简单 IQR 方法)
    print("\n【异常值检测 (IQR 方法)】")
    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
        outlier_rate = len(outliers) / len(df) * 100
        
        if len(outliers) > 0:
            print(f"  {col}: 检测到 {len(outliers)} 个异常值 ({outlier_rate:.2f}%)")
    
    print("\n" + "=" * 60)
    print("数据分析完成！")
    print("=" * 60)
    
    return df


if __name__ == "__main__":
    df = analyze_data('Greenhouse.csv')
