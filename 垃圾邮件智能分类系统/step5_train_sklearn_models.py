"""
垃圾邮件分类系统 - Step 5: 使用 sklearn 训练模型（增强版）
基于阶段一和阶段二的增强数据进行模型训练
整合 Jupyter Notebook 中的先进方法
"""

import os
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix, precision_score, recall_score, f1_score
from scipy.sparse import hstack
import joblib
import json
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib
from matplotlib.font_manager import FontProperties

# 设置中文字体（修复中文显示问题）
# 优先使用 Windows 系统字体
if os.name == 'nt':  # Windows
    matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'SimSun', 'DejaVu Sans']
else:
    matplotlib.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'DejaVu Sans']

matplotlib.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
matplotlib.rcParams['svg.fonttype'] = 'none'  # SVG 输出时将文本作为文本而非路径

# 强制使用 Agg 后端避免警告
matplotlib.use('Agg')

# 验证字体设置
print("=" * 70)
print("检查 matplotlib 配置...")
print(f"当前使用的字体：{matplotlib.rcParams['font.sans-serif']}")
print(f"Unicode 负号处理：{matplotlib.rcParams['axes.unicode_minus']}")
print(f"Matplotlib 后端：{matplotlib.get_backend()}")
print("=" * 70)

print("=" * 70)
print("Step 5: 使用 sklearn 训练模型（增强版）")
print("=" * 70)

# ============================================
# 1. 读取增强数据
# ============================================

print("\n步骤 1: 读取增强数据")
print("-" * 70)

# 使用增强版数据（包含停用词移除后的 processed_text）
data_file = "data/email_for_modeling_enhanced.csv"

if not os.path.exists(data_file):
    print(f"❌ 增强数据文件不存在：{data_file}")
    print("请先运行 step2_5_remove_stopwords.py")
    exit(1)

df = pd.read_csv(data_file, encoding='utf-8-sig')
print(f"✓ 加载增强数据：{len(df)} 条记录")
print(f"列名：{list(df.columns)}")

# 查看标签分布
print(f"\n标签分布:")
print(df['label'].value_counts())

# 处理空值
df['processed_text'] = df['processed_text'].fillna('').astype(str)
df = df[df['processed_text'].str.strip() != '']
print(f"✓ 处理后剩余：{len(df)} 条记录")

# ============================================
# 2. 划分训练集、验证集和测试集
# ============================================

print("\n" + "=" * 70)
print("步骤 2: 划分训练集、验证集和测试集")
print("=" * 70)

X = df['processed_text']
y = df['label']

# 采用两层划分策略：先划分出测试集，再从剩余数据中划分验证集
# 第一层：划分出 20% 作为测试集
X_train_val, X_test, y_train_val, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 第二层：从训练集中划分出 20% 作为验证集（占总数据的 16%）
X_train, X_val, y_train, y_val = train_test_split(
    X_train_val, y_train_val, test_size=0.2, random_state=42, stratify=y_train_val
)

print(f"训练集大小：{len(X_train):,} ({len(X_train)/len(X)*100:.1f}%)")
print(f"验证集大小：{len(X_val):,} ({len(X_val)/len(X)*100:.1f}%)")
print(f"测试集大小：{len(X_test):,} ({len(X_test)/len(X)*100:.1f}%)")

print(f"\n训练集标签分布:\n{y_train.value_counts()}")
print(f"\n验证集标签分布:\n{y_val.value_counts()}")
print(f"\n测试集标签分布:\n{y_test.value_counts()}")

# 保存完整的数据集划分 CSV 文件
print("\n正在保存数据集划分 CSV 文件...")

# 创建数据集划分标记
data_with_split = df.copy()
data_with_split['split'] = 'train'  # 默认为训练集
data_with_split.loc[X_val.index, 'split'] = 'val'  # 验证集
data_with_split.loc[X_test.index, 'split'] = 'test'  # 测试集

# 保存为 CSV
csv_path = 'data/data_with_split.csv'
data_with_split.to_csv(csv_path, index=False, encoding='utf-8-sig')
print(f"✓ 数据集划分 CSV 已保存：{csv_path}")
print(f"  - 训练集：{len(X_train):,} 样本")
print(f"  - 验证集：{len(X_val):,} 样本")
print(f"  - 测试集：{len(X_test):,} 样本")

