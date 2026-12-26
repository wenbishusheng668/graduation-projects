import base64
import io
import os
import shutil
import uuid
from datetime import datetime

import joblib
import mysql.connector
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt

from pyecharts import options as opts
from pyecharts.charts import Line, Bar, Pie, WordCloud
from pyecharts.globals import ThemeType
from flask import Flask, request, render_template, redirect, url_for




app = Flask(__name__)

###################################################################

##############################  基本信息  #############################

host1 = '8.133.250.170'
dbusername = ''

dbpassword1 = '765350322'
database1 = '2025'
port1 = 3306


admin_menu = [
    {'title': '首 页', 'url': '/toindex'},
    {'title': '权 限 管 理', 'sub_items': [
        {'title': '修 改 密 码', 'url': '/topredict'},
        {'title': '角 色 管 理', 'url': '/torole'}
    ]},

    {'title': '用 户 管 理', 'sub_items': [
        {'title': '用 户 列 表', 'url': '/toyhliebiao'},
        {'title': '用 户 添 加', 'url': '/adduser'}
    ]},
    {'title': '数 据 展 示', 'url': '/totable'},

    {'title': '数 据 分 析', 'url': '/toanlaze'},


    {'title': '票 价 预 测', 'url': '/anlaze'},


    # 更多菜单项...
]

user_menu = [
    {'title': '首 页', 'url': '/toindex'},
    {'title': '数 据 展 示', 'url': '/totable'},

    {'title': '数 据 分 析', 'url': '/toanlaze'},

    {'title': '票 价 预 测', 'url': '/anlaze'},


]

menu = []

appname = "基于数据挖掘的出租车票价数据分析及可视化"


##################################################################


###################           《用户管理》         #################
def query_user(usercanshu, password):
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )
    cur = conn.cursor()
    cur.execute('SELECT * FROM uuser WHERE name = %s and password = %s', [usercanshu, password])
    user = cur.fetchone()
    conn.close()
    return user


@app.route('/adduser', methods=['GET', 'POST'])
def adduser():
    if request.method == 'POST':
        name = request.form['name']
        passw = request.form['password']
        roleget = request.form['role']
        conn = mysql.connector.connect(
            host=host1,
            user=dbusername,
            password=dbpassword1,
            database=database1,
        port=port1
        )
        c = conn.cursor()
        c.execute("INSERT INTO uuser (name, password,role) VALUES (%s, %s,%s)", [name, passw, roleget])

        conn.commit()
        conn.close()
        return '添加成功'
    else:

        return render_template('adduser.html', menu_items=menu)

# -*- coding:utf-8 -*-
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']  # 设置中文字体为微软雅黑
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

# 读取数据
data = pd.read_csv('data/data4.csv', encoding='utf8').head(10)

# 特征列
features = ['乘客数量', '乘车距离', '城市等级', '季节', '性质']

# 处理时间列
data['上车时间'] = pd.to_datetime(data['上车时间'], format='%H:%M')
data['上车时间'] = data['上车时间'].dt.hour * 60 + data['上车时间'].dt.minute
features.append('上车时间')
target = '票价'

# 标签编码
label_encoderc = LabelEncoder()
label_encoderj = LabelEncoder()
label_encoder = LabelEncoder()

data['城市等级'] = label_encoderc.fit_transform(data['城市等级'])
data['季节'] = label_encoderj.fit_transform(data['季节'])
data['性质'] = label_encoder.fit_transform(data['性质'])

# 保存标签编码器
joblib.dump(label_encoderc, 'label_encoderc.pkl')
joblib.dump(label_encoderj, 'label_encoderj.pkl')
joblib.dump(label_encoder, 'label_encoder.pkl')

# 划分特征和目标
X = data[features]
y = data[target]

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 初始化模型
lr_model = LinearRegression()
rf_model = RandomForestRegressor(random_state=42)
dt_model = DecisionTreeRegressor(random_state=42)
svm_model = SVR()

# 设置网格搜索参数
param_grid_ridge = {
    'alpha': [0.1, 1, 10, 100]  # 正则化参数
}

