"""
垃圾邮件分类系统 - Step 2: 数据清洗和特征提取
使用 PySpark 解析邮件内容、提取特征
"""

import os
import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, regexp_replace, lower, length, trim, udf
from pyspark.sql.types import StringType
import re

# 设置 Python 环境变量（Windows 必需）
os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable

# 创建 SparkSession
spark = SparkSession.builder \
    .appName("Spam Email Classification - Step 2") \
    .master("local[*]") \
    .config("spark.sql.shuffle.partitions", "4") \
    .config("spark.driver.memory", "4g") \
    .config("spark.executor.memory", "4g") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

print("=" * 60)
print("Step 2: 数据清洗和特征提取")
print("=" * 60)

# 读取处理后的数据
df = spark.read.csv("data/email_processed.csv", header=True, inferSchema=True, multiLine=True, escape='"')
print(f"✓ 加载数据：{df.count()} 条记录")

# ============================================
# 1. 定义邮件解析函数
# ============================================

def extract_subject(email_text):
    """从邮件头中提取 Subject"""
    if not email_text or len(email_text) < 10:
        return ""
    
    # 匹配 Subject 行
    subject_pattern = r'Subject:\s*(.*?)(?=\n|\r)'
    match = re.search(subject_pattern, email_text, re.IGNORECASE | re.DOTALL)
    if match:
        subject = match.group(1).strip()
        # 清理 HTML 标签
        subject = re.sub(r'<[^>]+>', '', subject)
        return subject
    return ""

def extract_sender(email_text):
    """从邮件头中提取发件人 From"""
    if not email_text or len(email_text) < 10:
        return ""
    
    from_pattern = r'From:\s*["\']?([^"\'>\s]+)[\'"]?\s*<([^>]+)>'
    match = re.search(from_pattern, email_text, re.IGNORECASE)
    if match:
        return f"{match.group(1)} <{match.group(2)}>"
    
    # 简单模式
    from_pattern2 = r'From:\s*([^\n\r]+)'
    match2 = re.search(from_pattern2, email_text, re.IGNORECASE)
    if match2:
        return match2.group(1).strip()
    return ""

def extract_body(email_text):
    """提取邮件正文（去除邮件头）
    支持 MIME multipart 和 HTML 邮件
    """
    if not email_text or len(email_text) < 10:
        return ""
    
    # 尝试提取 MIME multipart 中的文本/HTML 部分
    body = None
    
    # 模式 1: 提取 text/html 部分
    html_match = re.search(r'Content-Type:\s*text/html.*?\n\n(.*?)(?=--|$)', email_text, re.DOTALL | re.IGNORECASE)
    if html_match:
        html_content = html_match.group(1).strip()
        # 清理 HTML 标签
        body = re.sub(r'<[^>]+>', ' ', html_content)
        body = re.sub(r'\s+', ' ', body)
    
    # 模式 2: 提取 text/plain 部分
    if not body:
        text_match = re.search(r'Content-Type:\s*text/plain.*?\n\n(.*?)(?=--|$)', email_text, re.DOTALL | re.IGNORECASE)
        if text_match:
            body = text_match.group(1).strip()
    
    # 模式 3: 传统方式 - 找到第一个空行后的内容
    if not body:
        lines = email_text.split('\n')
        body_start = 0
        for i, line in enumerate(lines):
            if line.strip() == '':
                body_start = i + 1
                break
        
        body_lines = lines[body_start:]
        
        # 去除 MIME boundary 行
        cleaned_lines = []
        for line in body_lines:
            stripped = line.strip()
            # 跳过 MIME boundary
            if stripped.startswith('----') or stripped.startswith('--===='):
                continue
            # 去除引用内容（以 > 开头的行）
            if stripped.startswith('>'):
                continue
            cleaned_lines.append(line)
        
        body = '\n'.join(cleaned_lines)
    
    # 清理 HTML 标签（如果还有残留）
    body = re.sub(r'<[^>]+>', ' ', body)
    # 清理特殊字符
    body = re.sub(r'\s+', ' ', body)
    # 去除签名（-- 之后的内容）
    if '--' in body:
        body = body.split('--')[0]
    # 清理转发标记
    body = re.sub(r'-+ Forwarded Message -+', '', body, flags=re.IGNORECASE)
    # 清理 MIME 相关内容
    body = re.sub(r'Content-Type:.*?\n', ' ', body, flags=re.IGNORECASE)
    body = re.sub(r'Content-Transfer-Encoding:.*?\n', ' ', body, flags=re.IGNORECASE)
    
    return body.strip()

def clean_text(text):
    """清洗文本：转小写、去特殊字符、去多余空格"""
    if not text:
        return ""
    
    # 转小写
    text = text.lower()
    # 移除 URL
    text = re.sub(r'http[s]?://\S+', ' url ', text)
    # 移除邮箱地址
    text = re.sub(r'\S+@\S+', ' email ', text)
    # 移除数字
    text = re.sub(r'\d+', ' num ', text)
    # 移除特殊字符，保留字母和空格
    text = re.sub(r'[^a-z\s]', ' ', text)
    # 合并多余空格
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# 注册 UDF
extract_subject_udf = udf(extract_subject, StringType())
extract_sender_udf = udf(extract_sender, StringType())
extract_body_udf = udf(extract_body, StringType())
clean_text_udf = udf(clean_text, StringType())

# ============================================
# 2. 应用转换
# ============================================

print("\n正在提取邮件特征...")

df_clean = df.withColumn("subject", extract_subject_udf(col("origin"))) \
             .withColumn("sender", extract_sender_udf(col("origin"))) \
             .withColumn("body", extract_body_udf(col("origin"))) \
             .withColumn("subject_clean", clean_text_udf(col("subject"))) \
             .withColumn("body_clean", clean_text_udf(col("body"))) \
             .withColumn("email_length", length(col("origin"))) \
             .withColumn("subject_length", length(col("subject"))) \
             .withColumn("body_length", length(col("body")))

print(f"✓ 特征提取完成")

# ============================================
# 3. 显示结果
# ============================================

print("\n清洗后的数据预览:")
df_clean.select("label", "subject", "body").show(5, truncate=100)

print("\n统计信息:")
df_clean.describe(["email_length", "subject_length", "body_length"]).show()

# ============================================
# 4. 保存结果
# ============================================

print("\n保存处理结果...")

# 选择需要的列
df_final = df_clean.select(
    "label",
    "subject",
    "sender", 
    "body",
    "subject_clean",
    "body_clean",
    "email_length",
    "subject_length",
    "body_length"
)

# 转换为 pandas 并保存
df_pd = df_final.toPandas()
df_pd.to_csv("data/email_features.csv", index=False, encoding='utf-8')
print("✓ 特征数据已保存到 data/email_features.csv")

# 只保存用于建模的干净数据
df_model = df_final.select("label", "subject_clean", "body_clean").toPandas()
df_model.to_csv("data/email_for_modeling.csv", index=False, encoding='utf-8')
print("✓ 建模数据已保存到 data/email_for_modeling.csv")

print("\n" + "=" * 60)
print("Step 2: 数据清洗和特征提取 - 完成!")
print("=" * 60)

# 打印示例
print("\n示例邮件对比:")
print("-" * 60)
sample = df_pd.iloc[0]
print(f"原始主题：{sample['subject']}")
print(f"清洗后：{sample['subject_clean']}")
print(f"正文字数：{sample['body_length']}")
