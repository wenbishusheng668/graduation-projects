# -*- coding: utf-8 -*-


import pandas as pd
from sqlalchemy import create_engine

path1 = "data/data4.csv"
data = pd.read_csv(path1,encoding="utf8")
# MySQL 数据库连接信息
username = ''
password = ''
host = '8.133.250.170'
database_name = '2025'

# 创建 MySQL 数据库引擎
engine = create_engine(f'mysql+mysqlconnector://{username}:{password}@{host}/{database_name}', echo=True)

# 将数据存入数据库中的表中   hfp，comment
data.to_sql('chuzuche4', con=engine, if_exists='replace',chunksize=100, index=False)

# 关闭数据库连接
engine.dispose()
