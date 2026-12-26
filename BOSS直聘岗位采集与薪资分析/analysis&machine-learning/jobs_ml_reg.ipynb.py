import pymongo
import pandas as pd
from pandas import Series
client = pymongo.MongoClient('localhost',27017)
db  = client['Graduation_project']
table = db['jobs_info']
data = pd.DataFrame(list(table.find()))
del data['_id']
del data['signal']

data.shape # 65059 rows × 8 columns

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

salary_list = []
for i in range(0,65059):
    avg_sal = average(data['职位薪资'][i])
    salary_list.append(avg_sal)

sal = Series(salary_list)

data.insert(8,'salary',sal)

#data

job_data = data[['城市','职位名称','工作经验','公司规模','学历要求','salary']]
job_data.head()

job_data.shape # 65059条数据

# %matplotlib inline
import matplotlib.pyplot as plt
job_data.hist(bins=50, figsize=(8,5))
# save_fig("attribute_histogram_plots")
plt.show()

jobs = job_data.drop_duplicates()
jobs.head()

jobs.shape # 61759条数据

jobs_copy = jobs.copy()

jobs_copy = jobs_copy[jobs_copy['salary']<27]

jobs_copy = jobs_copy[jobs_copy['salary']>6]
jobs_copy.head()

jobs_copy.shape

jobs_copy.describe()

# %matplotlib inline
import matplotlib.pyplot as plt
jobs_copy.hist(bins=50, figsize=(8,5))
plt.show()

jobs_copy['职位名称'].value_counts().head()

da_test = jobs_copy.astype(str)

temp_0 = da_test[
    da_test['职位名称'].str.contains('商业|数据分析|挖掘|分析|BI|BA|数据')
            ]

#data_analysis = jobs_result['职位名称']
temp = list(temp_0['职位名称']) # 将含有关键字的列表表示为test1
jobs_data = da_test[da_test['职位名称'].isin(temp)]

#jobs_data['职位名称'].value_counts()

jobs_data.shape

dt_test = jobs_data.astype(str)
y = dt_test[
    dt_test['职位名称'].str.contains('转行')
           ]

test1 = list(y['职位名称']) # 将含有关键字的列表表示为test1
test2 = list(dt_test['职位名称']) # 将全部表示为test2
ret = list(set(test2) ^ set(test1)) # 列表求差集的方法将含有关键字的行除去

jobs_data = dt_test[dt_test['职位名称'].isin(ret)]
jobs_data.head()

jobs_data_copy = jobs_data.copy()
jobs_data_copy['salary'] = pd.to_numeric(jobs_data_copy['salary'])
jobs_data_copy.info()

# %matplotlib inline
import matplotlib.pyplot as plt
jobs_data_copy.hist(bins=50, figsize=(8,5))
# save_fig("attribute_histogram_plots")
plt.show()

cities = jobs_data_copy['城市'].value_counts()[:150].index

temp_list = []
for item in jobs_data_copy['城市'].values:
    temp_list.append(item in cities)

#temp_list

#temp_list
jobs_data_copy = jobs_data_copy[temp_list]

jobs_data_copy.head()

#jobs_data_copy['城市'].value_counts()

experience_shift = {
    '1-3年': '1-3年',
    '3-5年': '3-5年',
    '5-10年': '5-10年',
    '应届生':'1年以内',
    '1年以下':'1年以内',
    '1年以内': '1年以内',
    '无经验': '1年以内',
    '经验不限': '经验不限',
    '不限': '经验不限'
}

scale_shift = {
    '100-499人':'100-499人',
    '0-20人':'0-20人',
    '20人以下':'0-20人',
    '20-99人':'20-99人',
    '100-499人':'100-499人',
    '500-999人':'500-999人',
    '1000-9999人':'1000-9999人',
    '10000人以上':'10000人以上',
    '':'100-499人'
}

degree_shift = {
    '中专/中技': '中专',
    '中技': '中专',
    '中专': '中专',
    '高中': '高中',
    '大专': '大专',
    '本科': '本科',
    '硕士': '硕士',
    '博士': '博士',
    '不限': '学历不限',
    '学历不限': '学历不限'
}

jobs_data_copy['工作经验'] = jobs_data_copy['工作经验'].map(experience_shift)
jobs_data_copy['公司规模'] = jobs_data_copy['公司规模'].map(scale_shift)
jobs_data_copy['学历要求'] = jobs_data_copy['学历要求'].map(degree_shift)

jobs_data_copy['工作经验'].value_counts()

jobs_data_copy['公司规模'].value_counts()

jobs_data_copy['学历要求'].value_counts()

from sklearn.model_selection import train_test_split

train_set, test_set = train_test_split(jobs_data_copy, test_size=0.2, random_state=42)

datas_train = train_set.copy()
datas_test = test_set.copy()

datas_train.head()

cata_train = datas_train[['城市','公司规模','学历要求','工作经验']] # 训练集
cata_test = datas_test[['城市','公司规模','学历要求','工作经验']] # 测试集
cata_train.head()

from sklearn.preprocessing import OneHotEncoder

