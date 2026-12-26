"""
快速测试卡方特征选择和预测流程
"""
import joblib
import numpy as np

# 加载模型和向量化器
print("加载模型和向量化器...")
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")
chi2_selector = joblib.load("models/chi2_selector.pkl")
model = joblib.load("models/spam_classifier_naive_bayes.pkl")

# 测试邮件
test_email = "Congratulations! You've won a $1000 Walmart gift card. Click here to claim!"

# 清洗文本
def clean_text(text):
    import re
    text = text.lower()
    text = re.sub(r'http[s]?://\S+', ' url ', text)
    text = re.sub(r'\S+@\S+', ' email ', text)
    text = re.sub(r'\d+', ' num ', text)
    text = re.sub(r'[^a-z\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()

cleaned = clean_text(test_email)
print(f"\n原始邮件：{test_email}")
print(f"清洗后：{cleaned}")

# TF-IDF 转换
print("\nTF-IDF 转换...")
tfidf_features = vectorizer.transform([cleaned])
print(f"TF-IDF 特征形状：{tfidf_features.shape}")

# 卡方特征选择
print("\n应用卡方特征选择...")
chi2_features = chi2_selector.transform(tfidf_features)
print(f"卡方选择后特征形状：{chi2_features.shape}")

# 预测
print("\n预测结果...")
prediction = model.predict(chi2_features)[0]
proba = model.predict_proba(chi2_features)[0]

label = "🚫 垃圾邮件" if prediction == 1 else "✅ 正常邮件"
confidence = max(proba) * 100

print(f"预测类别：{label}")
print(f"置信度：{confidence:.2f}%")
print(f"概率分布：正常邮件={proba[0]*100:.2f}%, 垃圾邮件={proba[1]*100:.2f}%")

print("\n✓ 测试成功！预测流程正常工作。")