# 同时保存验证集和测试集的单独 CSV 文件
val_df = df.loc[X_val.index].copy()
test_df = df.loc[X_test.index].copy()

val_df.to_csv('data/validation_set.csv', index=False, encoding='utf-8-sig')
test_df.to_csv('data/test_set.csv', index=False, encoding='utf-8-sig')
print(f"✓ 验证集 CSV 已保存：data/validation_set.csv ({len(val_df):,} 样本)")
print(f"✓ 测试集 CSV 已保存：data/test_set.csv ({len(test_df):,} 样本)")

# 保存验证集用于后续分析
val_indices = X_val.index.tolist()
train_indices = X_train.index.tolist()
test_indices = X_test.index.tolist()

partition_info = {
    'train_size': len(X_train),
    'val_size': len(X_val),
    'test_size': len(X_test),
    'train_ratio': float(len(X_train)/len(X)),
    'val_ratio': float(len(X_val)/len(X)),
    'test_ratio': float(len(X_test)/len(X)),
    'random_state': 42,
    'stratified': True,
    'train_indices': train_indices[:10],  # 仅保存前 10 个用于参考
    'val_indices': val_indices[:10],
    'test_indices': test_indices[:10],
    'csv_files': {
        'full_data': 'data/data_with_split.csv',
        'validation': 'data/validation_set.csv',
        'test': 'data/test_set.csv'
    }
}

with open('models/data_partition_info.json', 'w', encoding='utf-8') as f:
    json.dump(partition_info, f, indent=2, ensure_ascii=False)
print(f"\n✓ 数据集划分信息已保存到 models/data_partition_info.json")

# ============================================
# 3.5 使用验证集进行关键模型超参数调优
# ============================================

print("\n" + "=" * 70)
print("步骤 3.5: 使用验证集进行超参数调优")
print("=" * 70)

# 只对 TF-IDF 向量化器进行参数调优（使用训练集 + 验证集）
print("\n正在优化 TF-IDF 参数...")

# 定义参数网格
param_grid = {
    'max_features': [300, 500],
    'ngram_range': [(1, 1), (1, 2)],
    'min_df': [3, 5]
}

# 使用朴素贝叶斯作为基础模型进行快速评估
base_model = MultinomialNB(alpha=1.0)

best_val_score = 0
best_params = None
best_vectorizer = None

print("正在进行网格搜索...")
for max_feat in param_grid['max_features']:
    for ngram in param_grid['ngram_range']:
        for min_df_val in param_grid['min_df']:
            # 创建新的向量化器
            temp_vectorizer = TfidfVectorizer(
                max_features=max_feat,
                ngram_range=ngram,
                min_df=min_df_val,
                max_df=0.9,
                sublinear_tf=True,
                norm='l2',
                dtype=np.float32
            )
            
            # 拟合训练集
            X_train_temp = temp_vectorizer.fit_transform(X_train)
            X_val_temp = temp_vectorizer.transform(X_val)
            
            # 训练模型
            base_model.fit(X_train_temp, y_train)
            
            # 在验证集上评估
            val_pred = base_model.predict(X_val_temp)
            val_score = accuracy_score(y_val, val_pred)
            
            params_str = f"max_features={max_feat}, ngram={ngram}, min_df={min_df_val}"
            print(f"  测试参数：{params_str} -> 验证集准确率：{val_score:.4f}")
            
            if val_score > best_val_score:
                best_val_score = val_score
                best_params = {
                    'max_features': max_feat,
                    'ngram_range': ngram,
                    'min_df': min_df_val
                }
                best_vectorizer = temp_vectorizer

print(f"\n✓ 最佳参数：{best_params}")
print(f"✓ 最佳验证集准确率：{best_val_score:.4f}")

# 使用最佳参数重新创建向量化器
if best_vectorizer:
    tfidf_vectorizer = best_vectorizer
    print(f"\n✓ 已更新 TF-IDF 向量化器参数")

# 使用最佳向量化器重新提取特征
print("\n使用最优参数重新提取特征...")
X_train_tfidf = tfidf_vectorizer.fit_transform(X_train)
X_val_tfidf = tfidf_vectorizer.transform(X_val)
X_test_tfidf = tfidf_vectorizer.transform(X_test)

