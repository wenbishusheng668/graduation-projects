"""
从 CSV 文件生成多个小型测试数据集
用于测试和开发目的
"""
import pandas as pd
import numpy as np
import os
from datetime import datetime


def generate_test_datasets(input_file, output_dir='test_datasets', num_datasets=5, min_rows=10, max_rows=50):
    """
    从输入 CSV 文件生成多个小型测试数据集
    
    参数:
        input_file: 输入的 CSV 文件路径
        output_dir: 输出目录
        num_datasets: 生成的测试数据集数量
        min_rows: 每个数据集的最小行数
        max_rows: 每个数据集的最大行数
    """
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 读取原始数据
    print(f"正在读取文件：{input_file}")
    df = pd.read_csv(input_file)
    print(f"✓ 原始数据共 {len(df)} 行，{len(df.columns)} 列")
    
    # 获取所有列名
    columns = df.columns.tolist()
    print(f"列名：{columns[:5]}... (共 {len(columns)} 列)")
    
    generated_files = []
    
    # 生成多个不同大小的测试数据集
    for i in range(num_datasets):
        # 随机确定行数
        if i == 0:
            # 第一个数据集：最小样本
            n_rows = min_rows
        elif i == num_datasets - 1:
            # 最后一个数据集：最大样本
            n_rows = min(max_rows, len(df))
        else:
            # 中间数据集：随机大小
            n_rows = np.random.randint(min_rows, max_rows)
        
        # 确保不超过原始数据量
        n_rows = min(n_rows, len(df))
        
        # 随机采样（可重复）
        sample_df = df.sample(n=n_rows, replace=False, random_state=i).reset_index(drop=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"test_dataset_{i+1}_{n_rows}rows_{timestamp}.csv"
        filepath = os.path.join(output_dir, filename)
        
        # 保存文件
        sample_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        
        generated_files.append({
            'filename': filename,
            'filepath': filepath,
            'rows': n_rows,
            'columns': len(columns)
        })
        
        print(f"✓ 生成测试集 {i+1}/{num_datasets}: {filename} ({n_rows} 行)")
    
    # 生成特殊测试集
    print("\n正在生成特殊测试集...")
    
    # 1. 均衡类别分布测试集
    if 'Class' in df.columns:
        balanced_df = create_balanced_dataset(df, samples_per_class=20)
        if balanced_df is not None:
            filename = f"test_balanced_{len(balanced_df)}rows_{timestamp}.csv"
            filepath = os.path.join(output_dir, filename)
            balanced_df.to_csv(filepath, index=False, encoding='utf-8-sig')
            generated_files.append({
                'filename': filename,
                'filepath': filepath,
                'rows': len(balanced_df),
                'columns': len(columns),
                'type': 'balanced'
            })
            print(f"✓ 生成均衡测试集：{filename}")
    
    # 2. 极端值测试集（包含异常值）
    extreme_df = create_extreme_values_dataset(df, n_samples=30)
    filename = f"test_extreme_{len(extreme_df)}rows_{timestamp}.csv"
    filepath = os.path.join(output_dir, filename)
    extreme_df.to_csv(filepath, index=False, encoding='utf-8-sig')
    generated_files.append({
        'filename': filename,
        'filepath': filepath,
        'rows': len(extreme_df),
        'columns': len(columns),
        'type': 'extreme'
    })
    print(f"✓ 生成极端值测试集：{filename}")
    
    # 3. 时间序列测试集（按时间顺序）
    if any(col in df.columns for col in ['date', 'time', 'Date', 'Time']):
        time_col = [col for col in df.columns if col.lower() in ['date', 'time']][0]
        sorted_df = df.sort_values(by=time_col).head(50)
        filename = f"test_timeseries_{len(sorted_df)}rows_{timestamp}.csv"
        filepath = os.path.join(output_dir, filename)
        sorted_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        generated_files.append({
            'filename': filename,
            'filepath': filepath,
            'rows': len(sorted_df),
            'columns': len(columns),
            'type': 'timeseries'
        })
        print(f"✓ 生成时间序列测试集：{filename}")
    
    # 打印总结
    print("\n" + "="*60)
    print("测试数据集生成完成！")
    print("="*60)
    print(f"输出目录：{os.path.abspath(output_dir)}")
    print(f"共生成 {len(generated_files)} 个测试文件:")
    print()
    
    for file_info in generated_files:
        file_type = f" [{file_info.get('type', 'random')}]" if 'type' in file_info else ""
        print(f"  • {file_info['filename']}")
        print(f"    ├─ 行数：{file_info['rows']}")
        print(f"    ├─ 列数：{file_info['columns']}{file_type}")
        print(f"    └─ 路径：{file_info['filepath']}")
        print()
    
    return generated_files


def create_balanced_dataset(df, samples_per_class=20):
    """
    创建类别均衡的数据集
    
    参数:
        df: 原始 DataFrame
        samples_per_class: 每个类别的样本数
    """
    if 'Class' not in df.columns:
        print("⚠ 未找到 'Class' 列，跳过均衡数据集生成")
        return None
    
    class_counts = df['Class'].value_counts()
    print(f"原始类别分布：{class_counts.to_dict()}")
    
    balanced_dfs = []
    for class_label in class_counts.index:
        class_data = df[df['Class'] == class_label]
        # 如果某个类别的样本不足，则使用全部样本
        n_samples = min(samples_per_class, len(class_data))
        sampled = class_data.sample(n=n_samples, random_state=42)
        balanced_dfs.append(sampled)
    
    balanced_df = pd.concat(balanced_dfs, ignore_index=True)
    print(f"均衡后类别分布：{balanced_df['Class'].value_counts().to_dict()}")
    
    return balanced_df


def create_extreme_values_dataset(df, n_samples=30):
    """
    创建包含极端值的数据集
    
    参数:
        df: 原始 DataFrame
        n_samples: 样本数量
    """
    # 选择数值型列
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    
    if not numeric_cols:
        print("⚠ 未找到数值型列，返回随机样本")
        return df.sample(n=n_samples, random_state=42)
    
    # 获取每列的极值
    extreme_indices = []
    
    for col in numeric_cols[:5]:  # 只处理前 5 列
        # 最大值索引
        max_idx = df[col].idxmax()
        extreme_indices.append(max_idx)
        
        # 最小值索引
        min_idx = df[col].idxmin()
        extreme_indices.append(min_idx)
    
    # 去重
    extreme_indices = list(set(extreme_indices))
    
    # 补充随机样本
    remaining = n_samples - len(extreme_indices)
    if remaining > 0:
        available_indices = [i for i in df.index if i not in extreme_indices]
        random_indices = np.random.choice(available_indices, size=min(remaining, len(available_indices)), replace=False)
        extreme_indices.extend(random_indices)
    
    extreme_df = df.loc[extreme_indices].reset_index(drop=True)
    
    return extreme_df


if __name__ == '__main__':
    # 配置参数
    INPUT_FILE = 'Greenhouse.csv'  # 输入文件
    OUTPUT_DIR = 'test_datasets'   # 输出目录
    NUM_DATASETS = 5              # 生成的测试集数量
    MIN_ROWS = 10                 # 最小行数
    MAX_ROWS = 50                 # 最大行数
    
    print("="*60)
    print("CSV 测试数据集生成工具")
    print("="*60)
    print()
    
    # 检查输入文件
    if not os.path.exists(INPUT_FILE):
        print(f"❌ 错误：找不到文件 '{INPUT_FILE}'")
        print("请确保文件在当前目录下")
        exit(1)
    
    # 生成测试数据集
    try:
        files = generate_test_datasets(
            input_file=INPUT_FILE,
            output_dir=OUTPUT_DIR,
            num_datasets=NUM_DATASETS,
            min_rows=MIN_ROWS,
            max_rows=MAX_ROWS
        )
        
        print("\n✅ 所有测试数据集生成成功！")
        
    except Exception as e:
        print(f"\n❌ 生成失败：{e}")
        import traceback
        traceback.print_exc()
