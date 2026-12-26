import math
import os

import joblib
import mysql.connector
import numpy as np
from matplotlib import pyplot as plt

from pyecharts import options as opts
from pyecharts.charts import Line, Bar, Pie, Radar, Scatter, HeatMap
from pyecharts.globals import ThemeType
from flask import Flask, request, render_template, redirect, url_for, jsonify

app = Flask(__name__)

###################################################################

##############################  基本信息  #############################

host1 = '8.133.250.170'
dbusername = ''

dbpassword1 = '231562433'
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

    {'title': '人 数 预 测', 'url': '/fellsb'},
    
    {'title': '多 模 型 预 测', 'url': '/multi_model_predict'},
    
    {'title': '热 门 专 业 分 析', 'url': '/hot_majors_analysis'},
    
    {'title': '竞 争 力 分 析', 'url': '/competition_analysis'},




    # 更多菜单项...
]

user_menu = [
    {'title': '首 页', 'url': '/toindex'},
    {'title': '数 据 展 示', 'url': '/totable'},

    {'title': '数 据 分 析', 'url': '/toanlaze'},

    {'title': '人 数 预 测', 'url': '/fellsb'},
    
    {'title': '多 模 型 预 测', 'url': '/multi_model_predict'},
    
    {'title': '热 门 专 业 分 析', 'url': '/hot_majors_analysis'},
    
    {'title': '竞 争 力 分 析', 'url': '/competition_analysis'},
]

menu = []

appname = "基于数据挖掘的研招网招生信息的分析与可视化"


##################################################################

@app.route('/fellsb', methods=['GET', 'POST'])
def fellsb():
    if request.method == 'POST':
        # 获取用户输入的数据
        zy = request.form['专业']
        xx = request.form['学校']
        from t import pre
        predicted_score = pre(xx,zy)

        # 检查预测结果是否为错误信息
        if isinstance(predicted_score, str):
            return render_template("fellsb.html", prediction_text=predicted_score, menu_items=menu)
        else:
            return render_template("fellsb.html", prediction_text=f'预测招生人数为:{ predicted_score}人', menu_items=menu)
    else:
        return render_template('fellsb.html', menu_items=menu)


