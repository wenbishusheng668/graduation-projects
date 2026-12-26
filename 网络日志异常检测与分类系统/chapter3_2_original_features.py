"""
3.2 原始特征分析
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def load_data_sampled(filepath, sample_frac=0.15, random_state=42, max_rows=200000):
    """采样加载数据集，减少内存占用
    
    Args:
        filepath: 数据文件路径
        sample_frac: 采样比例（默认 15%）
        random_state: 随机种子
        max_rows: 最大加载行数（默认 20 万行，避免内存溢出）
    """
    import random
    import gc
    random.seed(random_state)
    
    print(f"采样加载数据：{filepath} (采样比例：{sample_frac*100:.0f}%, 最大行数：{max_rows:,})")
    
    # 第一步：统计总行数
    print("  - 统计文件行数...")
    with open(filepath, 'r', encoding='utf-8') as f:
        total_lines = sum(1 for _ in f) - 1  # 减去表头
    print(f"  - 估计总行数：{total_lines:,}")
    
    # 第二步：计算实际采样行数
    sample_size = min(int(total_lines * sample_frac), max_rows)
    print(f"  - 目标采样行数：{sample_size:,}")
    
    # 第三步：分块读取并采样
    chunksize = 50000  # 每块 5 万行
    sampled_chunks = []
    rows_needed = sample_size
    
    print(f"  - 开始分块采样...")
    for i, chunk in enumerate(pd.read_csv(filepath, 
                                           encoding='utf-8',
                                           chunksize=chunksize,
                                           low_memory=False)):
        if len(chunk) == 0:
            break
            
        # 对当前块进行采样
        if len(chunk) >= rows_needed:
            # 最后一片，只取需要的行数
            chunk = chunk.sample(n=rows_needed, random_state=random_state)
            sampled_chunks.append(chunk)
            print(f"    块 {i+1}: 采样 {rows_needed:,} 行")
            break
        else:
            # 按比例采样当前块
            n_sample = max(1, int(len(chunk) * sample_frac))
            chunk_sampled = chunk.sample(n=n_sample, random_state=random_state)
            sampled_chunks.append(chunk_sampled)
            rows_needed -= n_sample
            print(f"    块 {i+1}: 采样 {n_sample:,} 行 (剩余需采样：{rows_needed:,})")
    
    # 合并所有采样的块
    data = pd.concat(sampled_chunks, ignore_index=True)
    print(f"✓ 采样后数据形状：{data.shape}")
    print(f"✓ 占用内存：{data.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    # 强制垃圾回收
    gc.collect()
    
    return data


def analyze_feature_distribution():
    """分析原始特征分布"""
    print("="*80)
    print("3.2.1 特征分布和相关性分析")
    print("="*80)
    
    # 加载数据（采样以减少内存占用）
    print("\n加载数据 ...")
    data = load_data_sampled('data/train_processed.csv', sample_frac=0.15, max_rows=200000)
    
    # 分离特征
    feature_cols = [col for col in data.columns if col != 'Label']
    X = data[feature_cols]
    
    print(f"特征数量 : {len(feature_cols)}")
    
    # 1. 选择典型特征绘制分布直方图
    print("\n【典型特征分布】")
    
    # 选择不同类型的代表性特征
    selected_features = [
        'Flow Duration',      # 流持续时间
        'Total Fwd Packets',  # 前向包总数
        'Flow Bytes/s',       # 流字节速率
        'Fwd IAT Mean',       # 前向到达间隔均值
        'FIN Flag Count',     # FIN 标志计数
        'Packet Length Mean'  # 包长度均值
    ]
    
    plot_feature_distributions(X, selected_features)
    
    # 释放内存
    del data
    import gc
    gc.collect()
    
    # 2. 特征相关性分析
    print("\n【特征相关性分析】")
    plot_correlation_heatmap(X)
    
    # 3. 特征统计描述
    print("\n【特征统计描述 Top 10】")
    desc_stats = X.describe().T
    
    # 计算偏度和峰度
    desc_stats['Skewness'] = X.skew()
    desc_stats['Kurtosis'] = X.kurtosis()
    
    print(desc_stats.round(2).head(10))
    
    # 保存统计信息
    desc_stats.to_csv('data/feature_statistics.csv', encoding='utf-8-sig')
    print(f"\n✓ 特征统计信息已保存")
    
    # 生成论文用表：典型特征统计描述 Top 20
    print(f"\n【生成论文表格数据：典型特征统计描述】")
    top_features_stats = desc_stats.sort_values('Skewness', key=abs, ascending=False).head(20)
    top_features_stats.to_csv('data/feature_statistics_top20.csv', encoding='utf-8-sig')
    print(f"✓ 典型特征统计描述 Top 20 已保存至 data/feature_statistics_top20.csv")


def plot_feature_distributions(X, features):
    """绘制特征分布直方图和箱线图"""
    import gc
    
    fig, axes = plt.subplots(len(features), 2, figsize=(14, 5*len(features)))
    
    if len(features) == 1:
        axes = axes.reshape(1, -1)
    
    for i, feature in enumerate(features):
        if feature not in X.columns:
            continue
            
        # 左图：直方图 + KDE
        sns.histplot(X[feature], kde=True, ax=axes[i, 0], color='steelblue')
        axes[i, 0].set_title(f'{feature} - 分布直方图', fontsize=12, fontweight='bold')
        axes[i, 0].set_xlabel('')
        axes[i, 0].grid(axis='y', alpha=0.3)
        
        # 右图：箱线图
        sns.boxplot(y=X[feature], ax=axes[i, 1], color='lightcoral')
        axes[i, 1].set_title(f'{feature} - 箱线图', fontsize=12, fontweight='bold')
        axes[i, 1].set_ylabel('')
        axes[i, 1].grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('figures/3-2_feature_distributions.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print(f"✓ 典型特征分布图已保存至 figures/3-2_feature_distributions.png")
    
    # 释放内存
    plt.close('all')
    gc.collect()


def plot_correlation_heatmap(X):
    """绘制特征相关性热力图"""
    # 如果特征太多，进一步降采样计算相关性
    n_samples, n_features = X.shape
    print(f"计算相关性矩阵：{n_samples:,} 样本 × {n_features} 特征")
    
    # 对于超大数据集，使用更小的样本计算相关性
    if n_samples > 100000:
        print("  - 样本量较大，降采样至 10 万行计算相关性...")
        X_corr = X.sample(n=100000, random_state=42)
    else:
        X_corr = X
    
    # 计算相关系数矩阵
    corr_matrix = X_corr.corr(method='pearson')
    
    # 释放内存
    del X_corr
    import gc
    gc.collect()
    
    # 筛选高相关性特征（可选）
    plt.figure(figsize=(16, 14))
    
    # 使用三角矩阵
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    
    sns.heatmap(corr_matrix, 
                mask=mask,
                cmap='RdBu_r', 
                center=0,
                square=True, 
                linewidths=0.5,
                cbar_kws={"shrink": 0.8},
                annot=False)
    
    plt.title('图 3-3 原始特征相关性热力图 (部分)', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('figures/3-3_correlation_heatmap.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # 释放内存
    plt.close('all')
    gc.collect()
    
    # 找出高度相关的特征对
    high_corr_pairs = []
    for i in range(len(corr_matrix.columns)):
        for j in range(i+1, len(corr_matrix.columns)):
            corr_val = abs(corr_matrix.iloc[i, j])
            if corr_val > 0.8:  # 高相关性阈值
                high_corr_pairs.append({
                    '特征 1': corr_matrix.columns[i],
                    '特征 2': corr_matrix.columns[j],
                    '相关系数': round(corr_val, 3)
                })
    
    if high_corr_pairs:
        high_corr_df = pd.DataFrame(high_corr_pairs).sort_values('相关系数', ascending=False)
        print(f"\n高度相关的特征对 (|r| > 0.8):")
        print(high_corr_df.head(10).to_string(index=False))
        
        # 保存
        high_corr_df.to_csv('data/high_correlation_pairs.csv', index=False, encoding='utf-8-sig')
        print(f"✓ 高相关特征对已保存")
        
        # 生成论文用表：完全相关的特征对（r=1.0）
        perfect_corr = high_corr_df[high_corr_df['相关系数'] == 1.0]
        if len(perfect_corr) > 0:
            perfect_corr.to_csv('data/perfect_correlation_pairs.csv', index=False, encoding='utf-8-sig')
            print(f"✓ 完全相关特征对（r=1.0）已保存至 data/perfect_correlation_pairs.csv")
    
    print(f"✓ 相关性热力图已保存至 figures/3-3_correlation_heatmap.png")


def analyze_feature_limitations():
    """分析原始特征的局限性"""
    print("\n" + "="*80)
    print("3.2.2 原始特征局限性")
    print("="*80)
    
    # 使用更小的采样比例
    data = load_data_sampled('data/train_processed.csv', sample_frac=0.15, max_rows=200000)
    feature_cols = [col for col in data.columns if col != 'Label']
    X = data[feature_cols]
    
    limitations = []
    
    # 1. 方差过小的特征
    print("\n【方差过小的特征】")
    variance = X.var()
    low_var_features = variance[variance < 0.1].index.tolist()
    if low_var_features:
        print(f"  方差 < 0.1 的特征数 : {len(low_var_features)}")
        for feat in low_var_features[:5]:
            print(f"    {feat}: {variance[feat]:.6f}")
        limitations.extend([(f, '低方差') for f in low_var_features[:5]])
    
    # 2. 缺失值较多的特征
    print("\n【缺失值较多的特征】")
    missing = (X.isnull().sum() / len(X) * 100).sort_values(ascending=False)
    high_missing = missing[missing > 5].index.tolist()
    if high_missing:
        print(f"  缺失 > 5% 的特征数 : {len(high_missing)}")
        for feat in high_missing[:5]:
            print(f"    {feat}: {missing[feat]:.2f}%")
        limitations.extend([(f, '高缺失率') for f in high_missing[:5]])
    
    # 3. 高度偏态分布
    print("\n【高度偏态分布的特征】")
    skewness = X.skew().abs().sort_values(ascending=False)
    high_skew = skewness[skewness > 3].index.tolist()
    if high_skew:
        print(f"  偏度 > 3 的特征数 : {len(high_skew)}")
        for feat in high_skew[:5]:
            print(f"    {feat}: 偏度={X[feat].skew():.2f}")
        limitations.extend([(f, '高度偏态') for f in high_skew[:5]])
    
    # 4. 存在大量零值的特征
    print("\n【大量零值的特征】")
    zero_ratio = (X == 0).sum() / len(X) * 100
    high_zero = zero_ratio[zero_ratio > 50].sort_values(ascending=False)
    if len(high_zero) > 0:
        print(f"  零值 > 50% 的特征数 : {len(high_zero)}")
        for feat in high_zero.index[:5]:
            print(f"    {feat}: {zero_ratio[feat]:.2f}%")
        limitations.extend([(f, '高零值率') for f in high_zero.index[:5]])
    
    print(f"\n总结原始特征局限性:")
    print(f"  1. 部分特征方差过小，区分能力有限")
    print(f"  2. 某些特征存在大量缺失或零值")
    print(f"  3. 许多特征呈高度偏态分布")
    print(f"  4. 特征间存在高度相关性，冗余明显")
    print(f"  5. 缺乏针对特定攻击类型的专属特征")
    
    # 保存局限性分析
    lim_df = pd.DataFrame(limitations, columns=['特征', '局限性类型'])
    lim_df.to_csv('data/feature_limitations.csv', index=False, encoding='utf-8-sig')
    print(f"\n✓ 特征局限性分析已保存")
    
    # 释放内存
    del data, X
    import gc
    gc.collect()


def main():
    """主函数"""
    print("\n" + "="*80)
    print("3.2 节 原始特征分析")
    print("="*80)
    
    # 创建 figures 目录
    import os
    os.makedirs('figures', exist_ok=True)
    
    # 3.2.1 特征分布和相关性分析
    analyze_feature_distribution()
    
    # 3.2.2 原始特征局限性
    analyze_feature_limitations()
    
    print("\n" + "="*80)
    print("3.2 节 原始特征分析 完成!")
    print("="*80)


if __name__ == '__main__':
    main()
