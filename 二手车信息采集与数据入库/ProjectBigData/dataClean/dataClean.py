from datetime import datetime
import pandas as pd
import re
# 1. 读取数据
file_path = "Car.merged_collections.csv"  # 替换为你的文件路径
df = pd.read_csv(file_path,dtype=str)

# 2. 检查数据基本信息
print(df.head())  # 查看前几行数据
print(df.info())  # 查看列类型、空值等信息

# 数据清洗
# 定义一个提取价格并转换为数字的函数
def extract_and_convert_price(price_str):
    if isinstance(price_str, float):  # 处理浮动类型直接返回
        price_str = str(price_str)

    # 使用正则表达式提取价格（支持带“万”、“元”等单位的价格）
    match = re.search(r'(\d[\d,]*\.?\d*)(万|元)?', price_str)
    if match:
        price = match.group(1)  # 获取数字部分
        unit = match.group(2)  # 获取单位（万或者元）

        # 去掉逗号
        price = price.replace(",", "")

        # 如果包含“万”，则乘以10000
        if unit == "万":
            return float(price) * 10000
        # 如果没有单位，直接返回数值
        elif unit == "元" or not unit:
            return float(price)
    return None

# 假设df是你的DataFrame
df['现价格'] = df['现价格'].apply(extract_and_convert_price)
df['新车含税价'] = df['新车含税价'].apply(extract_and_convert_price)

# 查看结果
print(df[['现价格', '新车含税价']].head())
# 获取现价格和新车含税价的最大和最小值
max_price = df['现价格'].max()
min_price = df['现价格'].min()

max_tax_price = df['新车含税价'].max()
min_tax_price = df['新车含税价'].min()
# 获取价格最高的行
max_price_row = df.loc[df['现价格'].idxmax()]
max_tax_price_row = df.loc[df['新车含税价'].idxmax()]

# 输出结果
print(f"现价格最高: {max_price}, 对应的行号: {df['现价格'].idxmax()}")
print(f"现价格最低: {min_price}")
print(f"新车含税价最高: {max_tax_price}, 对应的行号: {df['新车含税价'].idxmax()}")
print(f"新车含税价最低: {min_tax_price}")
# # 查看清理后的数据
# print(df_cleaned.info())
# 删除 "车辆名称" 列为空的行
df = df.dropna(subset=['车辆名称'])
# 查看清理后的数据
print(df.info())


# 定义提取母品牌和子品牌的函数
def extract_brands(vehicle_name):
    # 将车辆名称按照空格分割
    name_parts = vehicle_name.split()

    # 母品牌是第一个字段
    mother_brand = name_parts[0]

    # 子品牌是第二个字段（若存在）
    child_brand = name_parts[1] if len(name_parts) > 1 else ""

    return mother_brand, child_brand


# 应用函数到车辆名称列
df[['母品牌', '子品牌']] = df['车辆名称'].apply(lambda x: pd.Series(extract_brands(x)))

# 输出结果
print(df)

# 定义提取并转换里程的函数
# 定义提取并转换里程的函数
def extract_and_convert_mileage(mileage_str):
    # 处理带“万”的情况
    match_wan = re.search(r'(\d+(\.\d+)?)万', mileage_str)
    if match_wan:
        # 提取数字部分并将其转换为 float 类型，乘以10000
        mileage = float(match_wan.group(1)) * 10000
        return mileage

    # 处理没有“万”的情况，直接提取数字
    match_no_wan = re.search(r'(\d+(\.\d+)?)公里', mileage_str)
    if match_no_wan:
        # 提取数字部分并将其转换为 float 类型
        mileage = float(match_no_wan.group(1))
        return mileage

    return None

# 应用函数到表显里程列
df['表显里程'] = df['表显里程'].apply(extract_and_convert_mileage)

print(f"表显里程最大{df['表显里程'].max()}")
print(f"表显里程最小{df['表显里程'].min()}")

# 定义计算间隔月数的函数
def calculate_month_difference(first_license_date):
    try:
        # 将日期字符串转换为 datetime 对象
        license_date = datetime.strptime(first_license_date, "%Y-%m")
        # 获取当前日期
        current_date = datetime.now()
        # 计算年差和月差
        year_diff = current_date.year - license_date.year
        month_diff = current_date.month - license_date.month
        # 总的月差 = 年差 × 12 + 月差
        total_months = year_diff * 12 + month_diff
        return total_months
    except Exception as e:
        return None  # 如果格式不正确，返回 None

# 应用函数到首次上牌列
df['首次上牌'] = df['首次上牌'].apply(calculate_month_difference)
print(f"首次上牌月数最大{df['首次上牌'].max()}")
print(f"首次上牌月数最小{df['首次上牌'].min()}")

# 使用正则表达式提取数字
# 确保每个值都是字符串类型，并忽略 None 或 NaN 值
df['过户次数'] = df['过户次数'].apply(lambda x: int(re.search(r'\d+', str(x)).group()) if isinstance(x, (str, float)) and re.search(r'\d+', str(x)) else None)

# 最后确保列为 int 类型
df['过户次数'] = df['过户次数'].astype('Int64')


# 定义一个函数，将 '上市时间' 转换为距今的年数
def calculate_years(date_str):
    try:
        # 将 '上市时间' 转换为 datetime 对象
        date_obj = datetime.strptime(date_str, '%Y.%m')
        # 获取当前日期
        current_date = datetime.now()
        # 计算相差的年数
        years_diff = int(current_date.year - date_obj.year)
        return years_diff
    except Exception as e:
        return None

# 将 '上市时间' 列转换为距今的年数
df['基本参数.上市时间'] = df['基本参数.上市时间'].apply(calculate_years)
# 强制将 '距今时间' 列转换为整数类型
df['基本参数.上市时间'] = df['基本参数.上市时间'].astype('Int64')

# 使用正则表达式提取数字

# 使用正则表达式提取数字，确保值不是 None 或 NaN
df['车身结构.车门数(个)'] = df['车身结构.车门数(个)'].apply(
    lambda x: int(re.search(r'\d+', x).group()) if isinstance(x, str) and bool(re.search(r'\d+', x)) else None
)
df['车身结构.车门数(个)'] = df['车身结构.车门数(个)'].astype('Int64')


# 特征工程
# 要删除空值比例超过 20% 的列
# 计算每列空值比例
null_percentage = df.isnull().mean()

# 筛选出空值比例小于等于 20% 的列
columns_to_keep = null_percentage[null_percentage <= 0.2].index

# 删除空值比例大于 20% 的列
df = df[columns_to_keep]

# 输出结果
print(f"保留的列数: {len(columns_to_keep)}")
print("删除的列:")
print(null_percentage[null_percentage > 0.2].index)

# 查看所有保留的列名
print("保留的列名:")
print(df.columns.tolist())
pd.set_option('display.max_columns', None)
print(df.head())
# 假设 df 是处理后的 DataFrame
df.to_csv('dataClean.csv', index=False, encoding='utf-8')



