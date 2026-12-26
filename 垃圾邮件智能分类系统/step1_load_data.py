"""
垃圾邮件分类系统 - 数据预处理
使用 PySpark 进行数据处理
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, regexp_replace, lower, length, avg, max, min, sum
import pandas as pd
import matplotlib.pyplot as plt
import os

# 创建 SparkSession
spark = SparkSession.builder \
    .appName("Spam Email Classification") \
    .master("local[*]") \
    .config("spark.sql.shuffle.partitions", "4") \
    .config("spark.driver.memory", "4g") \
    .config("spark.executor.memory", "4g") \
    .config("spark.hadoop.hadoop.home.dir", "C:\\hadoop") \
    .getOrCreate()

# 设置日志级别
spark.sparkContext.setLogLevel("WARN")

print("=" * 60)
print("Step 1: 读取原始数据")
print("=" * 60)

# 读取 CSV 数据
df_raw = spark.read.csv("email_origin.csv", header=True, inferSchema=True, multiLine=True, escape='"')

print(f"✓ 数据加载完成")
print(f"总记录数：{df_raw.count()}")
print(f"列名：{df_raw.columns}")

# 显示数据结构
print("\n数据结构预览:")
df_raw.printSchema()

print("\n前 5 条数据预览:")
df_raw.show(5, truncate=False)

# 数据统计信息
print("\n数据统计信息:")
df_raw.describe().show()

# 检查标签分布
print("=" * 60)
print("Step 2: 标签分布分析")
print("=" * 60)

label_dist = df_raw.groupBy("label").count().orderBy("label")
print("标签分布:")
label_dist.show()

# 计算垃圾邮件和正常邮件的比例
total = df_raw.count()
spam_count = df_raw.filter(col("label") == 1).count()
ham_count = df_raw.filter(col("label") == 0).count()

print(f"\n正常邮件 (label=0): {ham_count} ({ham_count/total*100:.2f}%)")
print(f"垃圾邮件 (label=1): {spam_count} ({spam_count/total*100:.2f}%)")

# 邮件长度统计分析
print("=" * 60)
print("Step 2.3: 邮件长度统计分析")
print("=" * 60)

# 计算每封邮件的长度（假设 message 列包含邮件内容）
# 如果列名不是 message，请根据实际情况修改
content_col = 'message' if 'message' in df_raw.columns else df_raw.columns[-1]  # 默认使用最后一列作为内容列
print(f"使用的内容列：{content_col}")

# 添加长度列
df_with_length = df_raw.withColumn("email_length", length(col(content_col)))

# 计算整体统计信息
avg_length = df_with_length.agg({"email_length": "avg"}).collect()[0][0]
max_length = df_with_length.agg({"email_length": "max"}).collect()[0][0]
min_length = df_with_length.agg({"email_length": "min"}).collect()[0][0]
total_length = df_with_length.agg({"email_length": "sum"}).collect()[0][0]

print(f"\n邮件长度统计:")
print(f"  平均邮件长度：{avg_length:.2f} 字符")
print(f"  最大邮件长度：{max_length} 字符")
print(f"  最小邮件长度：{min_length} 字符")
print(f"  总字符数：{total_length:,} 字符")

# 分别计算正常邮件和垃圾邮件的长度统计
print(f"\n正常邮件 (label=0) 长度统计:")
ham_stats = df_with_length.filter(col("label") == 0).select(
    col("email_length").alias("avg_length").cast("double"),
    col("email_length"),
    col("email_length")
).agg(
    avg("email_length").alias("avg_len"),
    max("email_length").alias("max_len"),
    min("email_length").alias("min_len")
).collect()[0]
print(f"  平均长度：{ham_stats['avg_len']:.2f} 字符")
print(f"  最大长度：{ham_stats['max_len']} 字符")
print(f"  最小长度：{ham_stats['min_len']} 字符")

print(f"\n垃圾邮件 (label=1) 长度统计:")
spam_stats = df_with_length.filter(col("label") == 1).agg(
    avg("email_length").alias("avg_len"),
    max("email_length").alias("max_len"),
    min("email_length").alias("min_len")
).collect()[0]
print(f"  平均长度：{spam_stats['avg_len']:.2f} 字符")
print(f"  最大长度：{spam_stats['max_len']} 字符")
print(f"  最小长度：{spam_stats['min_len']} 字符")

# 保存包含长度信息的数据
df_with_length_pd = df_with_length.toPandas()
df_with_length_pd.to_csv("data/email_with_length.csv", index=False, encoding='utf-8')
print("\n✓ 包含长度信息的数据已保存到 data/email_with_length.csv")

# 生成类别分布饼图
print("=" * 60)
print("Step 2.5: 生成类别分布饼图")
print("=" * 60)

# 配置中文字体（Windows 系统）
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'KaiTi']  # 黑体、微软雅黑、楷体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 创建可视化输出目录
os.makedirs('visualizations', exist_ok=True)

# 创建饼图
fig, ax = plt.subplots(figsize=(10, 8))
labels = ['正常邮件 (Ham)', '垃圾邮件 (Spam)']
sizes = [ham_count, spam_count]
colors = ['#4CAF50', '#FF5722']  # 绿色代表正常，红色代表垃圾
explode = (0.05, 0.05)  # 稍微分离两个扇区

ax.pie(sizes, explode=explode, labels=labels, colors=colors, autopct='%1.2f%%',
       startangle=90, pctdistance=0.85, textprops={'fontsize': 12, 'fontweight': 'bold'})

# 添加中心圆圈使图表更美观
centre_circle = plt.Circle((0, 0), 0.70, fc='white', linewidth=2)
fig.gca().add_patch(centre_circle)

ax.set_title('原始数据集类别分布饼图', fontsize=16, fontweight='bold', pad=20)
ax.axis('equal')

# 在图表中心显示总数
plt.text(0, 0, f'总数：{total}\n条记录', ha='center', va='center', 
         fontsize=14, fontweight='bold', bbox=dict(boxstyle='round,pad=0.5', facecolor='lightblue', alpha=0.3))

# 保存图表
plt.tight_layout()
plt.savefig('visualizations/class_distribution_pie_chart.png', dpi=300, bbox_inches='tight')
print("✓ 类别分布饼图已保存到 visualizations/class_distribution_pie_chart.png")

# 同时保存一份低分辨率版本方便快速查看
plt.savefig('visualizations/class_distribution_pie_chart_low_res.jpg', dpi=150, bbox_inches='tight')
print("✓ 低分辨率版本已保存到 visualizations/class_distribution_pie_chart_low_res.jpg")

plt.show()

# 保存中间结果
print("\n" + "=" * 60)
print("Step 3: 数据保存")
print("=" * 60)

# 生成数据加载流程图
print("=" * 60)
print("Step 3.5: 生成数据加载流程图")
print("=" * 60)

from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
import matplotlib.patches as mpatches

# 配置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'KaiTi']
plt.rcParams['axes.unicode_minus'] = False

# 创建流程图
fig, ax = plt.subplots(figsize=(16, 12))
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

# 定义节点样式
node_style = dict(boxstyle='round,pad=0.5', facecolor='#E3F2FD', edgecolor='#1976D2', linewidth=2)
start_end_style = dict(boxstyle='round,pad=0.5', facecolor='#C8E6C9', edgecolor='#388E3C', linewidth=2)
data_style = dict(boxstyle='round,pad=0.5', facecolor='#FFF3E0', edgecolor='#F57C00', linewidth=2, ls='--')

# 绘制流程节点
nodes = [
    # 开始节点
    {'text': '开始', 'pos': (50, 95), 'style': start_end_style},
    
    # Step 1
    {'text': 'Step 1: 读取原始数据\nemail_origin.csv', 'pos': (50, 82), 'style': node_style},
    
    # Step 2
    {'text': 'Step 2: 标签分布分析\n• 统计正常/垃圾邮件数量\n• 计算百分比', 'pos': (50, 68), 'style': node_style},
    
    # Step 2.3
    {'text': 'Step 2.3: 邮件长度统计分析\n• 计算平均、最大、最小长度\n• 分类别统计长度', 'pos': (50, 52), 'style': node_style},
    
    # Step 2.5
    {'text': 'Step 2.5: 生成类别分布饼图\n• 可视化标签分布\n• 保存图表', 'pos': (50, 36), 'style': node_style},
    
    # Step 3
    {'text': 'Step 3: 数据保存\n• email_with_length.csv\n• email_processed.csv\n• email_sample.csv', 'pos': (50, 20), 'style': node_style},
    
    # 结束节点
    {'text': '完成', 'pos': (50, 5), 'style': start_end_style},
]

# 绘制箭头
arrow_props = dict(arrowstyle='->', color='#424242', lw=2, mutation_scale=20)

# 绘制所有节点和箭头
prev_pos = None
for i, node in enumerate(nodes):
    x, y = node['pos']
    
    # 创建文本框
    if i == 0 or i == len(nodes) - 1:  # 开始/结束节点
        bbox = ax.text(x, y, node['text'], ha='center', va='center', fontsize=14, fontweight='bold',
                      bbox=node['style'])
    else:
        bbox = ax.text(x, y, node['text'], ha='center', va='center', fontsize=11,
                      bbox=node['style'])
    
    # 绘制箭头
    if prev_pos is not None:
        ax.annotate('', xy=(x, y + 5), xytext=(prev_pos[0], prev_pos[1] - 5),
                   arrowprops=arrow_props)
    
    prev_pos = (x, y)

# 添加数据输出说明
data_outputs = [
    ('class_distribution_pie_chart.png\n(高清版)', (80, 36)),
    ('class_distribution_pie_chart_low_res.jpg\n(快速查看版)', (80, 30)),
    ('email_with_length.csv\n(含长度信息)', (80, 20)),
    ('email_processed.csv\n(完整数据)', (20, 20)),
    ('email_sample.csv\n(前 1000 条样本)', (20, 14)),
]

for text, pos in data_outputs:
    ax.text(pos[0], pos[1], text, ha='center' if pos[0] == 50 else ('left' if pos[0] > 50 else 'right'),
           va='center', fontsize=9, style='italic',
           bbox=data_style)
    
    # 绘制虚线连接到对应节点
    if pos[0] == 80:  # 右侧输出
        ax.plot([62, 75], [pos[1], pos[1]], '--', color='#F57C00', lw=1.5, alpha=0.6)
    elif pos[0] == 20:  # 左侧输出
        ax.plot([38, 25], [pos[1], pos[1]], '--', color='#F57C00', lw=1.5, alpha=0.6)

# 添加标题
ax.text(50, 98, '垃圾邮件分类系统 - 数据加载流程图', ha='center', va='top',
       fontsize=18, fontweight='bold', color='#1976D2')

# 添加图例
legend_elements = [
    mpatches.Patch(facecolor='#C8E6C9', edgecolor='#388E3C', label='开始/结束'),
    mpatches.Patch(facecolor='#E3F2FD', edgecolor='#1976D2', label='处理步骤'),
    mpatches.Patch(facecolor='#FFF3E0', edgecolor='#F57C00', ls='--', label='数据输出')
]
ax.legend(handles=legend_elements, loc='upper right', fontsize=10, framealpha=0.9)

plt.tight_layout()
plt.savefig('visualizations/data_loading_flowchart.png', dpi=300, bbox_inches='tight')
print("✓ 数据加载流程图已保存到 visualizations/data_loading_flowchart.png")

plt.savefig('visualizations/data_loading_flowchart_low_res.jpg', dpi=150, bbox_inches='tight')
print("✓ 低分辨率流程图已保存到 visualizations/data_loading_flowchart_low_res.jpg")

plt.show()
print("正在将数据转换为 pandas DataFrame...")
df_pd = df_raw.toPandas()
df_pd.to_csv("data/email_processed.csv", index=False, encoding='utf-8')
print("✓ 完整数据已保存到 data/email_processed.csv")

# 也保存一份样本方便查看
df_sample_pd = df_raw.limit(1000).toPandas()
df_sample_pd.to_csv("data/email_sample.csv", index=False, encoding='utf-8')
print("✓ 前 1000 条样本已保存到 data/email_sample.csv")

print("\n" + "=" * 60)
print("数据预处理 - Step 1 完成!")
print("=" * 60)

# 保持 SparkSession 运行以便后续使用
# spark.stop()