print(f"✓ 最终 TF-IDF 特征矩阵形状：{X_train_tfidf.shape}")

# 保存验证集性能对比
val_comparison = {
    'best_params': best_params,
    'best_val_accuracy': float(best_val_score),
    'final_feature_count': int(X_train_tfidf.shape[1])
}

with open('models/tfidf_param_tuning.json', 'w', encoding='utf-8') as f:
    json.dump(val_comparison, f, indent=2, ensure_ascii=False)
print(f"✓ 参数调优结果已保存到 models/tfidf_param_tuning.json")

# ============================================
# 4. 卡方检验特征选择
# ============================================

print("\n" + "=" * 70)
print("步骤 4: 卡方检验特征选择")
print("=" * 70)

from sklearn.feature_selection import chi2, SelectKBest

# 使用卡方检验进行特征选择
k_features = 300  # 选择前 k 个最重要的特征
chi2_selector = SelectKBest(score_func=chi2, k=k_features)

print(f"正在进行卡方检验，选择前 {k_features} 个最重要特征...")
X_train_chi2 = chi2_selector.fit_transform(X_train_tfidf, y_train)
X_val_chi2 = chi2_selector.transform(X_val_tfidf)
X_test_chi2 = chi2_selector.transform(X_test_tfidf)

# 获取卡方统计量和 p 值
chi2_scores = chi2_selector.scores_
p_values = chi2_selector.pvalues_

print(f"✓ 卡方检验完成:")
print(f"  原始特征数：{X_train_tfidf.shape[1]}")
print(f"  选择后特征数：{X_train_chi2.shape[1]}")
print(f"  特征保留比例：{X_train_chi2.shape[1] / X_train_tfidf.shape[1] * 100:.1f}%")

# 显示卡方统计量最高的特征
feature_names = tfidf_vectorizer.get_feature_names_out()
support_mask = chi2_selector.get_support()
supported_features = [name for name, supported in zip(feature_names, support_mask) if supported]

print(f"\n卡方统计量最高的前 20 个特征:")
top_k_indices = np.argsort(chi2_scores[support_mask])[::-1][:20]
for idx in top_k_indices:
    feature_idx = np.where(support_mask)[0][idx]
    print(f"  {supported_features[idx]:30s}: χ²={chi2_scores[feature_idx]:.4f}, p={p_values[feature_idx]:.6f}")

# 保存卡方检验结果
chi2_results = {
    'original_features': int(X_train_tfidf.shape[1]),
    'selected_features': int(X_train_chi2.shape[1]),
    'selection_ratio': float(X_train_chi2.shape[1] / X_train_tfidf.shape[1]),
    'top_20_features': [
        {
            'feature': supported_features[i],
            'chi2_score': float(chi2_scores[np.where(support_mask)[0][top_k_indices[i]]]),
            'p_value': float(p_values[np.where(support_mask)[0][top_k_indices[i]]])
        }
        for i in range(min(20, len(supported_features)))
    ]
}

import json
with open('models/chi2_feature_selection.json', 'w', encoding='utf-8') as f:
    json.dump(chi2_results, f, indent=2, ensure_ascii=False)
print(f"\n✓ 卡方检验结果已保存到 models/chi2_feature_selection.json")

# 保存卡方选择器
chi2_selector_path = 'models/chi2_selector.pkl'
joblib.dump(chi2_selector, chi2_selector_path)
print(f"✓ 卡方特征选择器已保存到 {chi2_selector_path}")

# ============================================
# 3.5 卡方检验可视化
# ============================================

print("\n生成卡方检验可视化图表...")

# 获取所有特征的卡方统计量（按大小排序）
all_chi2_scores = chi2_scores[support_mask]
all_supported_features = supported_features
sorted_indices = np.argsort(all_chi2_scores)[::-1]

# 图表 1: Top 30 特征的卡方统计量柱状图
fig_chi1, ax_chi1 = plt.subplots(figsize=(14, 8))

top_n = min(30, len(sorted_indices))
top_indices = sorted_indices[:top_n]
top_features = [all_supported_features[i] for i in top_indices]
top_scores = all_chi2_scores[top_indices]

