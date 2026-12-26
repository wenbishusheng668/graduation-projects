import os
import shutil
import uuid
from datetime import datetime

import joblib
import mysql.connector
import numpy as np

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
    cur.execute('SELECT * FROM users WHERE name = %s and password = %s', [usercanshu, password])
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
        c.execute("INSERT INTO users (name, password,role) VALUES (%s, %s,%s)", [name, passw, roleget])

        conn.commit()
        conn.close()
        return '添加成功'
    else:

        return render_template('adduser.html', menu_items=menu)

@app.route('/anlaze', methods=['GET', 'POST'])
def anlaze():
    # 加载保存的随机森林模型
    model = joblib.load('random_forest_model.pkl')
    if request.method == 'POST':
        # 提取乘车距离、时间、人数
        car_distance = request.form.get('乘车距离')
        time = request.form.get('上车时间')
        passenger_count =request.form.get('乘客数量')
        time_obj = datetime.strptime(time, "%H:%M")
        time_minutes = time_obj.hour * 60 + time_obj.minute
        # 将数据转化为模型输入的格式（特征数组）
        input_features = np.array([[car_distance, time_minutes, passenger_count]])

        # 进行预测
        predicted_price = model.predict(input_features)



        return render_template("anlaze.html", city=round(predicted_price[0], 2),xs=7,menu_items=menu)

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
        c.execute("UPDATE users SET password=%s, role=%s WHERE name=%s", [passw, roleget, name])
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
        c.execute("SELECT * FROM users WHERE name=%s", [name])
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

    sql = "delete from users where name = %s"
    dsql = "select * from users where name = %s"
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
    c.execute("DELETE FROM users WHERE id=%s", [id])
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
    c.execute("select *  FROM users WHERE name=%s ", [name])
    users = c.fetchall()
    conn.close()

    return render_template('index.html', users=users, menu_items=menu)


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
            c.execute("INSERT INTO users (name, password,role) VALUES (%s, %s,%s)", [username, password, 'admin'])
            conn.commit()
            conn.close()
            return redirect(url_for('login'))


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
    c.execute("SELECT * FROM users")
    users = c.fetchall()
    conn.close()

    return render_template('index.html', users=users, menu_items=menu)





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
        c.execute("update users set password = %s  WHERE name=%s ", [password, name])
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
    c.execute("update users set role = %s  WHERE name=%s ", [role, name])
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


@app.route('/toanlaze')
def toanlaze():
    # 创建折线图实例
    line = Bar(init_opts=opts.InitOpts(theme=ThemeType.VINTAGE))
    # 添加数据
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )
    cursor = conn.cursor()

    ################    1    ############################
    query = "SELECT `乘客数量`, avg(`票价`) as m FROM chuzuche GROUP BY `乘客数量`  order by m desc limit 10;"
    cursor.execute(query)
    results = cursor.fetchall()
    data = []
    label = []
    num = 0
    for name, count in results:

        label.append(name)
        data.append(count)

    line.add_xaxis(label)
    line.add_yaxis("", data)
    # 设置全局配置项
    line.set_global_opts(legend_opts=opts.LegendOpts(is_show=True, pos_left="right"),
                         title_opts=opts.TitleOpts(title="乘客数量与票价关系图", pos_right="center", pos_left="center"))

    # 创建柱状图实例
    bar = Line(init_opts=opts.InitOpts(theme=ThemeType.BUILTIN_THEMES))
    query ="SELECT CASE  WHEN `乘车距离` >= 0 AND `乘车距离` < 5 THEN '0-5公里' WHEN `乘车距离` >= 5 AND `乘车距离` < 10 THEN '5-10公里' WHEN `乘车距离` >= 10 AND `乘车距离` < 20 THEN '10-20公里' WHEN `乘车距离` >= 20 THEN '20公里以上' ELSE '未知' END AS `距离区间`, avg(`票价`) as m FROM chuzuche GROUP BY `距离区间`  order by m desc limit 10;"
    cursor.execute(query)
    results = cursor.fetchall()
    data = []
    label = []
    num = 0
    for name, count in results:
        if name is None:
            continue
        label.append(name)
        data.append(count)
    # 添加数据
    bar.add_xaxis(label)
    bar.add_yaxis("", data)
    # 设置全局配置项
    bar.set_global_opts(legend_opts=opts.LegendOpts(is_show=True, pos_left="right"),
                        title_opts=opts.TitleOpts(title="乘车距离与票价关系图", pos_right="center", pos_left="center"))

    # 创建柱状图实例
    bar1 = Bar(init_opts=opts.InitOpts(theme=ThemeType.ROMA))
    query = "SELECT `上车时间`, avg(`票价`) as m FROM chuzuche GROUP BY `上车时间`  order by m desc limit 10;"

    cursor.execute(query)
    results = cursor.fetchall()
    data = []
    label = []
    num = 0
    for name, count in results:
        label.append(name)
        data.append(count)
    # 添加数据
    bar1.add_xaxis(label)
    bar1.add_yaxis("", data, itemstyle_opts=opts.ItemStyleOpts(color="#AFB"))
    # 设置全局配置项
    bar1.set_global_opts(legend_opts=opts.LegendOpts(is_show=True, pos_left="right"),
                         title_opts=opts.TitleOpts(title="上车时间与票价关系图", pos_right="center", pos_left="center"))

    # 创建柱状图实例

    query = "SELECT CASE  WHEN `乘车距离` >= 0 AND `乘车距离` < 5 THEN '0-5公里' WHEN `乘车距离` >= 5 AND `乘车距离` < 10 THEN '5-10公里' WHEN `乘车距离` >= 10 AND `乘车距离` < 20 THEN '10-20公里' WHEN `乘车距离` >= 20 THEN '20公里以上' ELSE '未知' END AS `距离区间`,  count(`票价`) as m FROM chuzuche GROUP BY `距离区间`;"
    cursor.execute(query)
    results = cursor.fetchall()
    data = []

    for m in results:
        if m[0] == "source":
            continue
        data.append(m)
    # 创建饼状图实例
    pie = Pie(init_opts=opts.InitOpts(theme=ThemeType.VINTAGE))
    # 添加数据
    pie.add("", data)
    # 设置全局配置项
    pie.set_global_opts(legend_opts=opts.LegendOpts(is_show=True, pos_bottom="2%"),
                        title_opts=opts.TitleOpts(title="各乘车距离收入占比", pos_right="center", pos_left="center"))

    conn.close()

    return render_template('tijiao.html', chart=line.dump_options(),
                           chart1=bar.dump_options(),
                           chart2=bar1.dump_options(),

                           chart5=pie.dump_options(),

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
    query = f"SELECT * FROM chuzuche LIMIT {per_page} OFFSET {offset}"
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
        query = f"SELECT * FROM users LIMIT {per_page} OFFSET {offset}"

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