@app.route('/multi_model_predict', methods=['GET', 'POST'])
def multi_model_predict():
    if request.method == 'POST':
        # 获取用户输入的数据
        zy = request.form['专业']
        xx = request.form['学校']
        
        # 导入所需函数
        from t import predict_with_saved_model, get_model_evaluation, save_models
        
        # 首先检查模型是否已经保存，如果未保存则保存
        if not os.path.exists('models'):
            save_models()
        
        # 获取各个模型的预测结果
        model_names = ["随机森林", "线性回归", "决策树", "梯度提升", "Ridge回归", "XGBoost"]
        predictions = {}
        
        for model_name in model_names:
            try:
                pred = predict_with_saved_model(xx, zy, model_name)
                predictions[model_name] = pred
            except Exception as e:
                predictions[model_name] = f"预测错误: {str(e)}"
        
        # 获取模型评估结果
        evaluation = get_model_evaluation()
        
        # 构建雷达图数据
        model_evaluation_radar = Radar(init_opts=opts.InitOpts(theme=ThemeType.WONDERLAND))
        
        # 雷达图的指标：MAE(越小越好), MSE(越小越好), RMSE(越小越好), R2(越接近1越好)
        indicators = [
            opts.RadarIndicatorItem(name="MAE", max_=max([eval["MAE"] for eval in evaluation.values()]) * 1.1),
            opts.RadarIndicatorItem(name="MSE", max_=max([eval["MSE"] for eval in evaluation.values()]) * 1.1),
            opts.RadarIndicatorItem(name="RMSE", max_=max([eval["RMSE"] for eval in evaluation.values()]) * 1.1),
            opts.RadarIndicatorItem(name="R2", max_=1.0)
        ]
        
        model_evaluation_radar.add_schema(indicators)
        
        for model_name, eval_data in evaluation.items():
            # 对于R2，转换为0-1范围更合适显示
            r2_value = eval_data["R2"] if eval_data["R2"] <= 1 else 1
            model_evaluation_radar.add(
                model_name,
                [[eval_data["MAE"], eval_data["MSE"], eval_data["RMSE"], r2_value]],
                linestyle_opts=opts.LineStyleOpts(width=2)
            )
        
        model_evaluation_radar.set_global_opts(
            title_opts=opts.TitleOpts(title="模型性能评估")
        )
        
        # 构建柱状图比较各个模型的预测结果
        predictions_bar = Bar(init_opts=opts.InitOpts(theme=ThemeType.WESTEROS))
        predictions_bar.add_xaxis(list(predictions.keys()))
        predictions_bar.add_yaxis("预测招生人数", list(predictions.values()))
        predictions_bar.set_global_opts(
            title_opts=opts.TitleOpts(title="各模型预测结果比较"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
        )
        
        return render_template(
            "multi_model_predict.html", 
            menu_items=menu,
            radar_chart=model_evaluation_radar.dump_options(),
            bar_chart=predictions_bar.dump_options(),
            predictions=predictions,
            evaluation=evaluation,
            school=xx,
            major=zy
        )
    else:
        return render_template('multi_model_predict.html', menu_items=menu)


@app.route('/hot_majors_analysis')
def hot_majors_analysis():
    # 获取热门专业数据
    from t import analyze_hot_majors, cluster_majors
    
    top_majors = analyze_hot_majors(top_n=20)
    
    # 使用K-means聚类分析热门专业
    hot_majors_clustered, cluster_centers = cluster_majors(n_clusters=3)
    
    # 构建热门专业柱状图
    hot_majors_bar = Bar(init_opts=opts.InitOpts(theme=ThemeType.MACARONS))
    hot_majors_bar.add_xaxis(top_majors['门类/专业'].tolist())
    hot_majors_bar.add_yaxis("招生人数", top_majors['招生人数'].tolist())
    hot_majors_bar.set_global_opts(
        title_opts=opts.TitleOpts(title="热门专业招生人数排名"),
        xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45)),
        datazoom_opts=[opts.DataZoomOpts()]
    )
    
    # 构建热门专业饼图
    hot_majors_pie = Pie(init_opts=opts.InitOpts(theme=ThemeType.WONDERLAND))
    hot_majors_pie.add(
        "",
        [list(z) for z in zip(top_majors['门类/专业'].tolist()[:10], top_majors['招生人数'].tolist()[:10])],
        radius=["30%", "75%"],
        rosetype="radius"
    )
    hot_majors_pie.set_global_opts(
        title_opts=opts.TitleOpts(title="热门专业招生比例"),
        legend_opts=opts.LegendOpts(orient="vertical", pos_top="15%", pos_left="2%")
    )
    
    # 构建聚类散点图 (假设已经有了一些特征数据)
    # 这里我们用招生人数和录取率作为两个维度的示例
    scatter = Scatter(init_opts=opts.InitOpts(theme=ThemeType.CHALK))
    # 为每个聚类创建不同的数据系列
    for cluster_id in range(3):
        cluster_data = hot_majors_clustered[hot_majors_clustered['聚类'] == cluster_id]
        scatter.add_xaxis(cluster_data['招生人数'].tolist())
        scatter.add_yaxis(
            f"聚类 {cluster_id}",
            cluster_data[['录取率']].values.tolist(),
            symbol_size=15,
            label_opts=opts.LabelOpts(is_show=False)
        )
    
    scatter.set_global_opts(
        title_opts=opts.TitleOpts(title="专业聚类分析"),
        xaxis_opts=opts.AxisOpts(name="招生人数"),
        yaxis_opts=opts.AxisOpts(name="录取率"),
        visualmap_opts=opts.VisualMapOpts(max_=1)
    )
    
    # 热力图：展示热门专业在不同学校的分布
    # 这里需要根据实际数据调整
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )
    cursor = conn.cursor()
    
    # 获取前10个热门专业在前10个热门学校的分布
    query = """
    SELECT `学校`, `门类/专业`, COUNT(*) as count 
    FROM yanzhaowang 
    WHERE `门类/专业` IN (
        SELECT `门类/专业` FROM yanzhaowang 
        GROUP BY `门类/专业` 
        ORDER BY SUM(`招生人数`) DESC 
        LIMIT 10
    )
    AND `学校` IN (
        SELECT `学校` FROM yanzhaowang 
        GROUP BY `学校` 
        ORDER BY SUM(`招生人数`) DESC 
        LIMIT 10
    )
    GROUP BY `学校`, `门类/专业`
    """
    
    try:
        cursor.execute(query)
        results = cursor.fetchall()
        
        # 组织数据为热力图需要的格式
        schools = []
        majors = []
        data = []
        
        for school, major, count in results:
            if school not in schools:
                schools.append(school)
            if major not in majors:
                majors.append(major)
        
        # 初始化一个二维矩阵存储热力图数据
        heatmap_data = [[0 for _ in range(len(majors))] for _ in range(len(schools))]
        
        for school, major, count in results:
            school_idx = schools.index(school)
            major_idx = majors.index(major)
            heatmap_data[school_idx][major_idx] = count
        
        # 转换为热力图所需的数据格式 [[x, y, value], ...]
        for i in range(len(schools)):
            for j in range(len(majors)):
                if heatmap_data[i][j] > 0:
                    data.append([j, i, heatmap_data[i][j]])
        
        # 创建热力图
        heatmap = HeatMap(init_opts=opts.InitOpts(theme=ThemeType.ROMANTIC))
        heatmap.add_xaxis(majors)
        heatmap.add_yaxis("", schools, data, label_opts=opts.LabelOpts(is_show=True, position="inside"))
        heatmap.set_global_opts(
            title_opts=opts.TitleOpts(title="热门专业在各学校的分布热力图"),
            visualmap_opts=opts.VisualMapOpts(),
        )
        
    except Exception as e:
        print(f"热力图数据查询错误: {str(e)}")
        heatmap = Bar()  # 创建一个空图表作为替代
    
    finally:
        cursor.close()
        conn.close()
    
    # 为模板准备变量
    top_majors_names = top_majors['门类/专业'].tolist()[:5]  
    top_numbers = top_majors['招生人数'].tolist()[:5]
    
    # 为分析结论准备专业大类
    major_categories = ["工学", "理学"]  # 可以根据实际数据动态生成
    
    return render_template(
        'hot_majors.html',  # 使用正确的模板名称
        menu_items=menu,
        bar_chart=hot_majors_bar.dump_options(),
        pie_chart=hot_majors_pie.dump_options(),
        scatter_chart=scatter.dump_options(),
        heatmap_chart=heatmap.dump_options(),
        top_majors=top_majors_names,
        top_numbers=top_numbers,
        major_categories=major_categories,
        clustered_majors=hot_majors_clustered.to_dict('records')
    )


