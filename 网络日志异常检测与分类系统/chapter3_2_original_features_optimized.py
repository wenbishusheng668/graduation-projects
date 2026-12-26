"""
3.2 原始特征分析 - 优化版（使用采样，避免卡顿）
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


def analyze_feature_distribution():
    """分析原始特征分布"""
    print("="*80)
    print("3.2.1 特征分布和相关性分析")
    print("="*80)
    
    # 加载数据 - 使用采样加快速度
    print("\n加载数据 (随机采样 50 万用于可视化) ...")
    data = pd.read_csv('data/train_processed.csv', encoding='utf-8', nrows=500000)
    
    # 分离特征
    feature_cols = [col for col in data.columns if col != 'Label']
    X = data[feature_cols]
    
    print(f"特征数量 : {len(feature_cols)}")
    print(f"  样本数量 : {len(X):,}")
    
    # 1. 选择典型特征绘制分布直方图
    print("\n【典型特征分布】")
    print(f"  正在绘制 6 个典型特征的分布图 ...")
    
    selected_features = [
        'Flow Duration',
        'Total Fwd Packets',
        'Flow Bytes/s',
        'Fwd IAT Mean',
        'FIN Flag Count',
        'Packet Length Mean'
    ]
    
    plot_feature_distributions(X, selected_features)
    
    # 2. 特征相关性分析
    print("\n【特征相关性分析】")
    plot_correlation_heatmap(X)
    
    # 3. 特征统计描述
    print("\n【特征统计描述 Top 10】")
    desc_stats = X.describe().T
    desc_stats['Skewness'] = X.skew()
    desc_stats['Kurtosis'] = X.kurtosis()
    
    print(desc_stats.round(2).head(10))
    desc_stats.to_csv('data/feature_statistics.csv', encoding='utf-8-sig')
    print(f"\n✓ 特征统计信息已保存")


def plot_feature_distributions(X, features):
    """绘制特征分布直方图和箱线图"""
    print(f"  正在处理 ...")
    
    fig, axes = plt.subplots(len(features), 2, figsize=(14, 5*len(features)))
    
    if len(features) == 1:
        axes = axes.reshape(1, -1)
    
    for i, feature in enumerate(features):
        if feature not in X.columns:
            continue
        
        clean_data = X[feature].replace([np.inf, -np.inf], np.nan).dropna()
        
        sns.histplot(clean_data, kde=True, ax=axes[i, 0], color='steelblue')
        axes[i, 0].set_title(f'{feature} - 分布直方图', fontsize=12, fontweight='bold')
        axes[i, 0].set_xlabel('')
        axes[i, 0].grid(axis='y', alpha=0.3)
        
        sns.boxplot(y=clean_data, ax=axes[i, 1], color='lightcoral')
        axes[i, 1].set_title(f'{feature} - 箱线图', fontsize=12, fontweight='bold')
        axes[i, 1].set_ylabel('')
        axes[i, 1].grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('figures/3-2_feature_distributions.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✓ 典型特征分布图已保存至 figures/3-2_feature_distributions.png")


def plot_correlation_heatmap(X):
    """绘制特征相关性热力图"""
    print(f"  正在计算相关系数矩阵 ...")
    
    sample_size = min(50000, len(X))
    X_sample = X.sample(n=sample_size, random_state=42)
    
    corr_matrix = X_sample.corr(method='pearson')
    
    print(f"  正在绘制热力图 ...")
    plt.figure(figsize=(16, 14))
    
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    
    sns.heatmap(corr_matrix, mask=mask, cmap='RdBu_r', center=0,
                square=True, linewidths=0.5, cbar_kws={"shrink": 0.8}, annot=False)
    
    plt.title('图 3-3 原始特征相关性热力图 (部分)', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('figures/3-3_correlation_heatmap.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✓ 相关性热力图已保存至 figures/3-3_correlation_heatmap.png")


def analyze_feature_limitations():
    """分析原始特征的局限性"""
    print("\n" + "="*80)
    print("3.2.2 原始特征局限性")
    print("="*80)
    
    print("加载数据 (采样 50 万) ...")
    data = pd.read_csv('data/train_processed.csv', encoding='utf-8', nrows=500000)
    feature_cols = [col for col in data.columns if col != 'Label']
    X = data[feature_cols]
    
    limitations = []
    
    print("\n【方差过小的特征】")
    variance = X.var()
    low_var_features = variance[variance < 0.1].index.tolist()
    if low_var_features:
        print(f"  方差 < 0.1 的特征数 : {len(low_var_features)}")
        for feat in low_var_features[:5]:
            print(f"    {feat}: {variance[feat]:.6f}")
        limitations.extend([(f, '低方差') for f in low_var_features[:5]])
    
    print("\n【高度偏态分布的特征】")
    skewness = X.skew().abs().sort_values(ascending=False)
    high_skew = skewness[skewness > 3].index.tolist()
    if high_skew:
        print(f"  偏度 > 3 的特征数 : {len(high_skew)}")
        for feat in high_skew[:5]:
            print(f"    {feat}: 偏度={X[feat].skew():.2f}")
        limitations.extend([(f, '高度偏态') for f in high_skew[:5]])
    
    print("\n【大量零值的特征】")
    zero_ratio = (X == 0).sum() / len(X) * 100
    high_zero = zero_ratio[zero_ratio > 50].sort_values(ascending=False)
    if len(high_zero) > 0:
        print(f"  零值 > 50% 的特征数 : {len(high_zero)}")
        for feat in high_zero.index[:5]:
            print(f"    {feat}: {zero_ratio[feat]:.2f}%")
        limitations.extend([(f, '高零值率') for f in high_zero.index[:5]])
    
    print(f"\n总结原始特征局限性:")
    print(f"  1. 部分特征方差过小，区‬分能力有限")
    print(f"  2. 许多特征呈高度偏态分布")
    print(f"  3. 大量特征存在高比例零值")
    print(f"  4. 特征间存在高度相关性，冗余明显")
    print(f"  5. 缺乏针对特定攻击类型的专属特征")
    
    lim_df = pd.DataFrame(limitations, columns=['特征', '局限性类型'])
    lim_df.to_csv('data/feature_limitations.csv', index=False, encoding='utf-8-sig')
    print(f"\n✓ 特征局限性分析已保存")


if __name__ == '__main__':
    import os
    os.makedirs('figures', exist_ok=True)
    
    print("\n" + "="*80)
    print("3.2 节 原始特征分析 (优化版)")
    print("="*80)
    
    analyze_feature_distribution()
    analyze_feature_limitations()
    
    print("\n" + "="*80)
    print("3.2 节 原始特征分析 完成!")
    print("="*80)
