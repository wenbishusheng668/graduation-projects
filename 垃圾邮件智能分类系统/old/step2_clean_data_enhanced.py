"""
垃圾邮件分类系统 - Step 2: 数据清洗和特征提取（增强版）
使用 PySpark 解析邮件内容、提取特征
增强功能：
- 更强大的邮件解析函数
- 日期标准化
- 停用词移除
"""

import os
import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, regexp_replace, lower, length, trim, udf, to_date, date_format, when
from pyspark.sql.types import StringType, DateType
import re
from datetime import datetime

# 设置 Python 环境变量（Windows 必需）
os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable

# 创建 SparkSession
spark = SparkSession.builder \
    .appName("Spam Email Classification - Step 2 Enhanced") \
    .master("local[*]") \
    .config("spark.sql.shuffle.partitions", "4") \
    .config("spark.driver.memory", "4g") \
    .config("spark.executor.memory", "4g") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

print("=" * 60)
print("Step 2: 数据清洗和特征提取（增强版）")
print("=" * 60)

# ============================================
# 1. 加载停用词表
# ============================================

def load_stopwords():
    """加载英文停用词表"""
    # 常用英文停用词（精简版，可根据需要扩展）
    stopwords_en = {
        'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from', 
        'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the', 
        'to', 'was', 'will', 'with', 'this', 'but', 'they', 'have', 'had', 
        'what', 'when', 'where', 'who', 'which', 'why', 'how', 'all', 'each', 
        'every', 'both', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 
        'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 
        'can', 'just', 'should', 'now', 'i', 'you', 'your', 'we', 'our', 
        'me', 'my', 'him', 'his', 'her', 'she', 'them', 'their', 'am', 'been'
    }
    
    # 尝试从文件加载更完整的停用词表
    stopwords_files = [
        'data/stopwords_en.txt',
        'stopwords_en.txt',
        '../data/stopwords_en.txt'
    ]
    
    for filepath in stopwords_files:
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    custom_stopwords = set(line.strip().lower() for line in f if line.strip())
                    stopwords_en.update(custom_stopwords)
                    print(f"✓ 从 {filepath} 加载了 {len(custom_stopwords)} 个停用词")
                break
            except Exception as e:
                print(f"⚠️ 读取停用词文件失败：{e}")
    
    return stopwords_en

STOPWORDS = load_stopwords()
print(f"✓ 停用词表大小：{len(STOPWORDS)} 个词")

# ============================================
# 2. 定义增强的邮件解析函数
# ============================================

def extract_subject(email_text):
    """
    增强的主题提取函数
    支持多种邮件格式和编码
    """
    if not email_text or len(email_text) < 10:
        return ""
    
    # 清理 MIME 编码和特殊字符
    email_text = re.sub(r'=\?.*?\?=', '', email_text)  # MIME 编码
    
    # 匹配 Subject 行（支持多行 continuation）
    subject_pattern = r'Subject:\s*(.*?)(?=\n[A-Z]|$)'
    match = re.search(subject_pattern, email_text, re.IGNORECASE | re.DOTALL)
    
    if match:
        subject = match.group(1).strip()
        # 处理多行主题（去除 continuation 空格）
        subject = re.sub(r'\n\s+', ' ', subject)
        # 清理 HTML 标签
        subject = re.sub(r'<[^>]+>', '', subject)
        # 清理 MIME 编码
        subject = re.sub(r'=\?.*?\?=', lambda m: m.group(0)[2:-2], subject)
        # 去除引号和回复标记
        subject = re.sub(r'^(Re:|Fw:|Fwd:)\s*', '', subject, flags=re.IGNORECASE)
        return subject.strip()
    
    return ""

def extract_sender(email_text):
    """
    增强的发件人提取函数
    支持多种发件人格式
    """
    if not email_text or len(email_text) < 10:
        return ""
    
    # 模式 1: From: "Name" <example@example.org>
    from_pattern = r'From:\s*["\']?([^"\'>\s][^"\'>]*?)["\']?\s*<([^>]+)>'
    match = re.search(from_pattern, email_text, re.IGNORECASE)
    if match:
        name = match.group(1).strip()
        email = match.group(2).strip()
        return f"{name} <{email}>" if name else email
    
    # 模式 2: From: example@example.org
    from_pattern2 = r'From:\s*([^\s\n\r<]+@[^\s\n\r>]+)'
    match2 = re.search(from_pattern2, email_text, re.IGNORECASE)
    if match2:
        return match2.group(1).strip()
    
    # 模式 3: From: any text
    from_pattern3 = r'From:\s*([^\n\r]+)'
    match3 = re.search(from_pattern3, email_text, re.IGNORECASE)
    if match3:
        return match3.group(1).strip()
    
    return ""

