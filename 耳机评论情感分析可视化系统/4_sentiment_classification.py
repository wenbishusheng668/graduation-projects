"""
第四步：情感分类模型构建与对比 (Sentiment Classification)

这一步是为了回答"用户对评论的内容感觉是好是坏？"。

功能模块：
  1. 数据标注：利用 HowNet 情感词典 + 人工标注，给评论打标签
  2. 数据集划分：按 7:2:1 划分训练集、验证集和测试集
  3. 模型训练：朴素贝叶斯 (Naive Bayes) vs 支持向量机 (SVM)
  4. 模型评估：对比准确率、精确率、召回率、F1 值
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
from collections import Counter
import warnings
import os
import re

warnings.filterwarnings('ignore')

print("=" * 70)
print("第四步：情感分类模型构建与对比 (Sentiment Classification)")
print("=" * 70)


# -----------------------------
# 1. 加载数据
# -----------------------------
print("\n【步骤 1：加载数据】")

# 检查是否存在清洗后的数据文件
if os.path.exists('Step1_Cleaned_Headphone_Reviews.csv'):
    df = pd.read_csv('Step1_Cleaned_Headphone_Reviews.csv', encoding='utf-8-sig')
    print(f"✓ 成功加载清洗后的数据：{df.shape}")
else:
    print("✗ 错误：未找到 Step1_Cleaned_Headphone_Reviews.csv 文件！")
    print("请先运行 1_data_process.py 进行数据清洗")
    exit(1)

# 检查是否存在分词后的数据文件
if os.path.exists('Step2_Tokenized_Headphone_Reviews.csv'):
    df_tokenized = pd.read_csv('Step2_Tokenized_Headphone_Reviews.csv', encoding='utf-8-sig')
    print(f"✓ 成功加载分词后的数据：{df_tokenized.shape}")
else:
    print("✗ 错误：未找到 Step2_Tokenized_Headphone_Reviews.csv 文件！")
    print("请先运行 2_text_processing.py 进行分词处理")
    exit(1)

# 合并数据
df = df.merge(df_tokenized[['content_id', 'segmented_str']], on='content_id', how='left')
print(f"✓ 数据合并完成：{df.shape}")


# -----------------------------
# 2. 构建情感标注集
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 2：构建情感标注集】")
print("=" * 70)

print("\n正在加载 HowNet 情感词典...")

# 下载并解压 HowNet 情感词典（如果不存在）
hownet_dir = 'data/HowNet'
positive_file = os.path.join(hownet_dir, '正面评价词语（中文）.txt')
negative_file = os.path.join(hownet_dir, '负面评价词语（中文）.txt')

# 如果没有 HowNet 词典，使用简化的情感词表
if not os.path.exists(positive_file) or not os.path.exists(negative_file):
    print("⚠ 未找到 HowNet 词典，使用内置情感词表...")
    
    # 正面情感词
    positive_words = {
        '不错', '好', '好听', '喜欢', '满意', '推荐', '值得', '完美', '优秀',
        '出色', '精准', '舒适', '清晰', '清晰', '强大', '方便', '快捷',
        '精致', '漂亮', '时尚', '高端', '大气', '上档次', '超值', '给力',
        '赞', '好评', '良心', '良心产品', '用心', '扎实', '靠谱', '爽',
        '震撼', '通透', '细腻', '饱满', '圆润', '耐听', '舒服', '享受',
        '惊喜', '意外的好', '超出预期', '物超所值', '性价比之王'
    }
    
    # 负面情感词
    negative_words = {
        '不好', '差', '难听', '失望', '后悔', '不值', '垃圾', '劣质',
        '糟糕', '模糊', '难受', '刺耳', '轰头', '闷', '糊', '噪', '吵',
        '坑', '坑爹', '扯淡', '郁闷', '烦躁', '头疼', '差评', '黑心',
        '敷衍', '粗糙', '廉价', '低劣', '不堪', '差劲', '弱爆', '鸡肋',
        '智商税', '误导', '虚假宣传', '名不副实', '令人失望', '一塌糊涂'
    }
else:
    # 从 HowNet 文件读取
    positive_words = set()
    negative_words = set()
    
    try:
        # 读取正面评价词语（跳过前两行：标题和空行）
        with open(positive_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            for line in lines[2:]:  # 跳过标题行和空行
                word = line.strip()
                if word and len(word) > 1:
                    positive_words.add(word)
        
        # 读取负面评价词语（跳过前两行：标题和空行）
        with open(negative_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            for line in lines[2:]:  # 跳过标题行和空行
                word = line.strip()
                if word and len(word) > 1:
                    negative_words.add(word)
        
        print(f"✓ HowNet 词典加载成功")
        print(f"  - 正面词语：{len(positive_words)} 个")
        print(f"  - 负面词语：{len(negative_words)} 个")
    except Exception as e:
        print(f"⚠ HowNet 词典加载失败：{e}")
        print("使用内置情感词表...")
        
        # 正面情感词
        positive_words = {
            '不错', '好', '好听', '喜欢', '满意', '推荐', '值得', '完美', '优秀',
            '出色', '精准', '舒适', '清晰', '清晰', '强大', '方便', '快捷',
            '精致', '漂亮', '时尚', '高端', '大气', '上档次', '超值', '给力',
            '赞', '好评', '良心', '良心产品', '用心', '扎实', '靠谱', '爽',
            '震撼', '通透', '细腻', '饱满', '圆润', '耐听', '舒服', '享受',
            '惊喜', '意外的好', '超出预期', '物超所值', '性价比之王'
        }
        
        # 负面情感词
        negative_words = {
            '不好', '差', '难听', '失望', '后悔', '不值', '垃圾', '劣质',
            '糟糕', '模糊', '难受', '刺耳', '轰头', '闷', '糊', '噪', '吵',
            '坑', '坑爹', '扯淡', '郁闷', '烦躁', '头疼', '差评', '黑心',
            '敷衍', '粗糙', '廉价', '低劣', '不堪', '差劲', '弱爆', '鸡肋',
            '智商税', '误导', '虚假宣传', '名不副实', '令人失望', '一塌糊涂'
        }


# 情感标注函数
def label_sentiment(text, segmented_str):
    """
    基于情感词典自动标注情感极性
    :param text: 原始文本
    :param segmented_str: 分词后的字符串
    """
    if pd.isna(text) or pd.isna(segmented_str):
        return '中性'
    
    text_lower = str(text).lower()
    segmented_lower = str(segmented_str).lower()
    
    # 统计正面和负面词的出现次数
    positive_count = sum(1 for word in positive_words if word in text_lower or word in segmented_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower or word in segmented_lower)
    
    # 判断情感极性
    if positive_count > negative_count:
        return '正面'
    elif negative_count > positive_count:
        return '负面'
    else:
        return '中性'


print("\n正在进行情感标注...")
df['sentiment_label'] = df.apply(lambda row: label_sentiment(row['cleaned_content'], row['segmented_str']), axis=1)

# 显示标注结果
label_counts = df['sentiment_label'].value_counts()
print(f"\n✓ 情感标注完成")
print(f"  - 正面评论：{label_counts.get('正面', 0)} 条 ({label_counts.get('正面', 0)/len(df)*100:.2f}%)")
print(f"  - 中性评论：{label_counts.get('中性', 0)} 条 ({label_counts.get('中性', 0)/len(df)*100:.2f}%)")
print(f"  - 负面评论：{label_counts.get('负面', 0)} 条 ({label_counts.get('负面', 0)/len(df)*100:.2f}%)")

# 为了简化，将中性归为正面或负面（根据上下文）
# 这里我们保留三类，但在训练时可以合并为两类
print(f"\n总样本数：{len(df)}")


# -----------------------------
# 3. 数据集划分
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 3：数据集划分 (7:2:1)】")
print("=" * 70)

# 保留所有样本（包括中性）进行三分类
print(f"\n使用全部样本进行三分类（正面/中性/负面）...")
df_multi = df.copy()
print(f"总样本数：{len(df_multi)} 条评论")

# 准备特征和标签
X = df_multi['segmented_str']  # 使用分词后的文本
y = df_multi['sentiment_label']

# 移除 segmented_str 为空的行
mask = X.notna() & (X != '')
X = X[mask]
y = y[mask]

print(f"\n✓ 过滤空值后有效样本：{len(X)} 条")

# 将标签转换为数字（三分类）
label_map = {'正面': 2, '中性': 1, '负面': 0}
y_numeric = y.map(label_map)

print(f"✓ 三分类数据集：{len(df_multi)} 条样本")
print(f"  - 正面样本：{(y_numeric == 2).sum()} 条 ({(y_numeric == 2).sum()/len(df_multi)*100:.2f}%)")
print(f"  - 中性样本：{(y_numeric == 1).sum()} 条 ({(y_numeric == 1).sum()/len(df_multi)*100:.2f}%)")
print(f"  - 负面样本：{(y_numeric == 0).sum()} 条 ({(y_numeric == 0).sum()/len(df_multi)*100:.2f}%)")

# 按比例划分数据集 (7:2:1)
# 第一次划分：70% 训练集 + 30% 临时集
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y_numeric, test_size=0.3, random_state=42, stratify=y_numeric
)

# 第二次划分：将 30% 临时集分为 20% 验证集 + 10% 测试集
X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.333, random_state=42, stratify=y_temp
)

print(f"\n✓ 数据集划分完成:")
print(f"  - 训练集 (Training Set):   {len(X_train)} 条 ({len(X_train)/len(df_multi)*100:.1f}%)")
print(f"  - 验证集 (Validation Set): {len(X_val)} 条 ({len(X_val)/len(df_multi)*100:.1f}%)")
print(f"  - 测试集 (Test Set):       {len(X_test)} 条 ({len(X_test)/len(df_multi)*100:.1f}%)")


# -----------------------------
# 4. 特征提取 (TF-IDF)
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 4：特征提取 (TF-IDF)】")
print("=" * 70)

# 使用 TF-IDF 向量化
vectorizer = TfidfVectorizer(
    max_features=5000,
    min_df=2,
    max_df=0.8,
    ngram_range=(1, 2)  # 使用 unigram 和 bigram
)

# 在训练集上拟合
X_train_tfidf = vectorizer.fit_transform(X_train)
# 转换验证集和测试集
X_val_tfidf = vectorizer.transform(X_val)
X_test_tfidf = vectorizer.transform(X_test)

print(f"✓ TF-IDF 特征提取完成")
print(f"  - 特征维度：{X_train_tfidf.shape[1]} 维")
print(f"  - 训练集形状：{X_train_tfidf.shape}")
print(f"  - 验证集形状：{X_val_tfidf.shape}")
print(f"  - 测试集形状：{X_test_tfidf.shape}")


# -----------------------------
# 5. 模型训练与评估
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 5：模型训练与评估】")
print("=" * 70)

# 存储模型结果
results = []

# ========== 模型 A：朴素贝叶斯 ==========
print("\n" + "-" * 70)
print("【模型 A：朴素贝叶斯 (Multinomial Naive Bayes)】")
print("-" * 70)

nb_model = MultinomialNB(alpha=1.0)  # Laplace smoothing
nb_model.fit(X_train_tfidf, y_train)

# 在验证集上预测
y_val_pred_nb = nb_model.predict(X_val_tfidf)

# 计算验证集指标（多分类）
nb_val_acc = accuracy_score(y_val, y_val_pred_nb)
nb_val_pre = precision_score(y_val, y_val_pred_nb, average='weighted')
nb_val_rec = recall_score(y_val, y_val_pred_nb, average='weighted')
nb_val_f1 = f1_score(y_val, y_val_pred_nb, average='weighted')

print(f"\n验证集表现:")
print(f"  - 准确率 (Accuracy):  {nb_val_acc:.4f}")
print(f"  - 精确率 (Precision): {nb_val_pre:.4f}")
print(f"  - 召回率 (Recall):    {nb_val_rec:.4f}")
print(f"  - F1 值：             {nb_val_f1:.4f}")

# 在测试集上预测
y_test_pred_nb = nb_model.predict(X_test_tfidf)

# 计算测试集指标（多分类）
nb_test_acc = accuracy_score(y_test, y_test_pred_nb)
nb_test_pre = precision_score(y_test, y_test_pred_nb, average='weighted')
nb_test_rec = recall_score(y_test, y_test_pred_nb, average='weighted')
nb_test_f1 = f1_score(y_test, y_test_pred_nb, average='weighted')

print(f"\n测试集表现:")
print(f"  - 准确率 (Accuracy):  {nb_test_acc:.4f}")
print(f"  - 精确率 (Precision): {nb_test_pre:.4f}")
print(f"  - 召回率 (Recall):    {nb_test_rec:.4f}")
print(f"  - F1 值：             {nb_test_f1:.4f}")

results.append({
    'model': '朴素贝叶斯',
    'val_acc': nb_val_acc,
    'val_pre': nb_val_pre,
    'val_rec': nb_val_rec,
    'val_f1': nb_val_f1,
    'test_acc': nb_test_acc,
    'test_pre': nb_test_pre,
    'test_rec': nb_test_rec,
    'test_f1': nb_test_f1
})


# ========== 模型 B：支持向量机 (SVM) ==========
print("\n" + "-" * 70)
print("【模型 B：支持向量机 (LinearSVC)】")
print("-" * 70)

svm_model = LinearSVC(
    C=1.0,
    max_iter=10000,
    random_state=42
)
svm_model.fit(X_train_tfidf, y_train)

# 在验证集上预测
y_val_pred_svm = svm_model.predict(X_val_tfidf)

# 计算验证集指标（多分类）
svm_val_acc = accuracy_score(y_val, y_val_pred_svm)
svm_val_pre = precision_score(y_val, y_val_pred_svm, average='weighted')
svm_val_rec = recall_score(y_val, y_val_pred_svm, average='weighted')
svm_val_f1 = f1_score(y_val, y_val_pred_svm, average='weighted')

print(f"\n验证集表现:")
print(f"  - 准确率 (Accuracy):  {svm_val_acc:.4f}")
print(f"  - 精确率 (Precision): {svm_val_pre:.4f}")
print(f"  - 召回率 (Recall):    {svm_val_rec:.4f}")
print(f"  - F1 值：             {svm_val_f1:.4f}")

# 在测试集上预测
y_test_pred_svm = svm_model.predict(X_test_tfidf)

# 计算测试集指标（多分类）
svm_test_acc = accuracy_score(y_test, y_test_pred_svm)
svm_test_pre = precision_score(y_test, y_test_pred_svm, average='weighted')
svm_test_rec = recall_score(y_test, y_test_pred_svm, average='weighted')
svm_test_f1 = f1_score(y_test, y_test_pred_svm, average='weighted')

print(f"\n测试集表现:")
print(f"  - 准确率 (Accuracy):  {svm_test_acc:.4f}")
print(f"  - 精确率 (Precision): {svm_test_pre:.4f}")
print(f"  - 召回率 (Recall):    {svm_test_rec:.4f}")
print(f"  - F1 值：             {svm_test_f1:.4f}")

results.append({
    'model': '支持向量机',
    'val_acc': svm_val_acc,
    'val_pre': svm_val_pre,
    'val_rec': svm_val_rec,
    'val_f1': svm_val_f1,
    'test_acc': svm_test_acc,
    'test_pre': svm_test_pre,
    'test_rec': svm_test_rec,
    'test_f1': svm_test_f1
})


# -----------------------------
# 6. 模型对比分析
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 6：模型对比分析】")
print("=" * 70)

# 创建对比 DataFrame
results_df = pd.DataFrame(results)
results_df.index = results_df['model']

print("\n模型性能对比表 (测试集):")
print("-" * 90)
print(f"{'模型':<15} {'准确率':<12} {'精确率':<12} {'召回率':<12} {'F1 值':<12}")
print("-" * 90)
for _, row in results_df.iterrows():
    print(f"{row['model']:<15} {row['test_acc']:<12.4f} {row['test_pre']:<12.4f} "
          f"{row['test_rec']:<12.4f} {row['test_f1']:<12.4f}")
print("-" * 90)

# 确定最佳模型
best_model_idx = results_df['test_f1'].idxmax()
best_model_name = best_model_idx
best_f1_score = results_df.loc[best_model_idx, 'test_f1']

print(f"\n🏆 最佳模型：{best_model_name}")
print(f"   F1 值：{best_f1_score:.4f}")

# 详细分类报告
print("\n" + "=" * 70)
print("【详细分类报告】")
print("=" * 70)

print(f"\n{best_model_name} 分类报告 (测试集):")
print("-" * 70)
if best_model_name == '朴素贝叶斯':
    print(classification_report(y_test, y_test_pred_nb, target_names=['负面', '中性', '正面'], labels=[0, 1, 2]))
    best_predictions = y_test_pred_nb
else:
    print(classification_report(y_test, y_test_pred_svm, target_names=['负面', '中性', '正面'], labels=[0, 1, 2]))
    best_predictions = y_test_pred_svm

# 混淆矩阵
print(f"\n混淆矩阵:")
print("-" * 70)
cm = confusion_matrix(y_test, best_predictions)
print(f"\n              预测负面   预测中性   预测正面")
print(f"实际负面     {cm[0][0]:<10} {cm[0][1]:<10} {cm[0][2]:<10}")
print(f"实际中性     {cm[1][0]:<10} {cm[1][1]:<10} {cm[1][2]:<10}")
print(f"实际正面     {cm[2][0]:<10} {cm[2][1]:<10} {cm[2][2]:<10}")


# -----------------------------
# 7. 保存结果
# -----------------------------
print("\n" + "=" * 70)
print("【步骤 7：保存结果】")
print("=" * 70)

# 保存带标签的数据
df_multi.to_csv('Step4_Labeled_Data.csv', index=False, encoding='utf-8-sig')
print(f"\n✓ 已标注数据已保存：Step4_Labeled_Data.csv")

# 保存数据集划分
train_data = pd.DataFrame({
    'content_id': df_multi.loc[X_train.index, 'content_id'],
    'text': X_train,
    'label': y_train
})
val_data = pd.DataFrame({
    'content_id': df_multi.loc[X_val.index, 'content_id'],
    'text': X_val,
    'label': y_val
})
test_data = pd.DataFrame({
    'content_id': df_multi.loc[X_test.index, 'content_id'],
    'text': X_test,
    'label': y_test
})

train_data.to_csv('Step4_Train_Set.csv', index=False, encoding='utf-8-sig')
val_data.to_csv('Step4_Val_Set.csv', index=False, encoding='utf-8-sig')
test_data.to_csv('Step4_Test_Set.csv', index=False, encoding='utf-8-sig')

print(f"✓ 训练集已保存：Step4_Train_Set.csv ({len(train_data)} 条)")
print(f"✓ 验证集已保存：Step4_Val_Set.csv ({len(val_data)} 条)")
print(f"✓ 测试集已保存：Step4_Test_Set.csv ({len(test_data)} 条)")

# 保存模型对比结果
results_df.to_csv('Step4_Model_Comparison.csv', encoding='utf-8-sig')
print(f"✓ 模型对比结果已保存：Step4_Model_Comparison.csv")

# 保存最佳模型
import joblib
if best_model_name == '朴素贝叶斯':
    joblib.dump(nb_model, 'Step4_Best_Model_NB.pkl')
    print(f"✓ 最佳模型已保存：Step4_Best_Model_NB.pkl")
else:
    joblib.dump(svm_model, 'Step4_Best_Model_SVM.pkl')
    print(f"✓ 最佳模型已保存：Step4_Best_Model_SVM.pkl")

# 保存向量化器
joblib.dump(vectorizer, 'Step4_TFIDF_Vectorizer.pkl')
print(f"✓ TF-IDF 向量化器已保存：Step4_TFIDF_Vectorizer.pkl")


# -----------------------------
# 总结
# -----------------------------
print("\n" + "=" * 70)
print("✅ 第四步：情感分类模型构建与对比 完成！")
print("=" * 70)

print(f"\n关键成果:")
print(f"  1. ✓ 构建了情感标注集（基于 HowNet 词典）")
print(f"  2. ✓ 按 7:2:1 划分了训练集、验证集、测试集")
print(f"  3. ✓ 训练了两个模型：朴素贝叶斯 vs SVM")
print(f"  4. ✓ 确定了最佳模型：{best_model_name} (F1={best_f1_score:.4f})")
print(f"  5. ✓ 保存了所有模型和数据集")

print(f"\n输出文件:")
print(f"  - Step4_Labeled_Data.csv (标注数据)")
print(f"  - Step4_Train_Set.csv (训练集)")
print(f"  - Step4_Val_Set.csv (验证集)")
print(f"  - Step4_Test_Set.csv (测试集)")
print(f"  - Step4_Model_Comparison.csv (模型对比)")
print(f"  - Step4_Best_Model_*.pkl (最佳模型)")
print(f"  - Step4_TFIDF_Vectorizer.pkl (向量化器)")

print(f"\n下一步:")
print(f"  - 可以进行第五步：联合分析与可视化")
print(f"  - 分析不同主题的情感倾向")
print(f"  - 可视化主题分布和情感分布")
print("=" * 70)