# 为了显示更清晰，将特征名缩短
short_features = []
for feat in top_features:
    if len(feat) > 20:
        short_features.append(feat[:17] + '...')
    else:
        short_features.append(feat)

colors_chi = plt.cm.Reds(np.linspace(0.3, 0.9, top_n))
bars = ax_chi1.barh(range(top_n), top_scores, color=colors_chi, alpha=0.8)
ax_chi1.set_yticks(range(top_n))
ax_chi1.set_yticklabels(short_features, fontsize=9)
ax_chi1.set_xlabel(r'卡方统计量 ($\chi^2$)', fontsize=12)
ax_chi1.set_title('Top 30 特征的卡方统计量（与垃圾邮件标签的相关性）', fontsize=14, fontweight='bold')
ax_chi1.invert_yaxis()  # 值最大的在顶部
ax_chi1.grid(True, alpha=0.3, axis='x')

# 添加数值标签
for i, score in enumerate(top_scores):
    ax_chi1.text(score + max(top_scores)*0.01, i, f'{score:.1f}', va='center', fontsize=8)

plt.tight_layout()
fig_chi1.savefig('results/chi2_top30_features.png', dpi=300, bbox_inches='tight')
print(f"✓ 卡方统计量 Top30 图已保存到 results/chi2_top30_features.png")
plt.close(fig_chi1)

# 图表 2: p 值分布直方图
fig_chi2, axes_chi2 = plt.subplots(1, 2, figsize=(16, 6))

# 左图：所有选中特征的 p 值分布（对数坐标）
p_vals_selected = p_values[support_mask]
axes_chi2[0].hist(p_vals_selected[p_vals_selected > 0], bins=50, color='#36D1DC', alpha=0.7, edgecolor='black')
axes_chi2[0].set_xlabel('p 值', fontsize=12)
axes_chi2[0].set_ylabel('特征数量', fontsize=12)
axes_chi2[0].set_title('选中特征的 p 值分布', fontsize=14, fontweight='bold')
axes_chi2[0].set_xscale('log')  # 对数坐标
axes_chi2[0].grid(True, alpha=0.3, axis='both')

# 添加中位数线
median_p = np.median(p_vals_selected[p_vals_selected > 0])
axes_chi2[0].axvline(x=median_p, color='red', linestyle='--', linewidth=2, label=f'中位数：{median_p:.2e}')
axes_chi2[0].legend()

# 右图：卡方统计量分布
axes_chi2[1].hist(all_chi2_scores, bins=50, color='#FF6B6B', alpha=0.7, edgecolor='black')
axes_chi2[1].set_xlabel(r'卡方统计量 ($\chi^2$)', fontsize=12)
axes_chi2[1].set_ylabel('特征数量', fontsize=12)
axes_chi2[1].set_title('选中特征的卡方统计量分布', fontsize=14, fontweight='bold')
axes_chi2[1].grid(True, alpha=0.3, axis='both')

# 添加阈值线
threshold_chi2 = np.percentile(all_chi2_scores, 75)
axes_chi2[1].axvline(x=threshold_chi2, color='green', linestyle='--', linewidth=2, label=f'75% 分位数：{threshold_chi2:.1f}')
axes_chi2[1].legend()

plt.tight_layout()
fig_chi2.savefig('results/chi2_pvalue_distribution.png', dpi=300, bbox_inches='tight')
print(f"✓ 卡方 p 值和统计量分布图已保存到 results/chi2_pvalue_distribution.png")
plt.close(fig_chi2)

# 图表 3: 特征选择效果对比（特征数量 vs 累计卡方值）
fig_chi3, ax_chi3 = plt.subplots(figsize=(12, 6))

cumulative_chi2 = np.cumsum(all_chi2_scores[sorted_indices])
num_features = range(1, len(sorted_indices) + 1)

ax_chi3.plot(num_features, cumulative_chi2, linewidth=2, color='#5F27CD')
ax_chi3.set_xlabel('特征数量', fontsize=12)
ax_chi3.set_ylabel('累计卡方统计量', fontsize=12)
ax_chi3.set_title('特征数量与累计卡方统计量的关系', fontsize=14, fontweight='bold')
ax_chi3.grid(True, alpha=0.3)

