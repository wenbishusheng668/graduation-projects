"""
垃圾邮件分类系统 - Step 3: 特征工程和模型训练 (sklearn 版本)
使用 sklearn 替代 PySpark，避免 Windows 下的 HADOOP_HOME 问题
"""

import os
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
import joblib
import json

print("=" * 60)
print("Step 3: 特征工程和模型训练 (sklearn 版本)")
print("=" * 60)

# ============================================
# 1. 读取处理后的数据
# ============================================

print("\n1. 读取清洗后的数据...")

df_pd = pd.read_csv("data/email_for_modeling.csv")
print(f"✓ Pandas 加载数据：{len(df_pd)} 条记录")

# 处理空值
df_pd["subject_clean"] = df_pd["subject_clean"].fillna("")
df_pd["body_clean"] = df_pd["body_clean"].fillna("")
df_pd["text"] = df_pd["subject_clean"] + " " + df_pd["body_clean"]
df_pd = df_pd[df_pd["text"].str.strip() != ""]

print(f"✓ 处理后剩余：{len(df_pd)} 条记录")
print(f"样本分布:\n{df_pd['label'].value_counts()}")

# ============================================
# 2. 划分训练集和测试集
# ============================================

print("\n2. 划分训练集和测试集...")

X = df_pd["text"]
y = df_pd["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"训练集大小：{len(X_train)}")
print(f"测试集大小：{len(X_test)}")
print(f"训练集样本分布:\n{pd.Series(y_train).value_counts()}")

# ============================================
# 3. 构建 TF-IDF 特征提取器
# ============================================

print("\n3. 构建 TF-IDF 向量化器...")

# 使用 sklearn 的 TfidfVectorizer 替代 Spark 的 HashingTF+IDF
vectorizer = TfidfVectorizer(
    max_features=10000,  # 最大特征数
    min_df=2,            # 最小文档频率
    max_df=0.95,         # 最大文档频率
    ngram_range=(1, 2),  # 使用 unigram 和 bigram
    stop_words='english' # 英文停用词
)

print("✓ TF-IDF 向量化器创建完成")

# ============================================
# 4. 训练多个模型
# ============================================

print("\n4. 训练分类模型...")

# --------------------------------------------
# 模型 1: 朴素贝叶斯
# --------------------------------------------
print("\n" + "-" * 60)
print("训练朴素贝叶斯分类器...")
print("-" * 60)

nb_pipeline = Pipeline([
    ('tfidf', vectorizer),
    ('clf', MultinomialNB(alpha=0.1))
])

nb_pipeline.fit(X_train, y_train)
y_pred_nb = nb_pipeline.predict(X_test)

nb_accuracy = accuracy_score(y_test, y_pred_nb)
nb_precision = precision_score(y_test, y_pred_nb)
nb_recall = recall_score(y_test, y_pred_nb)
nb_f1 = f1_score(y_test, y_pred_nb)

print(f"\n朴素贝叶斯性能:")
print(f"  准确率 (Accuracy):  {nb_accuracy:.4f} ({nb_accuracy*100:.2f}%)")
print(f"  精确率 (Precision): {nb_precision:.4f} ({nb_precision*100:.2f}%)")
print(f"  召回率 (Recall):    {nb_recall:.4f} ({nb_recall*100:.2f}%)")
print(f"  F1 分数：            {nb_f1:.4f} ({nb_f1*100:.2f}%)")

# --------------------------------------------
# 模型 2: 逻辑回归
# --------------------------------------------
print("\n" + "-" * 60)
print("训练逻辑回归分类器...")
print("-" * 60)

lr_pipeline = Pipeline([
    ('tfidf', vectorizer),
    ('clf', LogisticRegression(
        max_iter=1000,
        C=1.0,
        random_state=42,
        class_weight='balanced'  # 处理类别不平衡
    ))
])

lr_pipeline.fit(X_train, y_train)
y_pred_lr = lr_pipeline.predict(X_test)

lr_accuracy = accuracy_score(y_test, y_pred_lr)
lr_precision = precision_score(y_test, y_pred_lr)
lr_recall = recall_score(y_test, y_pred_lr)
lr_f1 = f1_score(y_test, y_pred_lr)

print(f"\n逻辑回归性能:")
print(f"  准确率 (Accuracy):  {lr_accuracy:.4f} ({lr_accuracy*100:.2f}%)")
print(f"  精确率 (Precision): {lr_precision:.4f} ({lr_precision*100:.2f}%)")
print(f"  召回率 (Recall):    {lr_recall:.4f} ({lr_recall*100:.2f}%)")
print(f"  F1 分数：            {lr_f1:.4f} ({lr_f1*100:.2f}%)")

# --------------------------------------------
# 模型 3: 随机森林
# --------------------------------------------
print("\n" + "-" * 60)
print("训练随机森林分类器...")
print("-" * 60)

rf_pipeline = Pipeline([
    ('tfidf', vectorizer),
    ('clf', RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        random_state=42,
        class_weight='balanced',
        n_jobs=-1  # 使用所有 CPU 核心
    ))
])

