from datetime import datetime

import numpy as np
import pandas as pd
import re
# 1. 读取数据
file_path = "dataClean.csv"  # 替换为你的文件路径
df = pd.read_csv(file_path,dtype=str)

# 2. 检查数据基本信息
print(df.head())  # 查看前几行数据
print(df.info())  # 查看列类型、空值等信息

# 查看所有保留的列名
print("保留的列名:")
print(df.columns.tolist())
pd.set_option('display.max_columns', None)
print(df.head())
# 删除 '车身颜色' 为 '-' 的行


# 特征工程 删去不重要的列
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
# 删除汽车号重复的行，只保留第一个出现的汽车号
df = df.drop_duplicates(subset='汽车号', keep='first')
# 2. 检查数据基本信息
print(df.head())  # 查看前几行数据
print(df.info())  # 查看列类型、空值等信息
# 删除不重要的列
df = df.drop(['车身结构.油箱容积(L)','车身结构.座位数(个)','车身结构.车门数(个)','座椅配置.后排座椅放倒方式','玻璃/后视镜.后视镜电动调节','玻璃/后视镜.遮阳板化妆镜','发动机.供油方式','发动机.燃油标号','发动机.配气机构','发动机.每缸气门数(个)','发动机.气缸数(个)','子品牌','汽车号', '车辆名称','排放标准','能源类型','车源编号','变速箱.变速箱','变速箱.挡位个数','发动机.气缸排列形式','发动机.缸盖材料'
                 ,'发动机.缸体材料','基本参数.能源形式','基本参数.发动机','基本参数.变速箱','基本参数.工信部综合油耗(L/100km)','基本参数.车身形式',
              '基本参数.整车质保(生产厂商)','底盘转向.驻车制动类型','底盘转向.前轮胎规格','底盘转向.后轮胎规格','底盘转向.备胎规格',
              '安全配置.驾驶座安全气囊','安全配置.副驾驶安全气囊','安全配置.安全带未系提示','安全配置.制动力分配(EBD/CBC等)','安全配置.刹车辅助(EBA/BAS/BA等)'
                 ,'安全配置.牵引力控制(ASR/TCS/TRC等)','安全配置.车身稳定控制(ESC/ESP/DSC等)','外部配置.铝合金轮圈','外部配置.车内中控锁','外部配置.遥控钥匙'
                 ,'内部配置.方向盘调节','多媒体配置.扬声器数量','灯光配置.近光灯','灯光配置.远光灯','灯光配置.大灯高度可调','多媒体配置.外接音源接口'], axis=1)

# # 计算每个母品牌对应的子品牌的众数
# mode_values = df.groupby('母品牌')['子品牌'].apply(lambda x: x.mode()[0])
#
# # 然后，用众数填充子品牌列中的空值
# df['子品牌'] = df.apply(
#     lambda row: mode_values[row['母品牌']] if pd.isnull(row['子品牌']) else row['子品牌'],
#     axis=1
# )
# 计算每个母品牌对应车身颜色的众数
mode_colors = df.groupby('母品牌')['车身颜色'].apply(lambda x: x.mode()[0])

# 创建一个函数，根据母品牌填充车身颜色
def fill_color_by_mother_brand(row):
    if pd.isna(row['车身颜色']):
        return mode_colors.get(row['母品牌'], row['车身颜色'])  # 使用母品牌的众数填充
    else:
        return row['车身颜色']

# 应用这个函数填充车身颜色
df['车身颜色'] = df.apply(fill_color_by_mother_brand, axis=1)

df = df[df['车身颜色'] != '-']
# 删除 '车身颜色' 列中存在空值的行
df = df.dropna(subset=['发动机.排量(L)'])
# 计算每个首次上牌时间对应的平均表显里程
df['表显里程'] = pd.to_numeric(df['表显里程'], errors='coerce')
avg_mileage = df.groupby('首次上牌')['表显里程'].mean()

# 创建一个函数，根据首次上牌时间填充表显里程
def fill_mileage_by_registration_date(row):
    if pd.isna(row['表显里程']):
        # 使用首次上牌时间的平均表显里程填充空值
        return avg_mileage.get(row['首次上牌'], row['表显里程'])  # 如果该时间没有对应的平均值，保留原值
    else:
        return row['表显里程']

# 应用这个函数填充表显里程
df['表显里程'] = df.apply(fill_mileage_by_registration_date, axis=1)


# 计算每个品牌对应的级别众数，确保访问的是有效的众数
mode_level = df.groupby('母品牌')['级别'].apply(lambda x: x.mode().iloc[0] if not x.mode().empty else None)

# 填充级别空值
def fill_level_by_brand(row):
    if pd.isna(row['级别']):
        # 使用品牌的众数填充空值
        return mode_level.get(row['母品牌'], row['级别'])  # 如果该品牌没有众数，保留原值
    else:
        return row['级别']