param_grid_rf = {
    'n_estimators': [50, 100, 200],
    'max_depth': [None, 10, 20, 30],
    'min_samples_split': [2, 5, 10],
    'min_samples_leaf': [1, 2, 4]
}

param_grid_svr = {
    'C': [0.1, 1, 10],
    'kernel': ['linear', 'poly', 'rbf'],
    'gamma': ['scale', 'auto']
}

param_grid_dt = {
    'max_depth': [None, 10, 20],
    'min_samples_split': [2, 5, 10],
    'min_samples_leaf': [1, 2, 4]
}

# 使用网格搜索
grid_search_rf = GridSearchCV(rf_model, param_grid_rf, cv=3, scoring='neg_mean_squared_error', n_jobs=-1)
grid_search_svr = GridSearchCV(svm_model, param_grid_svr, cv=3, scoring='neg_mean_squared_error', n_jobs=-1)
grid_search_dt = GridSearchCV(dt_model, param_grid_dt, cv=3, scoring='neg_mean_squared_error', n_jobs=-1)

# 训练模型并选择最佳模型
grid_search_rf.fit(X_train, y_train)
grid_search_svr.fit(X_train, y_train)
grid_search_dt.fit(X_train, y_train)


# 训练最优模型
rf_model_best = grid_search_rf.best_estimator_
svm_model_best = grid_search_svr.best_estimator_
dt_model_best = grid_search_dt.best_estimator_
log_reg_model = LinearRegression()
log_reg_model.fit(X_train, y_train)  # 线性回归模型训练



@app.route('/anlaze', methods=['GET', 'POST'])
def anlaze():

    if request.method == 'POST':
        passenger_count = int(request.form['passenger_count'])
        ride_distance = float(request.form['ride_distance'])
        city_level = request.form['city_level']
        season = request.form['season']
        nature = request.form['nature']
        ride_time = int(request.form['ride_time'])

        # 标签编码
        city_level = label_encoderc.transform([city_level])[0]
        season = label_encoderj.transform([season])[0]
        nature = label_encoder.transform([nature])[0]

        # 创建特征数组
        features = [passenger_count, ride_distance, city_level, season, nature, ride_time]


        lr_pred = round(log_reg_model.predict([features])[0], 2)
        rf_pred = round(rf_model_best.predict([features])[0], 2)
        dt_pred = round(dt_model_best.predict([features])[0], 2)
        svm_pred = round(svm_model_best.predict([features])[0], 2)


        plot_url = 'static/mse.png'


        return render_template("anlaze.html",  prediction_lr=lr_pred, prediction_rf=rf_pred, prediction_dt=dt_pred,
                               prediction_svm=svm_pred, plot_url=plot_url,xs=7,menu_items=menu)
    else:
        return render_template('anlaze.html',menu_items=menu)
#
@app.route('/edit', methods=['GET', 'POST'])
def edit():
    if request.method == 'POST':
        name = request.form['name']
        passw = request.form['password']
        roleget = request.form['role']
        conn = mysql.connector.connect(
            host=host1,
            user=dbusername,
            password=dbpassword1,
            database=database1,
        port=port1
        )
        c = conn.cursor()
        c.execute("UPDATE uuser SET password=%s, role=%s WHERE name=%s", [passw, roleget, name])
        conn.commit()
        conn.close()
        return '修改成功'
    else:
        name = request.args.get('name')
        conn = mysql.connector.connect(
            host=host1,
            user=dbusername,
            password=dbpassword1,
            database=database1,
        port=port1
        )
        c = conn.cursor()
        c.execute("SELECT * FROM uuser WHERE name=%s", [name])
        user = c.fetchone()
        conn.close()
        return render_template('edit.html', user=user, menu_items=menu)


@app.route("/wenwudelete")
def wenwudelete():
    name = request.args.get('name')
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )

    sql = "delete from uuser where name = %s"
    dsql = "select * from uuser where name = %s"
    # 将数据插入数据表

    conn.cursor().execute(
        sql,
        [name])

    conn.commit()

    conn.close()
    return redirect(url_for('toyhliebiao'))


@app.route('/delete/<int:id>')
def delete(id):
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )
    c = conn.cursor()
    c.execute("DELETE FROM uuser WHERE id=%s", [id])
    conn.commit()
    conn.close()
    return redirect(url_for('user'))