@app.route('/competition_analysis')
def competition_analysis():
    # 获取专业竞争力数据
    from t import competition_index
    
    competition_data = competition_index(include_school_rank=False)
    
    # 构建专业竞争力柱状图
    competition_bar = Bar(init_opts=opts.InitOpts(theme=ThemeType.DARK))
    competition_bar.add_xaxis(competition_data['门类/专业'].tolist()[:15])
    competition_bar.add_yaxis("竞争指数", competition_data['竞争指数'].tolist()[:15])
    competition_bar.set_global_opts(
        title_opts=opts.TitleOpts(title="专业竞争力排名"),
        xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45)),
        datazoom_opts=[opts.DataZoomOpts()]
    )
    
    # 构建雷达图：比较不同类型专业的多维度指标
    # 假设我们有不同学科的多维度评估
    subject_types = ["工学", "理学", "文学", "经济学", "管理学"]
    indicators = [
        opts.RadarIndicatorItem(name="招生人数", max_=100),
        opts.RadarIndicatorItem(name="报考竞争度", max_=10),
        opts.RadarIndicatorItem(name="就业前景", max_=10),
        opts.RadarIndicatorItem(name="薪资水平", max_=10),
        opts.RadarIndicatorItem(name="学科评估", max_=10)
    ]
    
    # 模拟数据 - 在实际应用中应从数据库获取
    values = [
        [80, 8.5, 9, 8.5, 9],   # 工学
        [70, 7, 8, 7.5, 9.5],   # 理学
        [60, 6, 7, 6, 8],       # 文学
        [75, 8, 8.5, 9, 8],     # 经济学
        [85, 9, 8, 9.5, 8.5]    # 管理学
    ]
    
    subject_radar = Radar(init_opts=opts.InitOpts(theme=ThemeType.ESSOS))
    subject_radar.add_schema(indicators)
    
    for i, subject in enumerate(subject_types):
        subject_radar.add(
            subject,
            [values[i]],
            linestyle_opts=opts.LineStyleOpts(width=2)
        )
    
    subject_radar.set_global_opts(
        title_opts=opts.TitleOpts(title="各学科门类多维度比较")
    )
    
    # 构建专业竞争力和招生人数的散点图，展示关联性
    scatter = Scatter(init_opts=opts.InitOpts(theme=ThemeType.WALDEN))
    
    # 从数据库获取专业竞争力和招生人数数据
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port=port1
    )
    cursor = conn.cursor()
    
    query = """
    SELECT `门类/专业`, SUM(`招生人数`) as total_students 
    FROM yanzhaowang 
    GROUP BY `门类/专业` 
    ORDER BY total_students DESC 
    LIMIT 20
    """
    
    try:
        cursor.execute(query)
        results = cursor.fetchall()
        
        majors = []
        student_counts = []
        
        for major, count in results:
            if major:  # 确保专业名不为空
                majors.append(major)
                student_counts.append(count)
        
        # 为每个专业分配一个模拟的竞争力指数（实际应用中应从数据计算）
        competition_values = []
        for count in student_counts:
            # 模拟公式：竞争力与招生人数有一定相关性，但不完全正相关
            competition_values.append(np.random.normal(count/max(student_counts)*10, 2))
        
        scatter.add_xaxis(student_counts)
        scatter.add_yaxis(
            "专业",
            [list(z) for z in zip(competition_values, [majors[i] for i in range(len(majors))])],
            symbol_size=15,
            label_opts=opts.LabelOpts(is_show=True, position="right", formatter="{@[1]}")
        )
        
    except Exception as e:
        print(f"散点图数据查询错误: {str(e)}")
        scatter = Bar()  # 创建一个空图表作为替代
    
    finally:
        cursor.close()
        conn.close()
    
    scatter.set_global_opts(
        title_opts=opts.TitleOpts(title="招生人数与竞争力关系分析"),
        xaxis_opts=opts.AxisOpts(name="招生人数"),
        yaxis_opts=opts.AxisOpts(name="竞争力指数"),
        visualmap_opts=opts.VisualMapOpts(max_=10)
    )
    
    # 为模板准备所需变量
    top_competitive = competition_data['门类/专业'].tolist()[:10]
    top_scores = competition_data['竞争指数'].tolist()[:10]
    
    # 模拟一些平均数据（实际应用中可从数据库获取）
    avg_numbers = 50  # 招生人数平均值
    avg_applicants = 300  # 报考人数平均值
    avg_scores = 85  # 录取分数线平均值
    
    return render_template(
        'competition_analysis.html',
        menu_items=menu,
        bar_chart=competition_bar.dump_options(),
        radar_chart=subject_radar.dump_options(),
        scatter_chart=scatter.dump_options(),
        competition_data=competition_data.to_dict('records')[:20],
        # 添加模板中需要的变量
        top_competitive=top_competitive,
        top_scores=top_scores,
        avg_numbers=avg_numbers,
        avg_applicants=avg_applicants,
        avg_scores=avg_scores
    )

