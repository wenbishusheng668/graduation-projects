import numpy as np
from pandas import Series, DataFrame
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    mean_absolute_percentage_error
)
from joblib import dump, load
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.svm import SVR

class DataAnalysis:
    def __init__(self):
        path = Path(__file__).parent.parent / 'data' / 'detail.csv'
        self.data = pd.read_csv(path)

    def data_analysis(self):
        info = self.data[['title',
                          'price',
                          'payment',
                          'rental',
                          'house_type',
                          'house_orientation',
                          'aero',
                          'diqu',
                          'addr',
                          'liangdian']]
        return info

    def price_area(self):
        info = self.data_analysis()[['price', 'house_type']].fillna(0).copy()
        info['house_type'] = info['house_type'].str.extract(r'(\d+)平').astype(int)
        info['price'] = info['price'].str.extract(r'(\d+)元/月').astype(int)
        info_ = info[info['price'] < 18000].copy()
        info__ = info_[info_['house_type'] < 200]
        plt.rcParams['font.sans-serif'] = ['SimHei']
        fig, ax = plt.subplots(figsize=(12, 7))  # 增加画布高度
        # 绘制散点图
        info__.plot(kind='scatter', x='house_type', y='price', ax=ax)
        # 优化坐标轴
        ax.yaxis.set_major_locator(ticker.MaxNLocator(20))  # 限制纵坐标刻度数量
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(
            lambda x, _: f'{x / 1000:.1f}K' if x >= 1000 else f'{x}￥'
        ))
        ax.set_title('价格_面积分布')
        ax.set_xlabel('面积')
        ax.set_ylabel('价格')
        ax.set_xticklabels([f'{int(x)}㎡' for x in ax.get_xticks()])
        self.save_image(plt=plt, name='价格_面积分布.png')
        return info__

    def price_aero(self):
        info = self.data_analysis()[['price', 'addr']]
        info['price'].fillna('面议')
        df = info['price'].value_counts().head(10)
        plt.rcParams['font.sans-serif'] = ['SimHei']
        df.plot(kind='bar', figsize=(10, 6))
        plt.title('Top 10 价格-地址分布')
        plt.xticks(rotation=45, ha='right')  # 旋转标签
        plt.tight_layout()
        self.save_image(plt=plt, name='Top10价格_地址分布.png')
        return df

    def predict_price(self):
        info =self.data_analysis()
        print(info)

    def save_image(self, name:str=None, plt=None):
        plt.savefig(name)

    def heat_map(self):
        global y
        info = self.data_analysis().copy()
        info['price'] = info['price'].str.extract(r'(\d+)元/月').astype(int)
        addr = info['addr'].str.split(',').str.get(0).value_counts().head(10).to_dict()
        price = []
        average_price = []
        address = []
        for add in addr:
            price.append(info[info['addr'].str.contains(add, regex=True)]['price'].to_list()[:10])
            average_price.append(int(info[info['addr'].str.contains(add, regex=True)]['price'].mean()))
            address.append(add)
        json_data = []
        for i, addr_ in enumerate(address):
            for j, pri in enumerate(price):
                json_data.append([i, j, price[i][j]])
        return json_data, list(addr.keys()), average_price

    def house_type(self):
        info = self.data_analysis()['house_type'].copy().str.split('卫', expand=True)[0].value_counts().to_dict()
        return info

    def comprehensive(self):
        info = self.data_analysis().copy()
        info['price'] = info['price'] = info['price'].str.extract(r'(\d+)元/月').astype(int)
        key = info['price'].value_counts().head(4).to_dict()
        result = {
            1000: [],
            1500: [],
            1200: [],
            1300: [],
        }
        name = ['年付', '押一付一', '押一付三', '精装修', '简单装修', '南中层', '南北低层', '配套齐全', '南北通透', '整租']
        for k in result.keys():
            res = info[info['price'] == k]
            c1 = res[res['payment']=='年付']['payment'].value_counts().to_list()[0]
            c2 = res[res['payment']=='押一付一']['payment'].value_counts().to_list()[0]
            c3 = res[res['payment']=='押一付三']['payment'].value_counts().to_list()[0]
            c4 = res[res['house_type'].str.contains('精装修', case=False, na=False)]['house_type'].value_counts().to_list()[0]
            c5 = res[res['house_type'].str.contains('简单装修', case=False, na=False)]['house_type'].value_counts().to_list()[0]
            c6 = res[res['house_orientation'].str.contains('南中层', case=False, na=False)]['house_orientation'].value_counts().to_list()[0]
            c7 = res[res['house_orientation'].str.contains('南北低层', case=False, na=False)]['house_orientation'].value_counts().to_list()[0]
            c8 = res[res['liangdian'].str.contains('配套齐全', case=False, na=False)]['liangdian'].value_counts().to_list()[0]
            c9 = res[res['liangdian'].str.contains('南北通透', case=False, na=False)]['liangdian'].value_counts().to_list()[0]
            c10 = res[res['rental'].str.contains('整租', case=False, na=False)]['rental'].value_counts().to_list()[0]
            result[k].append(c1)
            result[k].append(c2)
            result[k].append(c3*2)
            result[k].append(c4*10)
            result[k].append(c5*20)
            result[k].append(c6*10)
            result[k].append(c7*20)
            result[k].append(c8*10)
            result[k].append(c9*10)
            result[k].append(c10)
        return result, name