cat_encoder = OneHotEncoder(sparse=False)

job_cata_train = cat_encoder.fit_transform(cata_train)
job_cata_test = cat_encoder.fit_transform(cata_test)

cat_encoder.categories_

cat_encoder.categories_[0] 

import numpy as np

def func_params(templist):
    temp = []
    city,scale,degree,exp = templist
    citypara = cat_encoder.categories_[0] == '{city}'.format(city=city)
    scalepara = cat_encoder.categories_[1] == '{scale}'.format(scale=scale)
    degreepara = cat_encoder.categories_[2] == '{degree}'.format(degree=degree)
    exppara = cat_encoder.categories_[3] == '{exp}'.format(exp=exp)
    # citypara
    for item in citypara:
        #print(item)
        if item == False:
            item = float(0)
            temp.append(item)
        else:
            item = float(1)
            temp.append(item)
    for item in scalepara:
        if item == False:
            item = float(0)
            temp.append(item)
        else:
            item = float(1)
            temp.append(item)
    for item in scalepara:
        if item == False:
            item = float(0)
            temp.append(item)
        else:
            item = float(1)
            temp.append(item)
    for item in scalepara:
        if item == False:
            item = float(0)
            temp.append(item)
        else:
            item = float(1)
            temp.append(item)
    temp = np.array(temp, dtype = float).reshape(1, -1)
    return temp

paramlist = func_params(['上海','1000-9999人','硕士','1-3年'])
#paramlist

cat_encoder.categories_[1]

#cat_encoder.categories_[3]

# 训练集
x_train = job_cata_train
y_train = datas_train['salary'].values.reshape(-1, 1)
#y_train

#x_train[0]

x_train.shape

y_train.shape

# 测试集
x_test = job_cata_test
y_test = datas_test['salary'].values.reshape(-1, 1)

x_test.shape

y_test.shape

from sklearn.tree import DecisionTreeRegressor

tree_reg = DecisionTreeRegressor(random_state=42)
tree_reg.fit(x_train, y_train)

y_pred_tree = tree_reg.predict(x_train)
y_pred_tree[:10].reshape(10, 1)

#datas_train.head(10)

y_train[:10]

from sklearn.metrics import mean_squared_error
import numpy as np

tree_mse = mean_squared_error(y_train, y_pred_tree)
tree_rmse = np.sqrt(tree_mse)
tree_rmse

from sklearn.metrics import mean_squared_error
import numpy as np

y_pred_tree_test = tree_reg.predict(x_test)

tree_mse = mean_squared_error(y_test, y_pred_tree_test)
tree_rmse = np.sqrt(tree_mse)
tree_rmse

from sklearn.model_selection import cross_val_score

scores = cross_val_score(tree_reg, x_train, y_train,
                         scoring="neg_mean_squared_error", cv=10)
tree_rmse_scores = np.sqrt(-scores)

def display_scores(scores):
    print("Scores:", scores)
    print("Mean:", scores.mean())
    print("Standard deviation:", scores.std())

display_scores(tree_rmse_scores)

from sklearn.ensemble import RandomForestRegressor

forest_reg = RandomForestRegressor(random_state=42)
forest_reg.fit(x_train, y_train)

y_pred_rf = forest_reg.predict(x_train)
forest_mse = mean_squared_error(y_train, y_pred_rf)
forest_rmse = np.sqrt(forest_mse)
forest_rmse

y_pred_rf_test = forest_reg.predict(x_test)
forest_mse = mean_squared_error(y_test, y_pred_rf_test)
forest_rmse = np.sqrt(forest_mse)
forest_rmse

#datas_test.head(10)

y_pred_rf[:10].reshape(10, 1)

#forest_reg.feature_importances_
labellist = []

for item in cat_encoder.categories_[0]:
    labellist.append(item)
    
for item in cat_encoder.categories_[1]:
    labellist.append(item)
    
for item in cat_encoder.categories_[2]:
    labellist.append(item)
#labellist
sorted(zip(forest_reg.feature_importances_,labellist), reverse=True)[:20]

from pandas import DataFrame
# 转换成 DataFrame格式
sorted(zip(forest_reg.feature_importances_,labellist), reverse=True)[:20][0]
list1 = []
list2 = []
for item in sorted(zip(forest_reg.feature_importances_,labellist), reverse=True)[:20]:
    list1.append(item[1])
    list2.append(item[0])
df_importance = DataFrame(list2,index=list1,columns=['重要性'])
df_importance

#datas_train[datas_train['学历要求'] == '大专'].head()

cat_encoder.categories_ #可选预测变量

#paramlist = func_params(['上海','1000-9999人','硕士','1-3年'])
Y_pred_dt = tree_reg.predict(paramlist)
Y_pred_dt

paramlist2 = func_params(['北京','500-999人','本科','1-3年'])
tree_reg.predict(paramlist2)

paramlist3 = func_params(['深圳','100-499人','硕士','1年以内'])
tree_reg.predict(paramlist3)

paramlist4 = func_params(['上海','1000-9999人','硕士','1年以内'])
tree_reg.predict(paramlist4)

