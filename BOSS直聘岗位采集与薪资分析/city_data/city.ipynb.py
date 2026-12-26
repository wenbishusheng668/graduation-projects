import pymongo
import pandas as pd
client = pymongo.MongoClient('localhost',27017)
db  = client['Graduation_project']
table = db['city']
city = pd.DataFrame(list(table.find()))
del city['_id']

city.head()

city.to_csv('city.csv')

import pandas as pd

city = pd.read_csv('city.csv')
data = city[['code', '省', '市']]
data.head()

city = data.values

city

city[1][2]

# 连接到MongoDB
MONGO_URL = 'localhost'
MONGO_DB = 'Graduation_project'
MONGO_COLLECTION = 'jobs_info'
client = pymongo.MongoClient(MONGO_URL, port=27017)
db = client[MONGO_DB]


# 检查是否已爬过
check = pd.DataFrame(list(db[MONGO_COLLECTION].find()))
check_list = check[['signal']]
grouped = check_list.groupby(check['signal'])

'1' in grouped.size().index