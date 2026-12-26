"""
快速保存模型及其信息文件
"""
from models.predictor import GrowthPredictor
import pandas as pd
import os

# 加载处理后的数据
df = pd.read_csv('data/processed/greenhouse_processed.csv')

# 创建预测器并训练
predictor = GrowthPredictor()
X, y = predictor.prepare_data(df)

# 训练随机森林模型
result = predictor.train_model(X, y, model_name='random_forest')

# 保存模型（会自动生成 info 文件）
model_path = predictor.save_model('greenhouse_random_forest')

print(f"\n模型已保存到：{model_path}")
print("✓ 包含 model.pkl 和 info.json 两个文件")
