import pandas as pd
from sqlalchemy import create_engine
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression

conn = create_engine('mysql+pymysql://root:root@127.0.0.1:3306/goodsdata?charset=utf8')

transfer1 = LabelEncoder()
transfer2 = LabelEncoder()
transfer3 = LabelEncoder()

def getData():
    df = pd.read_sql('select * from products',con=conn,index_col='id')
    products = df[['type','price','buy_len','address','isFreeDelivery']]
    products['type'] = transfer1.fit_transform(products['type'].values)
    products['price'] = products['price'].astype('float')
    products['address'] = transfer2.fit_transform(products['address'].values)
    products['isFreeDelivery'] = transfer3.fit_transform(products['isFreeDelivery'].values)
    products['buy_len'] = products['buy_len'].astype('int')
    return products

def model_train(data):
    x_train,x_test,y_train,y_test = train_test_split(data[['type','price','address','isFreeDelivery']],data['buy_len'],test_size=0.25,
random_state=1)
    linear2 = LinearRegression()
    linear2.fit(x_train,y_train)

    return linear2

def pred(model,*args):
    type = transfer1.transform([args[0]])
    address = transfer2.transform([args[2]])
    isFreeDelivery = transfer3.transform([args[3]])
    pred = model.predict([
        [type,args[1],address,isFreeDelivery]
    ])
    return round(pred[0][0],1)

if __name__ == '__main__':
    trainData = getData()
    model = model_train(trainData)
    pred(model,'日用品',10,'湖南','不包邮')
    # print(model)