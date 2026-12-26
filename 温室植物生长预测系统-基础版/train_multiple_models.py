"""
多模型对比训练 - 温室植物生长预测
训练多个模型并进行性能对比
"""
from models.predictor import GrowthPredictor
import pandas as pd
import json
from datetime import datetime

print("=" * 80)
print("温室植物生长等级预测 - 多模型对比训练")
print("=" * 80)

# 1. 加载数据
print("\n[步骤 1] 加载数据...")
df = pd.read_csv('data/processed/greenhouse_processed.csv')
print(f"✓ 数据加载成功：{df.shape[0]} 条记录，{df.shape[1]} 个特征")

# 2. 准备数据
print("\n[步骤 2] 准备训练数据...")
predictor = GrowthPredictor()
X, y = predictor.prepare_data(df)
print(f"✓ 数据准备完成：X={X.shape}, y={y.shape}")

# 3. 训练多个模型
print("\n[步骤 3] 训练多个模型...")
print("-" * 80)

models_to_train = [
    'random_forest',      # 随机森林
    'xgboost',           # XGBoost
    'lightgbm',          # LightGBM
    'gradient_boosting', # 梯度提升
    'logistic_regression' # 逻辑回归
]

results = []

for model_name in models_to_train:
    print(f"\n正在训练 {model_name.upper()}...")
    try:
        result = predictor.train_model(X, y, model_name=model_name)
        
        # 从嵌套的 metrics 字典中获取指标
        metrics = result.get('metrics', {})
        accuracy = metrics.get('accuracy', 0.0)
        precision = metrics.get('precision', 0.0)
        recall = metrics.get('recall', 0.0)
        f1_score_val = metrics.get('f1', 0.0)  # 注意：predictor 返回的是 'f1' 不是 'f1_score'
        
        results.append({
            'model_name': model_name,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1_score_val
        })
        
        print(f"✓ {model_name} 训练完成")
        print(f"  准确率：{accuracy:.4f}")
        print(f"  精确率：{precision:.4f}")
        print(f"  召回率：{recall:.4f}")
        print(f"  F1 分数：{f1_score_val:.4f}")
        
        # 保存模型
        model_path = predictor.save_model(f'greenhouse_{model_name}')
        print(f"  模型已保存：{model_path}")
        
    except Exception as e:
        import traceback
        print(f"✗ {model_name} 训练失败：{e}")
        print(f"  错误详情：{traceback.format_exc()}")
        results.append({
            'model_name': model_name,
            'error': str(e)
        })

print("-" * 80)

# 4. 模型性能对比
print("\n[步骤 4] 模型性能对比")
print("=" * 80)
print(f"{'模型名称':<20} {'准确率':<10} {'精确率':<10} {'召回率':<10} {'F1 分数':<10}")
print("=" * 80)

# 按准确率排序
sorted_results = sorted([r for r in results if 'error' not in r], 
                       key=lambda x: x['accuracy'], reverse=True)

for r in sorted_results:
    print(f"{r['model_name']:<20} {r['accuracy']:<10.4f} {r['precision']:<10.4f} "
          f"{r['recall']:<10.4f} {r['f1_score']:<10.4f}")

print("=" * 80)

# 5. 保存对比结果
print("\n[步骤 5] 保存对比结果...")
comparison_result = {
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'dataset_info': {
        'samples': len(df),
        'features': len(X.columns),
        'classes': len(y.unique())
    },
    'models': sorted_results,
    'best_model': sorted_results[0]['model_name'] if sorted_results else None
}

with open('models/saved_models/model_comparison.json', 'w', encoding='utf-8') as f:
    json.dump(comparison_result, f, ensure_ascii=False, indent=2)

print(f"✓ 对比结果已保存到：models/saved_models/model_comparison.json")

# 6. 特征重要性分析（仅对最后一个训练的模型）
print("\n[步骤 6] 特征重要性分析...")
if hasattr(predictor.current_model, 'feature_importances_'):
    feature_importance = dict(zip(X.columns, predictor.current_model.feature_importances_))
    
    # 按重要性排序
    sorted_importance = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
    
    print("\n特征重要性排名:")
    print("-" * 80)
    for i, (feature, importance) in enumerate(sorted_importance[:10], 1):
        print(f"{i:2d}. {feature:<10} {importance:.4f}")
    print("-" * 80)
    
    # 保存特征重要性
    with open('models/saved_models/feature_importance.json', 'w', encoding='utf-8') as f:
        json.dump(dict(sorted_importance), f, ensure_ascii=False, indent=2)
    
    print(f"✓ 特征重要性已保存")

print("\n" + "=" * 80)
print("✅ 多模型对比训练完成！")
print("=" * 80)

# 7. 建议
print("\n📊 建议使用:")
if sorted_results:
    best = sorted_results[0]
    print(f"  最佳模型：{best['model_name']}")
    print(f"  准确率：{best['accuracy']:.2%}")
    print(f"\n推荐用于生产环境，如需更高精度可考虑:")
    print(f"  - 特征工程优化")
    print(f"  - 超参数调优")
    print(f"  - 模型融合")

print()
