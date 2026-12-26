#!/usr/bin/python
# coding=utf-8
import sqlite3
import pandas as pd
import xgboost as xgb
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)
login_name = None


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/defect_predict')
def defect_predict():
    return render_template('defect_predict.html')


# ------------ API 接口 -------------
@app.route('/check_login')
def check_login():
    """判断用户是否登录"""
    return jsonify({'username': login_name, 'login': login_name is not None})


@app.route('/register/<name>/<password>')
def register(name, password):
    conn = sqlite3.connect('user_info.db')
    cursor = conn.cursor()

    check_sql = "SELECT * FROM sqlite_master where type='table' and name='user'"
    cursor.execute(check_sql)
    results = cursor.fetchall()
    # 数据库表不存在
    if len(results) == 0:
        # 创建数据库表
        sql = """
                CREATE TABLE user(
                    name CHAR(256),
                    password CHAR(256)
                );
                """
        cursor.execute(sql)
        conn.commit()
        print('创建数据库表成功！')

    sql = "INSERT INTO user (name, password) VALUES (?,?);"
    cursor.executemany(sql, [(name, password)])
    conn.commit()
    return jsonify({'info': '用户注册成功！', 'status': 'ok'})


@app.route('/login/<name>/<password>')
def login(name, password):
    global login_name
    conn = sqlite3.connect('user_info.db')
    cursor = conn.cursor()

    check_sql = "SELECT * FROM sqlite_master where type='table' and name='user'"
    cursor.execute(check_sql)
    results = cursor.fetchall()
    # 数据库表不存在
    if len(results) == 0:
        # 创建数据库表
        sql = """
                CREATE TABLE user(
                    name CHAR(256),
                    password CHAR(256)
                );
                """
        cursor.execute(sql)
        conn.commit()
        print('创建数据库表成功！')

    sql = "select * from user where name='{}' and password=''".format(name, password)
    cursor.execute(sql)
    results = cursor.fetchall()

    login_name = name
    if len(results) > 0:
        return jsonify({'info': name + '用户登录成功！', 'status': 'ok'})
    else:
        return jsonify({'info': '当前用户不存在！', 'status': 'error'})


# 加载训练好的模型权重
print("load model weights...")
model = xgb.Booster(model_file='xgb_model.bin')


@app.route('/submit_and_predict', methods=['POST'])
def submit_and_predict():
    """
    糖尿病在线预测
    """
    test_file = request.files['file']
    filename = test_file.filename

    # 保存上传的文件
    test_file_path = './static/predict_test/{}'.format(filename)
    test_file.save(test_file_path)

    test_data = pd.read_csv(test_file_path)
    df_columns = ['Gender', 'Customer Type', 'Age', 'Type of Travel', 'Class',
            'Flight Distance', 'Inflight wifi service',
            'Departure/Arrival time convenient', 'Ease of Online booking',
            'Gate location', 'Food and drink', 'Online boarding', 'Seat comfort',
            'Inflight entertainment', 'On-board service', 'Leg room service',
            'Baggage handling', 'Checkin service', 'Inflight service',
            'Cleanliness', 'Departure Delay in Minutes',
            'Arrival Delay in Minutes']
    show_column_dict = {
        'Gender': '性别',
        'Customer Type': '客户类型',
        'Age': '年龄',
        'Type of Travel': '旅行类型',
        'Class': '航班舱位',
        'Flight Distance': '航程距离',
        'Inflight wifi service': '机上Wi-Fi服务满意度',
        'Departure/Arrival time convenient': '出发/到达时间便利性',
        'Ease of Online booking': '在线预订便捷度',
        'Gate location': '登机口位置满意度',
        'Food and drink': '餐饮满意度',
        'Online boarding': '在线登机满意度',
        'Seat comfort': '座椅舒适度',
        'Inflight entertainment': '机上娱乐满意度',
        'On-board service': '机上服务满意度',
        'Leg room service': '腿部空间满意度',
        'Baggage handling': '行李处理满意度',
        'Checkin service': '办理登机手续满意度',
        'Inflight service': '机上服务质量',
        'Cleanliness': '清洁度',
        'Departure Delay in Minutes': '出发延误分钟数',
        'Arrival Delay in Minutes': '到达延误分钟数',
        'Satisfaction': '满意度'
    }
    test_data = test_data[df_columns]

    dtest = xgb.DMatrix(test_data, feature_names=df_columns)
    preds = model.predict(dtest)
    pred_labels = (preds > 0.5).astype(int)

    header = ''
    cols = ['模型预测']
    cols.extend(df_columns)

    for col in cols:
        if col == '模型预测':
            header += '<th style="color: red; width:140px;">' + col + '</th>'
        else:
            header += '<th>' + show_column_dict[col] + '</th>'

    rows = ''
    for pred_y, sample in zip(pred_labels, test_data.values.tolist()):
        row = '<tr><td>{}</td>'.format(
            '<b style="color:red; width:140px;">满意</b>' if pred_y == 1 else '<span style="color:green">中立/不满意</span>')
        for i, d in enumerate(sample):
            if i == 0:
                row += '<td>' + ('Male' if d == 1 else 'Female') + '</td>'
            elif i == 1:
                row += '<td>' + ('Loyal Customer' if d == 1 else 'disloyal Customer') + '</td>'
            else:
                row += '<td>' + str(round(d, 3)) + '</td>'
        row += '</tr>'
        rows += row

    return jsonify({
        'success': True,
        'header': header,
        'rows': rows
    })


if __name__ == "__main__":
    app.run(host='127.0.0.1', debug=True)
