"""
垃圾邮件分类系统 - Step 6: 快速训练并保存所有模型
不使用 GridSearchCV，使用默认参数快速训练
"""

import os
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, classification_report
import joblib
import json
from datetime import datetime

print("=" * 70)
print("Step 6: 快速训练并保存所有模型")
print("=" * 70)

# ============================================
# 1. 读取数据
# ============================================

print("\n步骤 1: 读取增强数据")
print("-" * 70)

data_file = "data/email_for_modeling_enhanced.csv"
df = pd.read_csv(data_file, encoding='utf-8-sig')
print(f"✓ 加载数据：{len(df)} 条记录")

# 处理空值
df['processed_text'] = df['processed_text'].fillna('').astype(str)
df = df[df['processed_text'].str.strip() != '']
print(f"✓ 处理后剩余：{len(df)} 条记录")

# ============================================
# 2. 划分数据集
# ============================================

print("\n" + "=" * 70)
print("步骤 2: 划分训练集和测试集")
print("=" * 70)

X = df['processed_text']
y = df['label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"训练集大小：{len(X_train):,} ({len(X_train)/len(X)*100:.1f}%)")
print(f"测试集大小：{len(X_test):,} ({len(X_test)/len(X)*100:.1f}%)")

# ============================================
# 3. TF-IDF 特征提取
# ============================================

print("\n" + "=" * 70)
print("步骤 3: TF-IDF 特征提取")
print("=" * 70)

tfidf_vectorizer = TfidfVectorizer(
    max_features=500,
    ngram_range=(1, 2),
    min_df=5,
    max_df=0.9,
    sublinear_tf=True,
    norm='l2',
    dtype=np.float32
)

print("正在拟合 TF-IDF 向量化器...")
X_train_tfidf = tfidf_vectorizer.fit_transform(X_train)
X_test_tfidf = tfidf_vectorizer.transform(X_test)

print(f"✓ TF-IDF 特征矩阵形状：{X_train_tfidf.shape}")

# 保存向量化器
os.makedirs("models", exist_ok=True)
vectorizer_path = "models/tfidf_vectorizer.pkl"
joblib.dump(tfidf_vectorizer, vectorizer_path)
print(f"✓ 向量化器已保存：{vectorizer_path}")

# ============================================
# 4. 训练所有模型
# ============================================

print("\n" + "=" * 70)
print("步骤 4: 训练所有模型")
print("=" * 70)

models = {
    'naive_bayes': MultinomialNB(alpha=1.0),
    'logistic_regression': LogisticRegression(
        max_iter=1000,
        C=1.0,
        solver='lbfgs',
        random_state=42,
        n_jobs=-1
    ),
    'random_forest': RandomForestClassifier(
        n_estimators=100,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ),
    'linear_svm': LinearSVC(
        C=1.0,
        random_state=42,
        max_iter=2000
    )
}

results = {}

for model_name, model in models.items():
    print(f"\n正在训练 {model_name}...")
    
    # 训练模型
    model.fit(X_train_tfidf, y_train)
    
    # 预测
    y_pred = model.predict(X_test_tfidf)
    
    # 计算准确率
    accuracy = accuracy_score(y_test, y_pred)
    
    results[model_name] = {
        'model': model,
        'accuracy': accuracy
    }
    
    print(f"  ✓ 准确率：{accuracy:.4f} ({accuracy*100:.2f}%)")

# ============================================
# 5. 保存所有模型
# ============================================

print("\n" + "=" * 70)
print("步骤 5: 保存所有模型")
print("=" * 70)

model_paths = {}

for model_name, model_data in results.items():
    model_path = f"models/spam_classifier_{model_name}.pkl"
    joblib.dump(model_data['model'], model_path)
    print(f"✓ {model_name}: {model_path}")
    model_paths[model_name] = model_path

# ============================================
# 6. 生成元数据
# ============================================

print("\n" + "=" * 70)
print("步骤 6: 生成元数据")
print("=" * 70)

# 找出最佳模型
best_model_name = max(results.items(), key=lambda x: x[1]['accuracy'])[0]
best_accuracy = results[best_model_name]['accuracy']

metadata = {
    'training_date': datetime.now().isoformat(),
    'data_source': data_file,
    'total_samples': int(len(df)),
    'train_samples': int(len(X_train)),
    'test_samples': int(len(X_test)),
    'vectorizer': {
        'type': 'TfidfVectorizer',
        'max_features': 500,
        'ngram_range': [1, 2],
        'min_df': 5,
        'max_df': 0.9,
        'sublinear_tf': True
    },
    'models_performance': {
        name: {
            'accuracy': float(data['accuracy']),
            'file': f"models/spam_classifier_{name}.pkl"
        }
        for name, data in results.items()
    },
    'best_model': {
        'name': best_model_name,
        'accuracy': float(best_accuracy)
    },
    'all_model_files': list(model_paths.values())
}

# 保存元数据
metadata_path = "models/model_metadata.json"
with open(metadata_path, 'w', encoding='utf-8') as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)
print(f"✓ 元数据已保存：{metadata_path}")

# ============================================
# 7. 生成训练报告
# ============================================

print("\n" + "=" * 70)
print("步骤 7: 生成训练报告")
print("=" * 70)

report_lines = []
report_lines.append("=" * 70)
report_lines.append("模型训练报告（快速版 - 无 GridSearchCV）")
report_lines.append("=" * 70)
report_lines.append(f"\n训练日期：{metadata['training_date']}")
report_lines.append(f"数据源：{data_file}")
report_lines.append(f"总样本数：{metadata['total_samples']:,}")

report_lines.append(f"\n📊 数据集划分:")
report_lines.append(f"  训练集：{metadata['train_samples']:,} ({metadata['train_samples']/metadata['total_samples']*100:.1f}%)")
report_lines.append(f"  测试集：{metadata['test_samples']:,} ({metadata['test_samples']/metadata['total_samples']*100:.1f}%)")

report_lines.append(f"\n🔧 特征工程:")
report_lines.append(f"  向量化方法：TF-IDF")
report_lines.append(f"  最大特征数：500")
report_lines.append(f"  N-gram 范围：(1, 2)")
report_lines.append(f"  最小文档频率：5")
report_lines.append(f"  最大文档频率：90%")
report_lines.append(f"  子线性 TF：是")

report_lines.append(f"\n🏆 模型性能排名:")
sorted_models = sorted(results.items(), key=lambda x: x[1]['accuracy'], reverse=True)
for rank, (name, data) in enumerate(sorted_models, 1):
    marker = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else ""
    report_lines.append(f"  {rank}. {marker}{name:20s}: {data['accuracy']:.4f} ({data['accuracy']*100:.2f}%)")

report_lines.append(f"\n💾 保存的模型文件:")
for name, path in model_paths.items():
    report_lines.append(f"  - {name}: {path}")

report_lines.append(f"\n📄 元数据文件：{metadata_path}")
report_lines.append(f"\n💡 说明:")
report_lines.append(f"  - 使用默认参数快速训练")
report_lines.append(f"  - 未使用 GridSearchCV 调参")
report_lines.append(f"  - 适合快速验证和部署")

report_lines.append("\n" + "=" * 70)

# 保存报告
report_text = '\n'.join(report_lines)
with open("models/quick_training_report.txt", 'w', encoding='utf-8') as f:
    f.write(report_text)

print(report_text)
print(f"\n✓ 报告已保存：models/quick_training_report.txt")

print("\n" + "=" * 70)
print("Step 6: 完成!")
print("=" * 70)
