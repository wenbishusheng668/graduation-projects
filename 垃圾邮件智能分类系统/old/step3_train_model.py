"""
垃圾邮件分类系统 - Step 3: 特征工程和模型训练
使用 PySpark MLlib 构建分类模型
"""

import os
import sys
os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable

from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import Tokenizer, HashingTF, IDF, StopWordsRemover, StringIndexer
from pyspark.ml.classification import NaiveBayes, LogisticRegression, RandomForestClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator
from pyspark.ml.tuning import CrossValidator, ParamGridBuilder

# 创建 SparkSession
spark = SparkSession.builder \
    .appName("Spam Email Classification - Step 3") \
    .master("local[*]") \
    .config("spark.sql.shuffle.partitions", "4") \
    .config("spark.driver.memory", "4g") \
    .config("spark.executor.memory", "4g") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

print("=" * 60)
print("Step 3: 特征工程和模型训练")
print("=" * 60)

# ============================================
# 1. 读取处理后的数据
# ============================================

print("\n1. 读取清洗后的数据...")

# 使用 pandas 读取（更可靠）
import pandas as pd
df_pd = pd.read_csv("data/email_for_modeling.csv")
print(f"✓ Pandas 加载数据：{len(df_pd)} 条记录")

# 处理空值
df_pd["subject_clean"] = df_pd["subject_clean"].fillna("")
df_pd["body_clean"] = df_pd["body_clean"].fillna("")
df_pd["text"] = df_pd["subject_clean"] + " " + df_pd["body_clean"]
df_pd = df_pd[df_pd["text"].str.strip() != ""]

print(f"✓ 处理后剩余：{len(df_pd)} 条记录")

# 转换为 Spark DataFrame
df = spark.createDataFrame(df_pd[["label", "text"]])
df = df.withColumn("label", df.label.cast("double"))

print(f"✓ 文本合并完成（处理后剩余 {df.count()} 条）")
print(f"样本预览:")
df.select("label", "text").show(3, truncate=200)

# ============================================
# 2. 特征工程 Pipeline
# ============================================

print("\n2. 构建特征工程 Pipeline...")

# 分词器
tokenizer = Tokenizer(inputCol="text", outputCol="words")

# 去除停用词
stopWordsRemover = StopWordsRemover()\
    .setInputCol(tokenizer.getOutputCol())\
    .setOutputCol("filtered_words")

# TF-IDF 特征
hashingTF = HashingTF(inputCol="filtered_words", outputCol="rawFeatures", numFeatures=10000)
idf = IDF(inputCol="rawFeatures", outputCol="features")

# 标签索引（虽然已经是 0/1，但为了 pipeline 完整性）
labelIndexer = StringIndexer(inputCol="label", outputCol="indexedLabel")

print("✓ Pipeline 组件创建完成")

# ============================================
# 3. 划分训练集和测试集
# ============================================

print("\n3. 划分训练集和测试集...")
train_data, test_data = df.randomSplit([0.8, 0.2], seed=42)

# 为了快速训练，先使用部分数据进行初步训练
sample_fraction = 0.30  # 使用 30% 的数据
train_data_sample = train_data.sample(withReplacement=False, fraction=sample_fraction, seed=42)

print(f"训练集大小：{train_data.count()}")
print(f"采样后训练集大小：{train_data_sample.count()} ({sample_fraction*100:.0f}%)")
print(f"测试集大小：{test_data.count()}")

# ============================================
# 4. 训练朴素贝叶斯模型
# ============================================

print("\n4. 训练朴素贝叶斯分类器...")

# 创建朴素贝叶斯分类器
nb = NaiveBayes(featuresCol="features", labelCol="indexedLabel", predictionCol="prediction")

# 构建完整 Pipeline
pipeline_nb = Pipeline(stages=[
    labelIndexer, tokenizer, stopWordsRemover, hashingTF, idf, nb
])

# 训练模型
print("正在训练模型（使用采样数据）...")
model_nb = pipeline_nb.fit(train_data_sample)
print("✓ 朴素贝叶斯模型训练完成")

# 预测（使用完整测试集）
predictions_nb = model_nb.transform(test_data)
print("✓ 预测完成")

# ============================================
# 5. 模型评估
# ============================================

print("\n5. 模型评估...")

# 准确率评估器
evaluator_accuracy = MulticlassClassificationEvaluator(
    labelCol="indexedLabel", predictionCol="prediction", metricName="accuracy")
accuracy = evaluator_accuracy.evaluate(predictions_nb)

# 精确率
evaluator_precision = MulticlassClassificationEvaluator(
    labelCol="indexedLabel", predictionCol="prediction", metricName="weightedPrecision")
precision = evaluator_precision.evaluate(predictions_nb)

# 召回率
evaluator_recall = MulticlassClassificationEvaluator(
    labelCol="indexedLabel", predictionCol="prediction", metricName="weightedRecall")
recall = evaluator_recall.evaluate(predictions_nb)

# F1 分数
evaluator_f1 = MulticlassClassificationEvaluator(
    labelCol="indexedLabel", predictionCol="prediction", metricName="f1")
f1 = evaluator_f1.evaluate(predictions_nb)

print("\n" + "=" * 60)
print("朴素贝叶斯模型性能")
print("=" * 60)
print(f"准确率 (Accuracy):  {accuracy:.4f} ({accuracy*100:.2f}%)")
print(f"精确率 (Precision): {precision:.4f} ({precision*100:.2f}%)")
print(f"召回率 (Recall):    {recall:.4f} ({recall*100:.2f}%)")
print(f"F1 分数：            {f1:.4f} ({f1*100:.2f}%)")

