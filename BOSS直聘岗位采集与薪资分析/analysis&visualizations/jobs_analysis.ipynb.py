import pymongo
import pandas as pd
from pandas import Series
client = pymongo.MongoClient('localhost',27017)
db  = client['Graduation_project']
table = db['jobs_info']
data = pd.DataFrame(list(table.find()))
del data['_id']
del data['signal']

data.head() # 61759 rows × 8 columns

data['职位薪资'].head()[0]

import re
# 均值函数
def average(job_salary):
    # 取薪资均值----------------
    pattern = re.compile('\d+')
    salary = job_salary
    try:
        res = re.findall(pattern, salary)
        avg_salary = 0
        sum = 0
        for i in res:
            a = int(i)
            sum = sum + a
            avg_salary = sum / 2
    except Exception:
        avg_salary = 0
    # 函数返回值
    return avg_salary

average(data['职位薪资'].head()[0])

salary_list = []
for i in range(0,61759):
    avg_sal = average(data['职位薪资'][i])
    salary_list.append(avg_sal)

sal = Series(salary_list)
sal.head()

data.insert(8,'salary',sal)
data.head()

job_data = data[['省','城市','职位名称','salary','公司名称','公司规模','学历要求']]
job_data.head()

job_data.shape # 61759条数据

jobs = job_data.drop_duplicates()
jobs.head()

jobs.shape # 去重后共有57052条数据

jobs.info()

jobs['公司规模'].value_counts()
#jobs['salary'].value_counts().head()

jobs['学历要求'].value_counts()

jobs['salary'].describe()

# %matplotlib inline
import matplotlib.pyplot as plt
jobs.hist(bins=50, figsize=(8,5))
# save_fig("attribute_histogram_plots")
plt.show()

jobs = jobs[jobs['salary']<60]
jobs.head()

jobs = jobs[jobs['salary']>4]
jobs.head()

jobs.shape

jobs.describe()

# %matplotlib inline
import matplotlib.pyplot as plt
jobs.hist(bins=50, figsize=(8,5))
# save_fig("attribute_histogram_plots")
plt.show()

jobs['职位名称'].value_counts().head()

dt_test = jobs.astype(str)
y = dt_test[
    dt_test['职位名称'].str.contains('外贸专员|客服经理|商家运营|质检（食品化验员）|其他技术职位|质量检验员|网店运营专员|包培训健身教练|跟单销售员|娱乐内容编辑|交付主管')
           ]

test1 = list(y['职位名称']) # 将含有关键字的列表表示为test1
test2 = list(dt_test['职位名称']) # 将全部表示为test2
ret = list(set(test2) ^ set(test1)) # 列表求差集的方法将含有关键字的行除去

result = dt_test[dt_test['职位名称'].isin(ret)]
result.head()

#result['salary']
result.info()

import numpy as np
jobs_result = result.copy()
jobs_result['salary'] = pd.to_numeric(jobs_result['salary'])
jobs_result.info()

grouped_provence = jobs_result['salary'].groupby(jobs_result['省'])
grouped_provence

grouped_provence.mean().sort_values(ascending=False).round(2).head()

#grouped_provence.mean().values

from pyecharts import Bar
x_prov = grouped_provence.mean().sort_values(ascending=False).index
y_prov = grouped_provence.mean().sort_values(ascending=False).round(1).values
bar = Bar("各省数据分析师月均薪资",width=1000, height=600)
bar.add("各省数据分析师月均薪资", x_prov, y_prov,mark_point=["max","min"],mark_line=["average"],is_label_show=True,is_more_utils=True
        ,xaxis_interval=0, xaxis_rotate=30, yaxis_min=4,yaxis_rotate=30)

from pyecharts import Map

map = Map("全国数据分析师薪资", width=1200, height=600)
map.add("", x_prov, y_prov, maptype='china',is_label_show=True,is_visualmap=True,visual_range=[5, 20],is_map_symbol_show=False,
    visual_text_color="#000")

map

grouped_city = jobs_result['salary'].groupby(jobs_result['城市'])
grouped_city.mean().sort_values(ascending=False).round(2).head()

jobs_js = jobs_result[jobs_result['省']=='江苏']

grouped_js = jobs_js['salary'].groupby(jobs_js['城市'])
grouped_js.mean().sort_values(ascending=False).round(2).head()

x_js = ['连云港市','南京市','扬州市','徐州市','淮安市','泰州市','宿迁市','镇江市','南通市','盐城市','常州市','苏州市','无锡市']
y_js = grouped_js.mean().sort_values(ascending=False).values.round(2)

from pyecharts import Map

map = Map("江苏数据分析师薪资", width=1200, height=600)
map.add(
    "", x_js, y_js, maptype="江苏", is_visualmap=True, visual_text_color="#000",visual_range=[7, 11],
    is_map_symbol_show=False,is_label_show=True
)
map

grouped_degree = jobs_result['salary'].groupby(jobs_result['学历要求'])
grouped_degree.mean().sort_values(ascending=False).round(2).head()

x_degree = grouped_degree.mean().sort_values(ascending=False).index
y_degree = grouped_degree.mean().sort_values(ascending=False).round(1).values
bar = Bar("不同学历数据分析师月均薪资",width=1000, height=600)
bar.add("月均薪资", x_degree, y_degree,mark_point=["max","min"],mark_line=["average"],is_label_show=True,is_more_utils=True
        ,xaxis_interval=0, xaxis_rotate=30, yaxis_min=0,yaxis_rotate=30)

grouped_scale = jobs_result['salary'].groupby(jobs_result['公司规模'])
grouped_scale.mean().sort_values(ascending=False).round(2).head()

x_scale = grouped_scale.mean().sort_values(ascending=False).index
y_scale = grouped_scale.mean().sort_values(ascending=False).round(1).values
bar = Bar("不同规模企业中数据分析师月均薪资",width=700, height=500)
bar.add("月均薪资", x_scale, y_scale,mark_point=["max","min"],mark_line=["average"],is_label_show=True,is_more_utils=True
        ,xaxis_interval=0, xaxis_rotate=30, yaxis_min=5,yaxis_rotate=30)