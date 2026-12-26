"""完整检查所有文件的标签分布"""
import pandas as pd
from pathlib import Path

data_dir = Path('./data')
csv_files = sorted(data_dir.glob('*.csv'))

print("="*80)
print("完整检查标签分布")
print("="*80)

all_labels = set()

for csv_file in csv_files:
    print(f"\n{csv_file.name}:")
    try:
        # 读取全部数据
        df = pd.read_csv(csv_file, encoding='latin-1')
        # 清洗列名
        df.columns = df.columns.str.strip()
        
        print(f"  总行数: {len(df):,}")
        print(f"  总列数: {len(df.columns)}")
        
        if 'Label' in df.columns:
            label_counts = df['Label'].value_counts()
            print(f"  标签分布:")
            for label, count in label_counts.items():
                percent = count / len(df) * 100
                print(f"    {label:30s}: {count:10d} ({percent:6.2f}%)")
                all_labels.add(label)
        else:
            print(f"  ⚠️  未找到 Label 列!")
            
    except Exception as e:
        print(f"  ❌ 错误: {str(e)}")

print("\n" + "="*80)
print("所有唯一标签类型:")
print("="*80)
for i, label in enumerate(sorted(all_labels), 1):
    print(f"  {i}. {label}")
