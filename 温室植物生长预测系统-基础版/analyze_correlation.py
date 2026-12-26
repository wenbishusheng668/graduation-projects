"""
特征相关性分析 - 温室植物生长预测
分析特征之间的相关性以及与目标变量的关系
"""
import pandas as pd
import numpy as np
import json
from sklearn.preprocessing import LabelEncoder

print("=" * 80)
print("温室植物生长预测 - 特征相关性分析")
print("=" * 80)

# 1. 加载数据
print("\n[步骤 1] 加载数据...")
df = pd.read_csv('data/processed/greenhouse_processed.csv')
print(f"✓ 数据加载成功：{df.shape[0]} 条记录，{df.shape[1]} 个特征")

# 2. 分离特征和标签
print("\n[步骤 2] 准备数据...")
feature_cols = [col for col in df.columns if col != 'Class']
X = df[feature_cols]
y = df['Class']

# 编码目标变量
le = LabelEncoder()
y_encoded = le.fit_transform(y)

print(f"✓ 特征矩阵：{X.shape}")
print(f"✓ 目标变量：{len(np.unique(y))} 个类别")

# 3. 计算特征相关性矩阵
print("\n[步骤 3] 计算特征相关性矩阵...")
correlation_matrix = X.corr(method='pearson')
print("✓ 皮尔逊相关系数矩阵已计算")

# 4. 找出高度相关的特征对
print("\n[步骤 4] 识别高度相关的特征对...")
high_correlations = []
for i in range(len(correlation_matrix.columns)):
    for j in range(i+1, len(correlation_matrix.columns)):
        corr_value = correlation_matrix.iloc[i, j]
        if abs(corr_value) > 0.5:  # 阈值设为 0.5
            high_correlations.append({
                'feature1': correlation_matrix.columns[i],
                'feature2': correlation_matrix.columns[j],
                'correlation': float(corr_value),
                'strength': '强' if abs(corr_value) > 0.7 else '中'
            })

# 按相关性绝对值排序
high_correlations.sort(key=lambda x: abs(x['correlation']), reverse=True)

print(f"\n发现 {len(high_correlations)} 对中度以上相关的特征:")
print("-" * 80)
for i, corr in enumerate(high_correlations[:10], 1):
    print(f"{i}. {corr['feature1']} ↔ {corr['feature2']}: {corr['correlation']:.3f} "
          f"({corr['strength']}相关)")
print("-" * 80)

# 5. 特征与目标变量的相关性
print("\n[步骤 5] 分析特征与目标变量的相关性...")
# 创建临时 DataFrame
temp_df = X.copy()
temp_df['Class'] = y_encoded

feature_target_corr = temp_df.corr()['Class'].drop('Class')
feature_target_corr = feature_target_corr.abs().sort_values(ascending=False)

print("\n特征重要性排名（基于与目标变量的相关性）:")
print("-" * 80)
for i, (feature, corr) in enumerate(feature_target_corr.items(), 1):
    print(f"{i:2d}. {feature:<10} {corr:.4f}")
print("-" * 80)

# 6. 统计信息
print("\n[步骤 6] 生成统计报告...")
stats_report = {
    'dataset_info': {
        'samples': len(df),
        'features': len(feature_cols),
        'classes': len(np.unique(y))
    },
    'high_correlations': high_correlations,
    'feature_target_correlation': {str(k): float(v) for k, v in feature_target_corr.items()},
    'correlation_summary': {
        'total_pairs': len(high_correlations),
        'strong_correlations': len([c for c in high_correlations if c['strength'] == '强']),
        'moderate_correlations': len([c for c in high_correlations if c['strength'] == '中'])
    }
}

# 保存结果
with open('models/saved_models/correlation_analysis.json', 'w', encoding='utf-8') as f:
    json.dump(stats_report, f, ensure_ascii=False, indent=2)

print(f"\n✓ 分析报告已保存到：models/saved_models/correlation_analysis.json")

# 7. 建议
print("\n[步骤 7] 特征选择建议:")
print("=" * 80)
print("🔍 高度相关的特征可能表示多重共线性，建议:")
if high_correlations:
    print(f"  1. 考虑移除 {high_correlations[0]['feature1']} 或 {high_correlations[0]['feature2']}")
    print(f"     (相关性：{high_correlations[0]['correlation']:.3f})")

print("\n⭐ 最重要的特征:")
top_features = feature_target_corr.head(5).index.tolist()
for i, feat in enumerate(top_features, 1):
    print(f"  {i}. {feat} (相关系数：{feature_target_corr[feat]:.4f})")

print("\n💡 降维建议:")
print(f"  - 当前特征数：{len(feature_cols)}")
print(f"  - 建议保留前 {min(8, len(feature_cols))} 个重要特征")
print(f"  - 可尝试 PCA 降至 {min(6, len(feature_cols))} 个主成分")

print("\n" + "=" * 80)
print("✅ 特征相关性分析完成！")
print("=" * 80)
print()