# 显示混淆矩阵
print("\n混淆矩阵:")
predictions_nb.groupBy("indexedLabel", "prediction").count().orderBy("indexedLabel", "prediction").show()

# ============================================
# 6. 逻辑回归对比
# ============================================

print("\n" + "=" * 60)
print("6. 训练逻辑回归模型（对比）")
print("=" * 60)

lr = LogisticRegression(featuresCol="features", labelCol="indexedLabel", predictionCol="prediction", 
                        maxIter=5, regParam=0.01)  # 减少迭代次数
pipeline_lr = Pipeline(stages=[labelIndexer, tokenizer, stopWordsRemover, hashingTF, idf, lr])

print("正在训练逻辑回归模型（使用采样数据）...")
model_lr = pipeline_lr.fit(train_data_sample)
predictions_lr = model_lr.transform(test_data)

lr_accuracy = evaluator_accuracy.evaluate(predictions_lr)
lr_f1 = evaluator_f1.evaluate(predictions_lr)

print(f"逻辑回归准确率：{lr_accuracy:.4f} ({lr_accuracy*100:.2f}%)")
print(f"逻辑回归 F1 分数：{lr_f1:.4f} ({lr_f1*100:.2f}%)")

# ============================================
# 7. 随机森林模型
# ============================================

print("\n" + "=" * 60)
print("7. 训练随机森林模型")
print("=" * 60)

rf = RandomForestClassifier(featuresCol="features", labelCol="indexedLabel", predictionCol="prediction",
                            numTrees=10, maxDepth=5)  # 减少树的数量和深度以加快训练
pipeline_rf = Pipeline(stages=[labelIndexer, tokenizer, stopWordsRemover, hashingTF, idf, rf])

print("正在训练随机森林模型（使用采样数据）...")
model_rf = pipeline_rf.fit(train_data_sample)
predictions_rf = model_rf.transform(test_data)

rf_accuracy = evaluator_accuracy.evaluate(predictions_rf)
rf_f1 = evaluator_f1.evaluate(predictions_rf)

print(f"随机森林准确率：{rf_accuracy:.4f} ({rf_accuracy*100:.2f}%)")
print(f"随机森林 F1 分数：{rf_f1:.4f} ({rf_f1*100:.2f}%)")

# ============================================
# 8. 保存最佳模型
# ============================================

print("\n" + "=" * 60)
print("8. 保存最佳模型")
print("=" * 60)

# 比较三个模型
models_comparison = [
    ("朴素贝叶斯", accuracy, model_nb),
    ("逻辑回归", lr_accuracy, model_lr),
    ("随机森林", rf_accuracy, model_rf)
]

best_model_name, best_accuracy, best_model = max(models_comparison, key=lambda x: x[1])

print(f"\n模型性能对比:")
print(f"  朴素贝叶斯：{accuracy:.4f} ({accuracy*100:.2f}%)")
print(f"  逻辑回归：  {lr_accuracy:.4f} ({lr_accuracy*100:.2f}%)")
print(f"  随机森林：  {rf_accuracy:.4f} ({rf_accuracy*100:.2f}%)")
print(f"\n✓ 最佳模型：{best_model_name} (准确率：{best_accuracy:.4f})")

# 根据最佳模型类型保存
if best_model_name == "朴素贝叶斯":
    model_type = "naive_bayes"
elif best_model_name == "逻辑回归":
    model_type = "logistic_regression"
else:
    model_type = "random_forest"

# 保存模型（使用 Spark 原生保存方式）
print(f"\n正在保存 {best_model_name} 模型...")

# 创建 models 目录
os.makedirs("models", exist_ok=True)

# Spark Pipeline 模型必须使用原生方式保存
model_path = f"models/spam_classifier_{model_type}"
best_model.write().overwrite().save(model_path)
print(f"✓ 模型已保存到 {model_path}")

# 同时保存一个简单的元数据文件，记录模型信息
import json
metadata = {
    "model_type": model_type,
    "model_name": best_model_name,
    "accuracy": float(best_accuracy),
    "training_date": str(pd.Timestamp.now())
}
with open(f"models/{model_type}_metadata.json", "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)
print(f"✓ 模型元数据已保存到 models/{model_type}_metadata.json")

# ============================================
# 9. 示例预测
# ============================================

print("\n" + "=" * 60)
print("8. 示例预测")
print("=" * 60)

# 创建测试样本
test_emails = [
    ("Congratulations! You've won a $1000 Walmart gift card. Click here to claim now!", 1),
    ("Hi team, let's have a meeting tomorrow at 3pm to discuss the project", 0),
    ("URGENT!!! Make money fast from home!!! No experience needed!!!", 1),
    ("Thanks for your help on the presentation yesterday", 0),
]

from pyspark.sql import Row

test_df = spark.createDataFrame(test_emails, ["text", "true_label"])
test_df = test_df.withColumn("text", test_df.text.cast("string"))

# 预测
test_predictions = best_model.transform(test_df)
result = test_predictions.select("text", "true_label", "prediction").collect()

for row in result:
    pred_label = int(row["prediction"])
    true_label = int(row["true_label"])
    status = "✓" if pred_label == true_label else "✗"
    print(f"\n{status} 邮件：{row['text'][:80]}...")
    print(f"  真实标签：{'垃圾邮件' if true_label==1 else '正常邮件'}")
    print(f"  预测标签：{'垃圾邮件' if pred_label==1 else '正常邮件'}")

print("\n" + "=" * 60)
print("Step 3: 特征工程和模型训练 - 完成!")
print("=" * 60)