###################           《用户管理》         #################
def query_user(usercanshu, password):
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port = port1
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
        port = port1
        )
        c = conn.cursor()
        c.execute("INSERT INTO users (name, password,role) VALUES (%s, %s,%s)", [name, passw, roleget])

        conn.commit()
        conn.close()
        return '添加成功'
    else:

        return render_template('adduser.html', menu_items=menu)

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
        port = port1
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
        port = port1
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
        port = port1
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
        port = port1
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
        port = port1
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
        port = port1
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
        port = port1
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
        port = port1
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
        port = port1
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
    query = "SELECT `学校`, `招生人数` as m FROM yanzhaowang   order by m desc limit 10"
    cursor.execute(query)
    results = cursor.fetchall()

    data = []
    label = []
    num = 0

    for name,count in results:

        label.append(name)
        data.append(count)

    line.add_xaxis(label)
    line.add_yaxis("", data)
    # 设置全局配置项
    line.set_global_opts(legend_opts=opts.LegendOpts(is_show=True, pos_left="right"),
                         title_opts=opts.TitleOpts(title="招生人数Top5院校", pos_right="center", pos_left="center"))

    # 创建柱状图实例


    bar = Line(init_opts=opts.InitOpts(theme=ThemeType.BUILTIN_THEMES))
    query = "SELECT `门类/专业`, `招生人数` as m FROM yanzhaowang   order by m desc limit 10"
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
                        title_opts=opts.TitleOpts(title="招生人数Top5专业", pos_right="center", pos_left="center"))

    # 创建柱状图实例
    bar1 = Bar(init_opts=opts.InitOpts(theme=ThemeType.ROMA))
    query = "SELECT `发布时间`, `招生人数` as m FROM yanzhaowang   order by m desc limit 10"

    cursor.execute(query)
    results = cursor.fetchall()
    data = []
    label = []
    num = 0
    for name, count in results:
        label.append(name)
        data.append(round(count,2))
    # 添加数据
    bar1.add_xaxis(label)
    bar1.add_yaxis("", data, itemstyle_opts=opts.ItemStyleOpts(color="#AFB"))
    # 设置全局配置项
    bar1.set_global_opts(legend_opts=opts.LegendOpts(is_show=True, pos_left="right"),
                         title_opts=opts.TitleOpts(title="近期发布招生人数分布", pos_right="center", pos_left="center"))

    # 创建柱状图实例

    query = "SELECT `门类/专业`, `招生人数` as m FROM yanzhaowang order by m desc limit 20 "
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
                        title_opts=opts.TitleOpts(title="各专业招生人数占比", pos_right="center", pos_left="center"))

    conn.close()

    return render_template('tijiao.html', chart=line.dump_options(),
                           chart1=bar.dump_options(),
                           chart2=bar1.dump_options(),

                           chart3=pie.dump_options(),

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

@app.route('/searchdata')
def searchdata():
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port = port1
    )
    name = request.args.get('name')
    page = request.args.get('page', 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page
    query = f"SELECT * FROM yanzhaowang  where `学校`='{  name }'  LIMIT {per_page} OFFSET {offset}"
    cur = conn.cursor()
    cur.execute(query)
    result = cur.fetchall()
    column_names = [i[0] for i in cur.description]  # 获取表头信息
    sql = f"SELECT count(*) AS total_pages FROM yanzhaowang  where `学校`='{  name }';"
    cur.execute(sql)
    result1 = cur.fetchall()
    print(result1[0][0])
    pagss = math.ceil(result1[0][0] / per_page)
    cur.close()
    conn.close()

    return render_template('shujuzhanshi.html', data=result, column_names=column_names, page=page, menu_items=menu,total_pages=pagss)


@app.route('/totablex')
def totablex():
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port = port1
    )
    page = request.args.get('page', 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page
    query = f"SELECT * FROM yanzhaowang LIMIT {per_page} OFFSET {offset}"
    cur = conn.cursor()
    cur.execute(query)
    result = cur.fetchall()
    column_names = [i[0] for i in cur.description]  # 获取表头信息
    sql = 'SELECT count(*) AS total_pages FROM yanzhaowang;'
    cur.execute(sql)
    result1 = cur.fetchall()
    print(result1[0][0])
    pagss = math.ceil(result1[0][0] / per_page)
    cur.close()
    conn.close()

    data = {
        'data': result,
        'column_names': column_names,
        'total_pages': pagss
    }

    return jsonify(data)












@app.route('/totable')
def totable():
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port = port1
    )
    page = request.args.get('page', 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page
    query = f"SELECT * FROM yanzhaowang LIMIT {per_page} OFFSET {offset}"
    cur = conn.cursor()
    cur.execute(query)
    result = cur.fetchall()
    column_names = [i[0] for i in cur.description]  # 获取表头信息
    sql = 'SELECT count(*) AS total_pages FROM yanzhaowang;'
    cur.execute(sql)
    result1 = cur.fetchall()
    print(result1[0][0])
    pagss = math.ceil(result1[0][0] / per_page)
    cur.close()
    conn.close()

    return render_template('shujuzhanshi.html', data=result, column_names=column_names, page=page, menu_items=menu,total_pages=pagss)





@app.route('/searchuserbyname')
def searchuserbyname():
    name = request.args.get('name')
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port = port1
    )

    query = ""
    conditions = []
    page = 1

    if request.method == 'GET':
        page = request.args.get('page', 1, type=int)
        per_page = 10
        offset = (page - 1) * per_page
        query = f"SELECT * FROM users  where name={name} LIMIT {per_page} OFFSET {offset}"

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
    sql = 'SELECT count(*) AS total_pages FROM users where name={name};'
    cur.execute(sql)
    result = cur.fetchall()
    print(result[0][0])
    pagss = math.ceil(result[0][0]/10)
    cur.close()
    conn.close()

    return render_template('yhliebiao.html', events=events, page=page, menu_items=menu,total_pages = pagss)






@app.route('/toyhliebiao')
def toyhliebiao():
    conn = mysql.connector.connect(
        host=host1,
        user=dbusername,
        password=dbpassword1,
        database=database1,
        port = port1
    )

    query = ""
    conditions = []
    page = 1

    if request.method == 'GET':
        page = request.args.get('page', 1, type=int)
        per_page = 10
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
    sql = 'SELECT count(*) AS total_pages FROM users;'
    cur.execute(sql)
    result = cur.fetchall()
    print(result[0][0])
    pagss = math.ceil(result[0][0]/10)
    cur.close()
    conn.close()

    return render_template('yhliebiao.html', events=events, page=page, menu_items=menu,total_pages = pagss)


if __name__ == '__main__':
    app.run(debug=True)