def extract_date(email_text):
    """
    从邮件头中提取并标准化日期
    返回标准化的日期字符串 YYYY-MM-DD
    """
    if not email_text or len(email_text) < 10:
        return ""
    
    # 常见的日期格式模式
    date_patterns = [
        # RFC 2822 格式：Date: Mon, 1 Jan 2024 12:00:00 +0000
        r'Date:\s*([A-Za-z]{3},\s*\d{1,2}\s+[A-Za-z]{3}\s+\d{4}\s+\d{2}:\d{2}:\d{2}\s*[+-]\d{4})',
        # 简单格式：Date: 2024-01-01 12:00:00
        r'Date:\s*(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})',
        # 美式格式：Date: 1/1/2024 或 01/01/2024
        r'Date:\s*(\d{1,2}/\d{1,2}/\d{4})',
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, email_text, re.IGNORECASE)
        if match:
            date_str = match.group(1).strip()
            # 标准化为 YYYY-MM-DD
            try:
                # 尝试解析不同的日期格式
                for fmt in ['%a, %d %b %Y %H:%M:%S %z', '%Y-%m-%d %H:%M:%S', '%m/%d/%Y']:
                    try:
                        dt = datetime.strptime(date_str.split()[0] if '/' in date_str else date_str, fmt.split()[0] if '%' in fmt else fmt)
                        return dt.strftime('%Y-%m-%d')
                    except ValueError:
                        continue
                
                # 如果都失败，尝试提取年月日
                year_match = re.search(r'\b(19|20)\d{2}\b', date_str)
                if year_match:
                    # 简单的月份和日期提取
                    month_match = re.search(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b', date_str, re.IGNORECASE)
                    day_match = re.search(r'\b(\d{1,2})\b', date_str)
                    
                    months = {'jan':1, 'feb':2, 'mar':3, 'apr':4, 'may':5, 'jun':6,
                             'jul':7, 'aug':8, 'sep':9, 'oct':10, 'nov':11, 'dec':12}
                    
                    year = year_match.group(0)
                    month = months.get(month_match.group(1).lower() if month_match else None, 1)
                    day = int(day_match.group(1)) if day_match else 1
                    
                    return f"{year}-{month:02d}-{day:02d}"
            except Exception:
                pass
    
    return ""

def extract_body(email_text):
    """
    增强的邮件正文提取函数
    智能识别正文内容，去除引用和签名
    """
    if not email_text or len(email_text) < 10:
        return ""
    
    # 找到第一个空行，之后是正文
    lines = email_text.split('\n')
    body_start = 0
    for i, line in enumerate(lines):
        if line.strip() == '':
            body_start = i + 1
            break
    
    body_lines = lines[body_start:]
    
    # 去除引用内容（以 > 开头的行）
    cleaned_lines = []
    for line in body_lines:
        if not line.strip().startswith('>'):
            cleaned_lines.append(line)
    
    body = '\n'.join(cleaned_lines)
    
    # 去除签名（-- 之后的内容）
    if '--' in body:
        body = body.split('--')[0]
    
    # 清理 HTML 标签
    body = re.sub(r'<[^>]+>', ' ', body)
    # 清理特殊字符
    body = re.sub(r'\s+', ' ', body)
    # 清理转发标记
    body = re.sub(r'-+ Forwarded Message -+', '', body, flags=re.IGNORECASE)
    
    return body.strip()

def clean_text(text):
    """
    清洗文本：转小写、去特殊字符、去 URL、去数字、去多余空格
    """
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

def remove_stopwords(text):
    """
    移除英文停用词
    """
    if not text:
        return ""
    
    # 分词
    words = text.split()
    # 过滤停用词
    filtered_words = [word for word in words if word not in STOPWORDS]
    
    return ' '.join(filtered_words)

# 注册 UDF
extract_subject_udf = udf(extract_subject, StringType())
extract_sender_udf = udf(extract_sender, StringType())
extract_date_udf = udf(extract_date, StringType())
extract_body_udf = udf(extract_body, StringType())
clean_text_udf = udf(clean_text, StringType())
remove_stopwords_udf = udf(remove_stopwords, StringType())

# ============================================
# 3. 读取数据
# ============================================

print("\n正在加载数据...")

# 使用 pandas 读取（避免 Spark CSV 解析问题）
import pandas as pd
try:
    df_pd = pd.read_csv("data/email_processed.csv", encoding='utf-8-sig')
    print(f"✓ Pandas 加载数据：{len(df_pd)} 条记录")
except Exception as e:
    print(f"❌ 读取数据失败：{e}")
    print("尝试使用 Spark 读取...")
    df_spark = spark.read.csv("data/email_processed.csv", header=True, inferSchema=True, escape='"')
    df_pd = df_spark.toPandas()
    print(f"✓ Spark 加载数据：{len(df_pd)} 条记录")

# 转换为 Spark DataFrame
df = spark.createDataFrame(df_pd)

# ============================================
# 4. 应用转换
# ============================================

print("\n正在提取邮件特征...")

df_clean = df.withColumn("subject", extract_subject_udf(col("origin"))) \
             .withColumn("sender", extract_sender_udf(col("origin"))) \
             .withColumn("date_extracted", extract_date_udf(col("origin"))) \
             .withColumn("body", extract_body_udf(col("origin"))) \
             .withColumn("subject_clean", clean_text_udf(col("subject"))) \
             .withColumn("body_clean", clean_text_udf(col("body"))) \
             .withColumn("subject_no_stopwords", remove_stopwords_udf(col("subject_clean"))) \
             .withColumn("body_no_stopwords", remove_stopwords_udf(col("body_clean"))) \
             .withColumn("email_length", length(col("origin"))) \
             .withColumn("subject_length", length(col("subject"))) \
             .withColumn("body_length", length(col("body"))) \
             .withColumn("subject_clean_length", length(col("subject_clean"))) \
             .withColumn("body_clean_length", length(col("body_clean")))

print(f"✓ 特征提取完成")

# ============================================
# 5. 显示结果
# ============================================

print("\n清洗后的数据预览:")
df_clean.select("label", "subject", "subject_clean", "subject_no_stopwords").show(5, truncate=80)

print("\n统计信息:")
df_clean.describe(["email_length", "subject_length", "body_length", "subject_clean_length", "body_clean_length"]).show()

# 显示停用词移除效果对比
print("\n停用词移除效果对比:")
sample_data = df_clean.select("subject_clean", "subject_no_stopwords", "body_clean", "body_no_stopwords").limit(3).collect()
for i, row in enumerate(sample_data):
    print(f"\n样本 {i+1}:")
    print(f"  原始：{row['subject_clean'][:100] if row['subject_clean'] else 'N/A'}")
    print(f"  去停用词后：{row['subject_no_stopwords'][:100] if row['subject_no_stopwords'] else 'N/A'}")

# ============================================
# 6. 保存结果
# ============================================

print("\n保存处理结果...")

# 选择所有需要的列
df_final = df_clean.select(
    "label",
    "subject",
    "sender",
    "date_extracted",
    "body",
    "subject_clean",
    "body_clean",
    "subject_no_stopwords",
    "body_no_stopwords",
    "email_length",
    "subject_length",
    "body_length",
    "subject_clean_length",
    "body_clean_length"
)

# 转换为 pandas 并保存
df_pd = df_final.toPandas()
df_pd.to_csv("data/email_features_enhanced.csv", index=False, encoding='utf-8')
print("✓ 增强特征数据已保存到 data/email_features_enhanced.csv")

# 保存用于建模的干净数据（包含停用词移除版本）
df_model = df_final.select("label", "subject_clean", "body_clean", "subject_no_stopwords", "body_no_stopwords").toPandas()
df_model.to_csv("data/email_for_modeling_enhanced.csv", index=False, encoding='utf-8')
print("✓ 增强建模数据已保存到 data/email_for_modeling_enhanced.csv")

# 只保存最简洁的版本（不含停用词）
df_model_simple = df_final.select("label", "subject_no_stopwords", "body_no_stopwords").toPandas()
df_model_simple.columns = ['label', 'subject_clean', 'body_clean']
df_model_simple.to_csv("data/email_for_modeling.csv", index=False, encoding='utf-8')
print("✓ 简洁建模数据已保存到 data/email_for_modeling.csv")

print("\n" + "=" * 60)
print("Step 2: 数据清洗和特征提取（增强版） - 完成!")
print("=" * 60)

# 打印示例对比
print("\n示例邮件对比:")
print("-" * 60)
if len(df_pd) > 0:
    sample = df_pd.iloc[0]
    print(f"原始主题：{sample['subject']}")
    print(f"清洗后：{sample['subject_clean']}")
    print(f"去停用词后：{sample['subject_no_stopwords']}")
    print(f"正文字数：{sample['body_length']} → 清洗后：{sample['body_clean_length']}")
