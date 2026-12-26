
import pandas as pd

# 读取 CSV 文件
file_path = 'modified_brands_and_price.csv'  # 替换为你的 CSV 文件路径
data = pd.read_csv(file_path)

# 找出最低价和最高价
min_price_row = data.loc[data['新车含税价'].idxmin()]
max_price_row = data.loc[data['新车含税价'].idxmax()]

# 输出结果
print(f"最低新车含税价: {min_price_row['新车含税价']} 元，厂商: {min_price_row['基本参数.厂商']}")
print(f"最高新车含税价: {max_price_row['新车含税价']} 元，厂商: {max_price_row['基本参数.厂商']}")
import sys
print(sys.executable)

