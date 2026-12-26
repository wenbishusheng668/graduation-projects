# -*- coding: utf-8 -*-
"""
查看和更新模型性能数据
"""

import sqlite3
from pathlib import Path
import json

def view_current_models():
    """查看当前数据库中的模型数据"""
    conn = sqlite3.connect('flower_system.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT backbone_name, label, top1_accuracy, param_count, avg_inference_time, ckpt_path
        FROM models
    ''')
    
    rows = cursor.fetchall()
    
    print("="*80)
    print("当前数据库中的模型数据")
    print("="*80)
    print(f"{'模型':<15} | {'准确率':<10} | {'参数量':<12} | {'耗时(ms)':<10}")
    print("-"*80)
    
    for row in rows:
        print(f"{row[0]:<15} | {row[2]:<10.4f} | {row[3]:<12,} | {row[4]:<10.1f}")
    
    print("="*80)
    conn.close()


def update_from_evaluation_results():
    """从评估结果文件中读取真实数据并更新数据库"""
    conn = sqlite3.connect('flower_system.db')
    cursor = conn.cursor()
    
    # 尝试从 evaluation_results.json 读取
    eval_file = Path("outputs/evaluation_results.json")
    
    if eval_file.exists():
        print("\n📖 从 evaluation_results.json 读取数据...")
        with open(eval_file, 'r', encoding='utf-8') as f:
            eval_data = json.load(f)
        
        # 更新每个模型的准确率
        if 'metrics' in eval_data:
            for backbone, metrics in eval_data['metrics'].items():
                top1_acc = metrics.get('Top-1', 0)
                cursor.execute(
                    "UPDATE models SET top1_accuracy = ? WHERE backbone_name = ?",
                    (top1_acc, backbone)
                )
                print(f"  ✅ 更新 {backbone}: Top-1 = {top1_acc:.4f}")
        
        # 更新参数量和推理时间
        if 'parameters' in eval_data:
            for backbone, params in eval_data['parameters'].items():
                total_params = params.get('total', 0)
                cursor.execute(
                    "UPDATE models SET param_count = ? WHERE backbone_name = ?",
                    (total_params, backbone)
                )
        
        if 'speed' in eval_data:
            for backbone, speed in eval_data['speed'].items():
                avg_time = speed.get('avg_ms', 0)
                cursor.execute(
                    "UPDATE models SET avg_inference_time = ? WHERE backbone_name = ?",
                    (avg_time, backbone)
                )
        
        conn.commit()
        print("\n✅ 已从评估结果文件更新数据库")
    else:
        print("\n⚠️  未找到 evaluation_results.json 文件")
        print("建议先运行: python evaluate_comprehensive.py")
    
    conn.close()


def manual_update():
    """手动输入真实的训练结果"""
    print("\n请输入各模型的真实训练结果：")
    print("-" * 80)
    
    conn = sqlite3.connect('flower_system.db')
    cursor = conn.cursor()
    
    models_to_update = ['resnet50', 'desnet101', 'vgg16']
    
    for backbone in models_to_update:
        print(f"\n模型: {backbone}")
        try:
            accuracy = float(input(f"  Top-1 准确率 (例如 0.9927): "))
            inference_time = float(input(f"  平均推理耗时 ms (例如 12.5): "))
            
            cursor.execute(
                "UPDATE models SET top1_accuracy = ?, avg_inference_time = ? WHERE backbone_name = ?",
                (accuracy, inference_time, backbone)
            )
            print(f"  ✅ 已更新")
        except ValueError:
            print(f"  ⚠️  跳过（输入无效）")
    
    conn.commit()
    conn.close()
    print("\n✅ 手动更新完成")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "view":
            view_current_models()
        elif sys.argv[1] == "update":
            update_from_evaluation_results()
        elif sys.argv[1] == "manual":
            manual_update()
    else:
        # 默认显示当前数据
        view_current_models()
        print("\n使用方法:")
        print("  python update_model_data.py view     # 查看当前数据")
        print("  python update_model_data.py update   # 从评估结果自动更新")
        print("  python update_model_data.py manual   # 手动输入真实数据")