class Prediction:
    def __init__(self):
        path = Path(__file__).parent.parent / 'data' / 'detail.csv'
        self.data = pd.read_csv(path)

    def clean_data(self, data_=None):
        info = DataFrame()
        if data_ is not None:
            raw_data = data_.copy()
            info['payment'] = raw_data['payment'].fillna('未知')
            info['aero'] = raw_data['aero'].fillna('未知')
            info['price'] = raw_data['price'].str.extract(r'(\d+)元/月').astype(int)
            info['house_type'] = raw_data['house_type'].fillna(0)
            info['area'] = raw_data['house_type'].str.extract(r'(\d+)平').astype(int)
            info['addr'] = raw_data['addr'].str.split(',').str.get(0).fillna('未知')
            info['house_floor'] = raw_data['house_orientation'].str.extract(r'(\d+)层').fillna('未知')
            info['face'] = raw_data['house_orientation'].str.extract(r'(\w+)')
            info['decoration'] = raw_data['house_type'].str.split(r'\d+平').str[1].fillna('未知')
            info['house_size'] = raw_data['house_type'].str.split(r'\d+平').str[0].fillna('未知')
            info['dq'] = raw_data['diqu'].fillna('未知')
            clearn_data = info[['price', 'payment', 'addr', 'aero','area', 'house_floor','face', 'decoration', 'house_size','dq']]
            return clearn_data
        else:
            raw_data = self.data.copy()
            info['payment'] = raw_data['payment'].fillna('未知')
            info['aero'] = raw_data['aero'].fillna('未知')
            info['price'] = raw_data['price'].str.extract(r'(\d+)元/月').astype(int)
            info['house_type'] = raw_data['house_type'].fillna(0)
            info['area'] = raw_data['house_type'].str.extract(r'(\d+)平').astype(int)
            info['addr'] = raw_data['addr'].str.split(',').str.get(0).fillna('未知')
            info['house_floor'] = raw_data['house_orientation'].str.extract(r'(\d+)层').fillna('未知')
            info['face'] = raw_data['house_orientation'].str.extract(r'(\w+)')
            info['decoration'] = raw_data['house_type'].str.split(r'\d+平').str[1].fillna('未知')
            info['house_size'] = raw_data['house_type'].str.split(r'\d+平').str[0].fillna('未知')
            info['dq'] = raw_data['diqu'].fillna('未知')
            clearn_data = info[
                ['price', 'payment', 'addr', 'aero', 'area', 'house_floor', 'face', 'decoration', 'house_size', 'dq']]
            return clearn_data

    def processing(self, info=None):
        processing_data = self.clean_data(data_=info).copy()
        processing_data['payment'] = processing_data['payment'].replace('面议', np.nan)
        processing_data[['room', 'halls', 'bathrooms']] = processing_data['house_size'].str.extract(r'(\d+)室(\d+)厅(\d+)卫')
        processing_data['is_jingzhuangxiu'] = processing_data['decoration'].str.contains('精装修').astype(int)
        processing_data['is_jiandan'] = processing_data['decoration'].str.contains('简单装修').astype(int)
        processing_data['is_nan_m'] = processing_data['face'].str.contains('南中层').astype(int)
        processing_data['is_nan_l'] = processing_data['face'].str.contains('南北底层').astype(int)
        # print(processing_data['house_floor'])
        result = processing_data[['price',
                                  # 'payment',
                                  # 'addr',
                                  # 'aero',
                                  'area',
                                  'house_floor',
                                  # 'face',
                                  'is_jingzhuangxiu',
                                  'is_jiandan',
                                  'is_nan_m',
                                  'is_nan_l',
                                  'room',
                                  'halls',
                                  'bathrooms',
                                  # 'dq'
                                  ]]
        one_data = StandardScaler().fit_transform(result)
        return one_data, processing_data[['price']].dropna()

    def dataset_split(self):
        file_name = Path(__file__).parent.parent / 'data_analysis' / 'svr.joblib'
        result, price = self.processing()
        X_train, X_test, y_train, y_test = train_test_split(result, price, test_size=0.2, random_state=42)
        svr =SVR(
            kernel='rbf',
            epsilon=0.5,
            C=1000,
            gamma=1)
        svr_ = load(file_name)
        if svr_:
            predict_price = svr_.predict(X_test)
            real_price = y_test['price'].values
            return predict_price, real_price
        else:
            model = svr.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            print(y_test['price'].values)
            print(y_pred)
            metrics = {
                'MAE': mean_absolute_error(y_test, y_pred),
                'MSE': mean_squared_error(y_test, y_pred),
                'RMSE': np.sqrt(mean_squared_error(y_test, y_pred)),
                'R²': r2_score(y_test, y_pred),
                'MAPE': mean_absolute_percentage_error(y_test, y_pred)
            }
            print(metrics)
            dump(model, 'svr.joblib')

    def predict(self):
        model = load('svr.joblib')
        data = self.data.copy().sample(10)
        predict_data, price = self.processing(info=data)
        result = model.predict(predict_data)
        print(result, price['price'].values)

    def data_all(self):
        info = self.data.copy().fillna('').to_dict(orient='records')
        return info

if __name__ == '__main__':
    data = Prediction()
    data.data_all()