rf_pipeline.fit(X_train, y_train)
y_pred_rf = rf_pipeline.predict(X_test)

rf_accuracy = accuracy_score(y_test, y_pred_rf)
rf_precision = precision_score(y_test, y_pred_rf)
rf_recall = recall_score(y_test, y_pred_rf)
rf_f1 = f1_score(y_test, y_pred_rf)

print(f"\n随机森林性能:")
print(f"  准确率 (Accuracy):  {rf_accuracy:.4f} ({rf_accuracy*100:.2f}%)")
print(f"  精确率 (Precision): {rf_precision:.4f} ({rf_precision*100:.2f}%)")
print(f"  召回率 (Recall):    {rf_recall:.4f} ({rf_recall*100:.2f}%)")
print(f"  F1 分数：            {rf_f1:.4f} ({rf_f1*100:.2f}%)")

# ============================================
# 5. 模型对比和选择最佳模型
# ============================================

print("\n" + "=" * 60)
print("5. 模型性能对比")
print("=" * 60)

models_comparison = [
    ("朴素贝叶斯", nb_accuracy, nb_pipeline, y_pred_nb),
    ("逻辑回归", lr_accuracy, lr_pipeline, y_pred_lr),
    ("随机森林", rf_accuracy, rf_pipeline, y_pred_rf)
]

best_model_name, best_accuracy, best_model, best_predictions = max(
    models_comparison, key=lambda x: x[1]
)

print(f"\n{'模型':<10} {'准确率':<12} {'F1 分数':<12}")
print("-" * 40)
for name, acc, _, _ in models_comparison:
    print(f"{name:<10} {acc:.4f}       {acc*100:.2f}%")

print(f"\n✓ 最佳模型：{best_model_name} (准确率：{best_accuracy:.4f})")

# ============================================
# 6. 保存所有三个模型
# ============================================

print("\n" + "=" * 60)
print("6. 保存所有模型")
print("=" * 60)

os.makedirs("models", exist_ok=True)

# 保存所有三个模型
models_to_save = [
    ("logistic_regression", lr_pipeline, lr_accuracy, y_pred_lr),
    ("naive_bayes", nb_pipeline, nb_accuracy, y_pred_nb),
    ("random_forest", rf_pipeline, rf_accuracy, y_pred_rf)
]