# 应用函数填充级别
df['级别'] = df.apply(fill_level_by_brand, axis=1)

# 获取 '级别' 列的类别分布
level_counts = df['级别'].value_counts()

# 使用按频率随机选择填充空值
df['级别'] = df['级别'].apply(lambda x: np.random.choice(level_counts.index, p=level_counts.values / level_counts.sum()) if pd.isna(x) else x)

# 获取 '驱动方式' 列的类别分布
type = df['驱动方式'].value_counts()

# 使用按频率随机选择填充空值
df['驱动方式'] = df['驱动方式'].apply(lambda x: np.random.choice(type.index, p=type.values /type.sum()) if pd.isna(x) else x)
# 频率填充
listFrin = ['变速箱.变速箱类型','变速箱.变速器描述',"发动机.进气形式"]
# 获取 '变速箱.变速箱类型' 列的类别分布
for i in listFrin:
    type = df[i].value_counts()

    # 使用按频率随机选择填充空值
    df[i] = df[i].apply(lambda x: np.random.choice(type.index, p=type.values /type.sum()) if pd.isna(x) else x)


def fill_columns_based_on_power(df, columns_to_fill):
    # 确保所有相关列都转为数值类型，无法转换的值会被转为NaN
    df['发动机.最大功率(kW)'] = pd.to_numeric(df['发动机.最大功率(kW)'], errors='coerce')

    # 计算全局均值，用于填充所有组内全为空值的情况
    global_mean = df['发动机.最大功率(kW)'].mean()

    # 遍历要填充的列
    for column in columns_to_fill:
        # 转换为数值类型
        df[column] = pd.to_numeric(df[column], errors='coerce')

        # 根据发动机.最大功率(kW)的均值填充指定的列
        df[column] = df.groupby('发动机.最大功率(kW)')[column].transform(
            lambda x: x.fillna(x.mean() if x.notna().any() else global_mean)
        )

    return df


# 列名列表
columns_to_fill = ['发动机.最大功率转速(rpm)','发动机.最大扭矩(N·m)', '发动机.最大扭矩转速(rpm)', '发动机.NEDC综合油耗(L)']

# 调用函数
df = fill_columns_based_on_power(df, columns_to_fill)


def fill_with_mean(df, columns_to_fill):
    # 遍历要填充的列
    for column in columns_to_fill:
        # 确保列的数值类型，无法转换的会变为 NaN
        df[column] = pd.to_numeric(df[column], errors='coerce')

        # 使用均值填充空值
        mean_value = df[column].mean()
        df[column] = df[column].fillna(mean_value)

    return df


# 要填充的列名
columns_to_fill = ['车身结构.轴距(mm)', '车身结构.宽度(mm)', '车身结构.整备质量(kg)']

# 调用填充函数
df = fill_with_mean(df, columns_to_fill)


def random_fill(df, columns_to_fill):
    # 遍历要填充的列
    for column in columns_to_fill:
        # 获取非空值的唯一值
        non_null_values = df[column].dropna().unique()

        # 使用随机选择填充空值
        df[column] = df[column].apply(lambda x: np.random.choice(non_null_values) if pd.isna(x) else x)

    return df


# 要填充的列名
columns_to_fill = ['底盘转向.前悬架类型', '底盘转向.后悬架类型', '底盘转向.后制动器类型',
                   '底盘转向.转向助力类型', '底盘转向.车体结构']

# 调用随机填充函数
df = random_fill(df, columns_to_fill)


def fill_na_with_no(df, columns_to_fill):
    # 遍历要填充的列
    for column in columns_to_fill:
        # 填充空值为 '无'
        df[column] = df[column].fillna('无')

    return df


# 要填充空值的列名
columns_to_fill = [
    '辅助操控配置.倒车雷达', '辅助操控配置.上坡辅助', '内部配置.多功能方向盘',
    '内部配置.行车电脑显示屏', '座椅配置.座椅材质', '空调/冰箱.空调控制方式',
    '外部配置.发动机电子防盗', '座椅配置.主座椅高低调节'
]

# 调用函数填充空值为 '无'
df = fill_na_with_no(df, columns_to_fill)

def convert_to_numeric(df, columns):
    for column in columns:
        # 将无法转换的值替换为 NaN
        df[column] = pd.to_numeric(df[column], errors='coerce')
    return df
def fill_with_group_mean(df, group_columns, fill_columns):
    # 对每个列进行填充
    for column in fill_columns:
        # 根据母品牌和车身颜色计算均值并填充
        df[column] = df.groupby(group_columns)[column].transform(lambda x: x.fillna(x.mean()))

    return df


