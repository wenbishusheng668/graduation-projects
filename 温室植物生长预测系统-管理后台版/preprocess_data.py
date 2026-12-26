"""
温室植物生长数据预处理脚本
将原始数据预处理并保存为 greenhouse_processed.csv
"""
from utils.data_preprocessing import DataPreprocessor
import pandas as pd
import os


def preprocess_and_save():
    """执行数据预处理并保存结果"""
    print("=" * 70)
    print("温室植物生长数据 - 预处理流程")
    print("=" * 70)
    
    # 1. 加载数据
    print("\n【步骤 1】加载数据...")
    data_file = 'Greenhouse_noisy_40pct.csv'
    
    if not os.path.exists(data_file):
        print(f"❌ 错误：找不到数据文件 {data_file}")
        return False
    
    df_original = pd.read_csv(data_file)
    print(f"✓ 成功加载数据：{df_original.shape[0]} 行 × {df_original.shape[1]} 列")
    print(f"✓ 目标变量分布:\n{df_original['Class'].value_counts()}")
    
    # 2. 数据预处理（使用新增的 full_pipeline_with_save 方法）
    print("\n【步骤 2】数据预处理...")
    preprocessor = DataPreprocessor()
    output_file = 'data/processed/greenhouse_processed.csv'
    
    result = preprocessor.full_pipeline_with_save(
        file_path=data_file,
        output_path=output_file,
        outlier_method='iqr',
        missing_strategy='mean'
    )
    
    if result is None:
        print("❌ 预处理失败")
        return False
    
    df_encoded, report, encoded_info = result
    
    print("\n" + "=" * 70)
    print("预处理报告摘要")
    print("=" * 70)
    print(f"原始数据：{report['original_shape']}")
    print(f"处理后数据：{report['processed_shape']}")
    print(f"处理行数：{report['rows_processed']}")
    print(f"特征数量：{report['feature_count']}")
    
    print("\n" + "=" * 70)
    print("✅ 数据预处理完成！")
    print("=" * 70)
    
    print("\n生成的文件:")
    print(f"  1. 处理后的数据：{output_file}")
    print(f"  2. 预处理报告：{output_file.replace('.csv', '_report.json')}")
    
    print("\n下一步操作:")
    print("  运行 train_multiple_models.py 进行多模型训练")
    
    return True


if __name__ == "__main__":
    try:
        success = preprocess_and_save()
        if success:
            print("\n" + "=" * 70)
            print("🎉 预处理流程执行成功！")
            print("=" * 70)
    except Exception as e:
        print(f"\n❌ 执行过程中出现错误：{str(e)}")
        import traceback
        traceback.print_exc()