@app.route('/searchUser', methods=['POST'])
def searchUser():
    name = request.form['name']
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )
    c = conn.cursor()
    c.execute("select *  FROM uuser WHERE name=%s ", [name])
    uuser = c.fetchall()
    conn.close()

    return render_template('index.html', uuser=uuser, menu_items=menu)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']
        n = query_user(username, password)

        if n is not None:
            global menu
            role = n[2]
            if role == "admin":
                menu = admin_menu
            else:
                menu = user_menu

            return redirect(url_for('toindex'))
        else:
            return render_template('login.html', name=appname, msg="登陆失败，账号或密码错误")
    else:
        return render_template('login.html', name=appname)


@app.route('/register', methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template('register.html', name=appname)
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        if query_user(username, password) is not None:
            return redirect(url_for('login'))
        else:
            conn = mysql.connector.connect(
                host=host1,
                user=dbusername,
                password=dbpassword1,
                database=database1,
        port=port1
            )
            c = conn.cursor()
            c.execute("INSERT INTO uuser (name, password,role) VALUES (%s, %s,%s)", [username, password, 'admin'])
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
    return None


@app.route('/logout')
def logout():
    return redirect(url_for('login'))


@app.route('/user')
def user():
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )
    c = conn.cursor()
    c.execute("SELECT * FROM uuser")
    uuser = c.fetchall()
    conn.close()

    return render_template('index.html', uuser=uuser, menu_items=menu)





###############   修改密码
@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if request.method == 'POST':
        password = request.form['password']
        name = request.form['zhanghao']
        conn = mysql.connector.connect(
            host=host1,
            user=dbusername,
            password=dbpassword1,
            database=database1,
        port=port1
        )
        c = conn.cursor()
        c.execute("update uuser set password = %s  WHERE name=%s ", [password, name])
        conn.commit()
        conn.close()
        return render_template('login.html')


@app.route('/getrole', methods=['GET', 'POST'])
def getrole():
    role = request.form['role']
    name = request.form['zhanghao']
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )
    c = conn.cursor()
    c.execute("update uuser set role = %s  WHERE name=%s ", [role, name])
    conn.commit()
    conn.close()
    return redirect(url_for('toyhliebiao'))


##########  修改密码跳转
@app.route('/topredict')
def topredict():
    return render_template('resetpass.html', name=appname, menu_items=menu)


@app.route('/torole')
def torole():
    return render_template('role.html', name=appname, menu_items=menu)


@app.route('/toindex')
def toindex():
    return render_template('index.html', name=appname, menu_items=menu)





@app.route('/')
def index():
    return render_template('login.html', name=appname)


@app.route('/tojiansuo')
def tojiansuo():
    return render_template('jiansuo.html', menu_items=menu)
import plotly.express as px