for model_name, model, accuracy, predictions in models_to_save:
    model_path = f"models/spam_classifier_{model_name}.pkl"
    joblib.dump(model, model_path)
    print(f"✓ {model_name} 已保存到：{model_path}")
    
    # 保存每个模型的元数据
    metadata = {
        "model_type": model_name,
        "model_name": model_name.replace('_', ' ').title(),
        "accuracy": float(accuracy),
        "features": {
            "vectorizer": "TfidfVectorizer",
            "max_features": 10000,
            "ngram_range": "(1, 2)",
            "stop_words": "english"
        },
        "training_samples": len(X_train),
        "test_samples": len(X_test),
        "performance": {
            "accuracy": float(accuracy),
            "precision": float(precision_score(y_test, predictions)),
            "recall": float(recall_score(y_test, predictions)),
            "f1": float(f1_score(y_test, predictions))
        }
    }
    
    with open(f"models/{model_name}_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f"✓ {model_name} 元数据已保存到：models/{model_name}_metadata.json")

# 保存最佳模型信息
if best_model_name == "朴素贝叶斯":
    model_type = "naive_bayes"
elif best_model_name == "逻辑回归":
    model_type = "logistic_regression"
else:
    model_type = "random_forest"

print(f"\n✓ 最佳模型：{best_model_name} (准确率：{best_accuracy:.4f})")

# ============================================
# 7. 详细评估报告
# ============================================

print("\n" + "=" * 60)
print("7. 详细评估报告")
print("=" * 60)

print(f"\n最佳模型 ({best_model_name}) 在测试集上的表现:")
print("\n分类报告:")
print(classification_report(y_test, best_predictions, 
                           target_names=['正常邮件 (0)', '垃圾邮件 (1)']))

print("\n混淆矩阵:")
cm = confusion_matrix(y_test, best_predictions)
print(cm)
print(f"\n真阴性 (TN): {cm[0][0]} | 假阳性 (FP): {cm[0][1]}")
print(f"假阴性 (FN): {cm[1][0]} | 真阳性 (TP): {cm[1][1]}")

# ============================================
# 8. 示例预测
# ============================================

print("\n" + "=" * 60)
print("8. 示例预测")
print("=" * 60)

# 加载最佳模型进行测试
loaded_model = joblib.load(model_path)

test_emails = [
    ("Congratulations! You've won a $1000 Walmart gift card. Click here to claim now!", 1),
    ("Hi team, let's have a meeting tomorrow at 3pm to discuss the project", 0),
    ("URGENT!!! Make money fast from home!!! No experience needed!!!", 1),
    ("Thanks for your help on the presentation yesterday", 0),
    ("FREE iPhone 15 Pro Max! Claim yours NOW before it's too late!", 1),
    ("Can you please send me the quarterly report by Friday?", 0),
]

print("\n使用保存的模型进行预测测试:\n")

correct_count = 0
for email, true_label in test_emails:
    pred = loaded_model.predict([email])[0]
    is_correct = pred == true_label
    if is_correct:
        correct_count += 1
    
    status = "✓" if is_correct else "✗"
    print(f"{status} 邮件：{email[:70]}...")
    print(f"  真实标签：{'垃圾邮件' if true_label==1 else '正常邮件'}")
    print(f"  预测标签：{'垃圾邮件' if pred==1 else '正常邮件'}")
    print()

accuracy_examples = correct_count / len(test_emails) * 100
print(f"示例预测准确率：{accuracy_examples:.0f}% ({correct_count}/{len(test_emails)})")

# ============================================
# 9. 完成总结
# ============================================

print("\n" + "=" * 60)
print("Step 3: 特征工程和模型训练 - 完成!")
print("=" * 60)

print(f"\n✓ 训练完成！关键信息:")
print(f"  • 最佳模型：{best_model_name}")
print(f"  • 测试集准确率：{best_accuracy:.4f} ({best_accuracy*100:.2f}%)")
print(f"  • 模型文件：{model_path}")
print(f"  • 元数据：models/{model_type}_metadata.json")
print(f"\n✓ 优势:")
print(f"  • 使用 sklearn 避免了 PySpark 的 HADOOP_HOME 问题")
print(f"  • joblib 完美支持 Windows 平台")
print(f"  • 模型轻量，易于部署和应用")
print(f"\n下一步:")
print(f"  • 可以使用保存的模型进行实际预测")
print(f"  • 查看 models/ 目录中的模型文件")

print("\n" + "=" * 60)
