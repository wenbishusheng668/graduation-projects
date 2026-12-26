"""
从真实数据集中提取测试样本
从 train_processed.csv 中提取 15 个关键特征，并为每种攻击类型生成测试数据
"""

import pandas as pd
import numpy as np
from datetime import datetime

# 15 个关键特征（最终选择的特征）
final_features = [
    'Flow_Asymmetry', 'Small_Packet_Ratio', 'Win_Bytes_Anomaly',
    'Fwd Packet Length Max', 'SYN_Ratio', 'ACK_Ratio',
    'Infiltration_Score', 'Total TCP Flow Time', 'Init Bwd Win Bytes',
    'Subflow_Activity', 'Bwd IAT Max', 'Bwd IAT Total',
    'Fwd Packets/s', 'Bwd Packets/s', 'Subflow Bwd Bytes'
]

print("="*60)
print("从真实数据集提取测试样本")
print("="*60)

# 加载带自定义特征的测试集
print("\n正在加载 data/test_with_custom_features.csv...")
df = pd.read_csv('data/test_with_custom_features.csv')
print(f"✅ 数据集大小：{df.shape}")

# 检查必需特征
print(f"\n检查 15 个关键特征...")
missing = [f for f in final_features if f not in df.columns]
if missing:
    print(f"❌ 缺少特征：{missing}")
    # 尝试找相似的列名
    print(f"可用特征：{df.columns.tolist()}")
else:
    print(f"✅ 所有特征都存在")

# 检查标签列
label_col = None
for col in ['Label', 'label', 'Label_Encoded', 'Attack']:
    if col in df.columns:
        label_col = col
        break

if label_col:
    print(f"✅ 标签列：{label_col}")
    print(f"类别分布：\n{df[label_col].value_counts()}")
else:
    print("❌ 未找到标签列")
    label_col = 'Label'  # 默认

# 提取特征和标签
data_with_labels = df[final_features + [label_col]].copy()

# 删除缺失值
data_with_labels = data_with_labels.dropna()
print(f"\n清理后样本数：{len(data_with_labels):,}")

# 为每种类别提取典型样本
print("\n正在为每种类别提取典型样本...")

# 正常流量样本（Benign）- 标签 1
benign_samples = data_with_labels[data_with_labels[label_col] == 1].head(50)
print(f"✓ 正常流量：{len(benign_samples)} 条")

# DDoS 攻击样本 - 标签 3
ddos_samples = data_with_labels[data_with_labels[label_col] == 3].head(50)
print(f"✓ DDoS 攻击：{len(ddos_samples)} 条")

# Portscan 攻击样本 - 标签 12
portscan_samples = data_with_labels[data_with_labels[label_col] == 12].head(50)
print(f"✓ Portscan 攻击：{len(portscan_samples)} 条")

# Web 攻击样本 - 标签 14, 15, 16
web_samples_14 = data_with_labels[data_with_labels[label_col] == 14].head(20)
web_samples_15 = data_with_labels[data_with_labels[label_col] == 15].head(20)
web_samples_16 = data_with_labels[data_with_labels[label_col] == 16].head(10)
web_samples = pd.concat([web_samples_14, web_samples_15, web_samples_16])
print(f"✓ Web 攻击：{len(web_samples)} 条")

# 合并所有样本
test_data = pd.concat([
    benign_samples,
    ddos_samples,
    portscan_samples,
    web_samples
], ignore_index=True)

# 打乱顺序
test_data = test_data.sample(frac=1, random_state=42).reset_index(drop=True)

print(f"\n📊 总样本数：{len(test_data):,}")
print(f"📊 类别分布：")
print(test_data[label_col].value_counts())

# 保存
import os
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
filename = f'data/real_test_data_{timestamp}.csv'
test_data.to_csv(filename, index=False, encoding='utf-8-sig')

print(f"\n💾 已保存至：{filename}")

# 显示部分数据
print(f"\n【数据预览】")
print(test_data[final_features[:5] + [label_col]].head())

print(f"\n✅ 测试数据生成完成！")
print(f"\n使用说明：")
print(f"1. 打开可视化系统")
print(f"2. 进入【单条检测】页面")
print(f"3. 点击【DDoS 攻击样本】、【Portscan 扫描样本】或【Web 攻击样本】按钮")
print(f"4. 系统会自动从测试集中随机选择真实样本进行预测")
print(f"或者使用批量检测：")
print(f"1. 进入【批量检测】页面")
print(f"2. 上传文件：{filename}")
print(f"3. 查看检测结果")