@app.route('/toanlaze')
def toanlaze():

    # 添加数据
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )

    # 执行查询并将结果加载到 pandas DataFrame 中
    query = "SELECT * FROM chuzuche4"  # 替换为你实际的 SQL 查询语句
    df = pd.read_sql(query, conn)
    df['上车时间'] = pd.to_datetime(df['上车时间'], format='%H:%M')
    df['上车时间'] = df['上车时间'].dt.strftime('%H:00')  # 设置分钟为00
    df_avg = df.groupby(df['上车时间']).agg({
        '票价': 'mean',
        '乘客数量': 'mean',
        '乘车距离': 'mean'
    }).reset_index()
    df_avg1 = df.groupby(df['性质']).agg({

        '乘客数量': 'mean',

    }).reset_index()
    df_avg2 = df.groupby(df['季节']).sum({

        '乘客数量': 'mean',

    }).reset_index()

    df_avg3 = df.groupby(df['城市等级']).agg({
        '票价': 'mean',
        '乘客数量': 'mean',

    }).reset_index()

    df_avg31 = df.groupby(df['城市等级']).agg({

        '乘车距离': 'mean',

    }).reset_index()
    # 创建图表函数
    def create_charts():
        charts = []

        # 上车时间与票价的关系（按小时显示）
        fig1 = px.line(df_avg, x='上车时间', y='票价', title='上车时间与票价的关系 ')
        charts.append(fig1.to_html(full_html=False))

        # 上车时间与乘客数量的关系
        fig2 = px.line(df_avg, x='上车时间', y='乘客数量', title='上车时间与乘客数量的关系')
        charts.append(fig2.to_html(full_html=False))

        # 上车时间与乘车距离的关系
        fig3 = px.line(df_avg, x='上车时间', y='乘车距离', title='上车时间与乘车距离的关系')
        charts.append(fig3.to_html(full_html=False))

        # 城市等级与票价的分布，指定颜色
        fig4 = px.box(df_avg3, x='城市等级', y='票价', color='城市等级',
                      color_discrete_sequence=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'],  # 添加颜色
                      title='城市等级与票价的分布')
        charts.append(fig4.to_html(full_html=False))

        # 城市等级与乘客数量的关系，指定颜色
        fig5 = px.bar(df_avg3, x='城市等级', y='乘客数量', color='城市等级',
                      color_discrete_sequence=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'],  # 添加颜色
                      title='城市等级与乘客数量的关系')
        charts.append(fig5.to_html(full_html=False))

        # 城市等级与乘车距离的关系，指定颜色
        fig6 = px.bar(df_avg31, x='城市等级', y='乘车距离', color='城市等级',
                      color_discrete_sequence=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'],  # 添加颜色
                      title='城市等级与乘车距离的关系')
        charts.append(fig6.to_html(full_html=False))

        # 季节与票价的关系，指定颜色
        fig7 = px.box(df, x='季节', y='票价', color='季节',
                      color_discrete_sequence=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'],  # 添加颜色
                      title='季节与票价的关系')
        charts.append(fig7.to_html(full_html=False))

        # 季节与乘客数量的关系，指定颜色
        fig8 = px.bar(df_avg2, x='季节', y='乘客数量', color='季节',
                      color_discrete_sequence=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'],  # 添加颜色
                      title='季节与乘客数量的关系')
        charts.append(fig8.to_html(full_html=False))

        # 性质与票价的分布，指定颜色
        fig9 = px.box(df, x='性质', y='票价', color='性质',

                      title='性质与票价的分布')
        charts.append(fig9.to_html(full_html=False))

        # 性质与乘客数量的关系，指定颜色
        fig10 = px.bar(df_avg1, x='性质', y='乘客数量', color='性质',

                       title='性质与乘客数量的关系')
        charts.append(fig10.to_html(full_html=False))

        return charts

    charts = create_charts()  # 生成所有的图表


    conn.close()
    return render_template('tijiao.html', charts=charts,
                           menu_items=menu)




####################################################################################################
####################################################################################################
####################################################################################################
####################################################################################################
####################################################################################################
####################################################################################################
####################################################################################################
####################################################################################################
####################################################################################################
####################################################################################################
####################################################################################################







@app.route('/totable')
def totable():
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )
    page = request.args.get('page', 1, type=int)
    per_page = 15
    offset = (page - 1) * per_page
    query = f"SELECT * FROM chuzuche4 LIMIT {per_page} OFFSET {offset}"
    cur = conn.cursor()
    cur.execute(query)
    result = cur.fetchall()
    column_names = [i[0] for i in cur.description]  # 获取表头信息

    cur.close()
    conn.close()

    return render_template('shujuzhanshi.html', data=result, column_names=column_names, page=page, menu_items=menu)


@app.route('/toyhliebiao')
def toyhliebiao():
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )

    query = ""
    conditions = []
    page = 1

    if request.method == 'GET':
        page = request.args.get('page', 1, type=int)
        per_page = 5
        offset = (page - 1) * per_page
        query = f"SELECT * FROM uuser LIMIT {per_page} OFFSET {offset}"

    cur = conn.cursor()
    cur.execute(query)
    result = cur.fetchall()
    events = []
    for row in result:
        event_data = {
            'a': row[0],
            'b': row[1],
            'c': row[2],
            'page': page
        }
        events.append(event_data)

    cur.close()
    conn.close()

    return render_template('yhliebiao.html', events=events, page=page, menu_items=menu)


if __name__ == '__main__':
    app.run(debug=True)