# 要根据 '母品牌' 和 '车身颜色' 分组的列
group_columns = ['母品牌', '车身颜色']

# 要填充的列
fill_columns = [ '基本参数.上市时间']

df = convert_to_numeric(df, fill_columns)

# 再次调用填充函数
df = fill_with_group_mean(df, group_columns, fill_columns)
# 删除 '新车含税价' 列中的空值
df = df.dropna(subset=['新车含税价',"过户次数","过户次数","基本参数.上市时间"])

print(df.head())  # 查看前几行数据
print(df.info())  # 查看列类型、空值等信息
# 查看所有保留的列名
print("保留的列名:")
print(df.columns.tolist())
pd.set_option('display.max_columns', None)
print(df.head())
# 强制将 '新车含税价' 和 '现价格' 转换为数值型，并处理无法转换的值
df['新车含税价'] = pd.to_numeric(df['新车含税价'], errors='coerce')
df['现价格'] = pd.to_numeric(df['现价格'], errors='coerce')

# 计算掉价比率
df['掉价比率'] = (df['新车含税价'] - df['现价格']) / df['新车含税价']

# 查看掉价比率的描述性统计信息
print(df['掉价比率'].describe())
# # 首先，计算每个子品牌对应车身颜色的众数
# mode_values = df.groupby('子品牌')['车身颜色'].apply(lambda x: x.mode()[0])
#
# # 然后，用众数填充车身颜色列中的空值
# df['车身颜色'] = df.apply(
#     lambda row: mode_values[row['子品牌']] if pd.isnull(row['车身颜色']) else row['车身颜色'],
#     axis=1
# )
color_counts = df['车身颜色'].value_counts()

# 输出车身颜色类型及其出现频率
print(color_counts)
print(df['驱动方式'].value_counts())
print(df['变速箱.变速箱类型'].value_counts())
print(df['变速箱.变速器描述'].value_counts())
# print(df['母品牌'].value_counts())
# # 绘制条形图
# plt.figure(figsize=(10, 6))
# sns.barplot(x=df['母品牌'].value_counts().index, y=df['母品牌'].value_counts().values, palette='viridis')
#
# # 添加标题和标签
# plt.title('品牌频率图', fontsize=16)
# plt.xlabel('品牌', fontsize=12)
# plt.ylabel('频率', fontsize=12)
# plt.xticks(rotation=90)  # 如果品牌名称较长，可以旋转X轴标签
# plt.show()
# # 假设 df 是你的 DataFrame，其中 '母品牌' 是母品牌列
# # 计算每个母品牌的频率
# mother_brand_counts = df['母品牌'].value_counts()
#
# # 计算删除的母品牌数量不超过总母品牌数的 90%
# total_mother_brands = len(mother_brand_counts)
# max_delete_mother_brands = int(total_mother_brands * 0.2)
#
# # 获取要删除的母品牌：从频率最低的开始，删除不超过 90% 的母品牌
# brands_to_delete = mother_brand_counts.nsmallest(max_delete_mother_brands).index
#
# # 删除频率较低的母品牌
# df = df[~df['母品牌'].isin(brands_to_delete)]
#
#
# print(df['母品牌'].value_counts())
# # 绘制条形图
# plt.figure(figsize=(10, 6))
# sns.barplot(x=df['母品牌'].value_counts().index, y=df['母品牌'].value_counts().values, palette='viridis')
#
# # 添加标题和标签
# plt.title('品牌频率图', fontsize=16)
# plt.xlabel('品牌', fontsize=12)
# plt.ylabel('频率', fontsize=12)
# plt.xticks(rotation=90)  # 如果品牌名称较长，可以旋转X轴标签
# plt.show()
 # 计算相关性矩阵
# correlation_matrix = df.corr()
#
# # 设置图形的大小
# plt.figure(figsize=(12, 10))
#
# # 绘制相关性热图
# sns.heatmap(correlation_matrix, vmax=0.9, linewidths=0.05, cmap="RdGy", annot=True)
#
# # 显示图形
# plt.show()

# 将生产方式转换为类别类型（如果需要）
df['基本参数.生产方式'] = df['基本参数.生产方式'].astype('category')

# 计算按生产方式分组的掉价比率统计信息
grouped_depreciation = df.groupby('基本参数.生产方式')['掉价比率'].describe()

# 输出结果
print(grouped_depreciation)
import seaborn as sns
import matplotlib.pyplot as plt

# 创建箱型图查看生产方式与掉价率的关系
plt.figure(figsize=(10, 6))
sns.boxplot(x='基本参数.生产方式', y='掉价比率', data=df)
plt.title('掉价比率与生产方式的关系')
plt.show()
# 输出处理后的数据
df.to_csv('FT.csv', index=False)