# 标记当前选择的特征数
ax_chi3.axvline(x=k_features, color='red', linestyle='--', linewidth=2, label=f'当前选择：k={k_features}')
ax_chi3.legend()

plt.tight_layout()
fig_chi3.savefig('results/chi2_cumulative_features.png', dpi=300, bbox_inches='tight')
print(f"✓ 累计卡方统计量图已保存到 results/chi2_cumulative_features.png")
plt.close(fig_chi3)

# ============================================
# 4. 训练多个模型
# ============================================

print("\n" + "=" * 70)
print("步骤 4: 训练多个模型")
print("=" * 70)

models = {
    '朴素贝叶斯': MultinomialNB(alpha=1.0),  # Laplace 平滑
    '逻辑回归': LogisticRegression(
        max_iter=1000,
        C=1.0,
        solver='lbfgs',
        random_state=42,
        n_jobs=-1
    ),
    '线性 SVM': LinearSVC(
        C=1.0,
        random_state=42,
        max_iter=2000
    ),
    '随机森林': RandomForestClassifier(
        n_estimators=100,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
}

results = {}

for model_name, model in models.items():
    print(f"\n正在训练 {model_name}...")
    
    # 使用卡方检验后的特征进行训练
    model.fit(X_train_chi2, y_train)
    
    # 在验证集上评估
    y_val_pred = model.predict(X_val_chi2)
    val_accuracy = accuracy_score(y_val, y_val_pred)
    
    # 在测试集上评估
    y_pred = model.predict(X_test_chi2)
    test_accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='weighted')
    recall = recall_score(y_test, y_pred, average='weighted')
    f1 = f1_score(y_test, y_pred, average='weighted')
    
    results[model_name] = {
        'model': model,
        'accuracy': test_accuracy,
        'precision': precision,
        'recall': recall,
        'f1': f1,
        'y_pred': y_pred,
        'val_accuracy': val_accuracy,  # 验证集准确率
        'train_accuracy': model.score(X_train_chi2, y_train)  # 训练集准确率
    }
    
    print(f"  训练集准确率：{results[model_name]['train_accuracy']:.4f}")
    print(f"  验证集准确率：{val_accuracy:.4f}")
    print(f"  ✓ 测试集准确率：{test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
    print(f"  ✓ 精确率：{precision:.4f}")
    print(f"  ✓ 召回率：{recall:.4f}")
    print(f"  ✓ F1 分数：{f1:.4f}")

# ============================================
# 5. 模型性能对比
# ============================================

print("\n" + "=" * 70)
print("步骤 5: 模型性能对比")
print("=" * 70)

# 按准确率排序
sorted_models = sorted(results.items(), key=lambda x: x[1]['accuracy'], reverse=True)

print("\n模型性能排名（按准确率）:")
print("-" * 70)
for rank, (model_name, metrics) in enumerate(sorted_models, 1):
    marker = "🏆" if rank == 1 else ""
    print(f"{rank}. {marker}{model_name:12s}: {metrics['accuracy']:.4f} ({metrics['accuracy']*100:.2f}%), "
          f"F1={metrics['f1']:.4f}, P={metrics['precision']:.4f}, R={metrics['recall']:.4f}")

# ============================================
# 6. 详细评估报告
# ============================================

print("\n" + "=" * 70)
print("步骤 6: 详细评估报告")
print("=" * 70)

best_model_name = sorted_models[0][0]
best_model_data = results[best_model_name]

print(f"\n最佳模型：{best_model_name}")
print("-" * 70)
print(f"准确率：{best_model_data['accuracy']:.4f} ({best_model_data['accuracy']*100:.2f}%)")
print(f"精确率：{best_model_data['precision']:.4f}")
print(f"召回率：{best_model_data['recall']:.4f}")
print(f"F1 分数：{best_model_data['f1']:.4f}")

print(f"\n混淆矩阵:")
cm = confusion_matrix(y_test, best_model_data['y_pred'])
print(cm)

print(f"\n分类报告:")
print(classification_report(y_test, best_model_data['y_pred'], 
                            target_names=['正常邮件 (0)', '垃圾邮件 (1)']))

# ============================================
# 7. 保存所有模型
# ============================================

print("\n" + "=" * 70)
print("步骤 7: 保存所有模型")
print("=" * 70)

# 创建 models 目录
os.makedirs("models", exist_ok=True)

# 保存向量化器
vectorizer_path = "models/tfidf_vectorizer.pkl"
joblib.dump(tfidf_vectorizer, vectorizer_path)
print(f"✓ TF-IDF 向量化器已保存：{vectorizer_path}")

# 保存所有模型
model_type_map = {
    '朴素贝叶斯': 'naive_bayes',
    '逻辑回归': 'logistic_regression',
    '线性 SVM': 'linear_svm',
    '随机森林': 'random_forest'
}

print(f"\n正在保存 {len(models)} 个模型...")
print("-" * 70)

for model_name, model_data in results.items():
    model_type = model_type_map[model_name]
    model_path = f"models/spam_classifier_{model_type}.pkl"
    
    # 保存模型
    joblib.dump(model_data['model'], model_path)
    print(f"✓ {model_name:12s} -> {model_path}")
    print(f"  准确率：{model_data['accuracy']:.4f} ({model_data['accuracy']*100:.2f}%)")
    
    # 保存每个模型的元数据
    model_metadata = {
        'model_type': model_type,
        'model_name': model_name,
        'accuracy': float(model_data['accuracy']),
        'precision': float(model_data['precision']),
        'recall': float(model_data['recall']),
        'f1': float(model_data['f1']),
        'training_samples': int(len(X_train)),
        'validation_samples': int(len(X_val)),
        'test_samples': int(len(X_test)),
        'train_accuracy': float(model_data['train_accuracy']),
        'val_accuracy': float(model_data['val_accuracy']),
        'test_accuracy': float(model_data['accuracy']),
        'features': {
            'vectorizer': 'TF-IDF',
            'max_features': best_params['max_features'] if best_params else 500,
            'ngram_range': list(best_params['ngram_range']) if best_params else [1, 2],
            'min_df': best_params['min_df'] if best_params else 5,
            'max_df': 0.9,
            'sublinear_tf': True,
            'chi2_features': k_features
        },
        'all_models_performance': {
            name: {
                'train_accuracy': float(metrics['train_accuracy']),
                'val_accuracy': float(metrics['val_accuracy']),
                'test_accuracy': float(metrics['accuracy']),
                'precision': float(metrics['precision']),
                'recall': float(metrics['recall']),
                'f1': float(metrics['f1'])
            }
            for name, metrics in results.items()
        },
        'training_date': datetime.now().isoformat(),
        'data_source': data_file
    }
    
    metadata_path = f"models/{model_type}_metadata.json"
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(model_metadata, f, indent=2, ensure_ascii=False)
    print(f"  元数据已保存：{metadata_path}")
    print()

# ============================================
# 8. 示例预测（使用所有模型）
# ============================================

print("\n" + "=" * 70)
print("步骤 8: 示例预测（使用所有模型）")
print("=" * 70)

# 创建测试样本
test_emails = [
    "Congratulations! You've won a $1000 Walmart gift card. Click here to claim now!",
    "Hi team, let's have a meeting tomorrow at 3pm to discuss the project",
    "URGENT!!! Make money fast from home!!! No experience needed!!!",
    "Thanks for your help on the presentation yesterday",
    "Buy viagra pills now! Best quality and lowest prices online!",
]

print("\n测试预测:")
print("-" * 70)

for email in test_emails:
    print(f"\n邮件：{email[:60]}...")
    print("-" * 70)
    
    # 向量化
    email_tfidf = tfidf_vectorizer.transform([email])
    
    # 应用卡方特征选择（与训练时相同的转换）
    email_chi2 = chi2_selector.transform(email_tfidf)
    
    # 使用所有模型进行预测
    for model_name, model_data in results.items():
        model = model_data['model']
        prediction = model.predict(email_chi2)[0]
        
        # 获取概率
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(email_chi2)[0]
        else:
            # LinearSVC 使用决策函数
            from scipy.special import expit
            decision = model.decision_function(email_chi2)[0]
            prob_positive = expit(decision)
            proba = np.array([1 - prob_positive, prob_positive])
        
        label = "🚫 垃圾邮件" if prediction == 1 else "✅ 正常邮件"
        confidence = max(proba) * 100
        
        print(f"  {model_name:12s}: {label} (置信度：{confidence:.2f}%)")

# ============================================
# 9. 生成训练报告
# ============================================

print("\n" + "=" * 70)
print("步骤 9: 生成训练报告")
print("=" * 70)

report_lines = []
report_lines.append("=" * 70)
report_lines.append("模型训练报告（sklearn 增强版）")
report_lines.append("=" * 70)
report_lines.append(f"\n训练日期：{datetime.now().isoformat()}")
report_lines.append(f"数据源：{data_file}")
report_lines.append(f"总样本数：{len(df):,}")

report_lines.append(f"\n📊 数据集划分:")
report_lines.append(f"  训练集：{len(X_train):,} ({len(X_train)/len(X)*100:.1f}%)")
report_lines.append(f"  验证集：{len(X_val):,} ({len(X_val)/len(X)*100:.1f}%)")
report_lines.append(f"  测试集：{len(X_test):,} ({len(X_test)/len(X)*100:.1f}%)")

report_lines.append(f"\n🔧 特征工程:")
report_lines.append(f"  向量化方法：TF-IDF")
report_lines.append(f"  最大特征数：{best_params['max_features'] if best_params else 500}")
report_lines.append(f"  N-gram 范围：{best_params['ngram_range'] if best_params else (1, 2)}")
report_lines.append(f"  最小文档频率：{best_params['min_df'] if best_params else 5}")
report_lines.append(f"  最大文档频率：90%")
report_lines.append(f"  子线性 TF：是")
report_lines.append(f"  特征选择：卡方检验 (Chi-Square)")
report_lines.append(f"  最终特征数：{k_features}")

report_lines.append(f"\n🏆 最佳模型：{best_model_name}")
report_lines.append(f"  准确率：{best_model_data['accuracy']:.4f} ({best_model_data['accuracy']*100:.2f}%)")
report_lines.append(f"  精确率：{best_model_data['precision']:.4f}")
report_lines.append(f"  召回率：{best_model_data['recall']:.4f}")
report_lines.append(f"  F1 分数：{best_model_data['f1']:.4f}")

report_lines.append(f"\n📈 所有模型性能对比:")
for rank, (name, metrics) in enumerate(sorted_models, 1):
    marker = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else ""
    report_lines.append(f"  {rank}. {marker}{name:12s}: Acc={metrics['accuracy']:.4f}, "
                       f"P={metrics['precision']:.4f}, R={metrics['recall']:.4f}, "
                       f"F1={metrics['f1']:.4f}")

report_lines.append(f"\n💾 保存的文件:")
report_lines.append(f"  向量化器：{vectorizer_path}")
report_lines.append(f"  模型文件 (4 个):")
for model_name in models.keys():
    model_type = model_type_map[model_name]
    report_lines.append(f"    - models/spam_classifier_{model_type}.pkl")
report_lines.append(f"  元数据文件 (4 个):")
for model_name in models.keys():
    model_type = model_type_map[model_name]
    report_lines.append(f"    - models/{model_type}_metadata.json")

report_lines.append(f"\n💡 建议:")
report_lines.append(f"  1. 使用最佳模型进行生产环境部署")
report_lines.append(f"  2. 定期重新训练以保持模型性能")
report_lines.append(f"  3. 监控模型在真实数据上的表现")
report_lines.append(f"  4. 考虑集成多个模型以进一步提升性能")

report_lines.append("\n" + "=" * 70)

# 保存报告
report_text = '\n'.join(report_lines)
with open("models/model_training_report.txt", 'w', encoding='utf-8') as f:
    f.write(report_text)

print(report_text)
print(f"\n✓ 训练报告已保存：models/model_training_report.txt")

print("\n" + "=" * 70)
print("Step 5: 使用 sklearn 训练模型 - 完成!")
print("=" * 70)

print(f"\n下一步:")
print(f"  1. 运行 streamlit run app.py 启动 Web 应用")
print(f"  2. 在应用中测试所有 4 个模型")
print(f"  3. 查看 models/model_training_report.txt 了解详细信息")
print(f"  4. 检查 models/ 目录确认所有模型已保存")
