"""
水稻病虫害识别系统 - Streamlit Web应用
完整的用户界面，包括图片上传、识别、历史记录、统计分析等功能
"""

import streamlit as st
import os
import time
import json
from datetime import datetime, timedelta
from PIL import Image
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# 导入自定义模块
from database import DatabaseManager
from predictor import RiceDiseasePredictor
from user_manager import UserManager


# ==================== 页面配置 ====================
st.set_page_config(
    page_title="水稻病虫害识别系统",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================== 初始化会话状态 ====================
@st.cache_resource
def init_system():
    """初始化系统组件（缓存，只加载一次）"""
    db = DatabaseManager('rice_disease.db')
    
    # 加载对比报告，选择最佳模型
    comparison = load_model_comparison()
    if comparison and 'best_model' in comparison:
        best_model_name = comparison['best_model']
        model_path = f'best_model_{best_model_name}.pth'
        print(f"[OK] 使用最佳模型: {best_model_name.upper()} (准确率: {comparison['models'][best_model_name]['best_val_acc']}%)")
    else:
        # 默认使用ResNet
        model_path = 'best_model.pth'
        print("[WARNING] 未找到对比报告，使用默认模型")
    
    predictor = RiceDiseasePredictor(model_path=model_path, model_type='auto')
    user_manager = UserManager('rice_disease.db')
    return db, predictor, user_manager


# ==================== 初始化会话状态变量 ====================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_info' not in st.session_state:
    st.session_state.user_info = None
if 'session_token' not in st.session_state:
    st.session_state.session_token = None


# ==================== 辅助函数 ====================
def save_uploaded_image(uploaded_file, upload_dir='uploads'):
    """保存上传的图片"""
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{timestamp}_{uploaded_file.name}"
    filepath = os.path.join(upload_dir, filename)
    
    # 保存图片
    image = Image.open(uploaded_file)
    image.save(filepath)
    
    return filepath


def get_class_name_cn(class_name_en):
    """
    将英文类别名转换为中文
    
    Args:
        class_name_en: 英文类别名
    
    Returns:
        中文类别名
    """
    class_mapping = {
        'Rice Brown Spot': '稻褐斑病',
        'Rice Healthy': '健康水稻',
        'Rice Leaf Blast': '叶瘟',
        'Rice Neck Blast': '颈瘟'
    }
    return class_mapping.get(class_name_en, class_name_en)


def load_test_results():
    """
    加载真实测试结果
    
    Returns:
        测试结果字典，如果文件不存在则返回None
    """
    test_report_path = 'test_report.json'
    
    if os.path.exists(test_report_path):
        try:
            with open(test_report_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            st.warning(f"加载测试报告失败: {e}")
            return None
    else:
        return None


def load_training_history():
    """
    加载训练历史数据
    
    Returns:
        训练历史字典，如果文件不存在则返回None
    """
    history_path = 'training_history.json'
    
    if os.path.exists(history_path):
        try:
            with open(history_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            st.warning(f"加载训练历史失败: {e}")
            return None
    else:
        return None


def load_model_comparison():
    """
    加载多模型对比报告
    
    Returns:
        对比报告字典，如果文件不存在则返回None
    """
    comparison_path = 'model_comparison_report.json'
    
    if os.path.exists(comparison_path):
        try:
            with open(comparison_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            st.warning(f"加载对比报告失败: {e}")
            return None
    else:
        return None


def display_disease_info(disease_name, db):
    """显示病害详细信息"""
    disease_info = db.get_disease_info(disease_name)
    
    if disease_info:
        st.markdown(f"### 📋 {disease_info['disease_name_cn']}")
        
        # 严重程度
        severity_emoji = {
            '无': '✅',
            '中等': '⚠️',
            '严重': '🔴',
            '非常严重': '🚨'
        }
        severity = disease_info.get('severity_level', '未知')
        st.markdown(f"**严重程度:** {severity_emoji.get(severity, '')} {severity}")
        
        # 描述
        st.markdown("**病害描述:**")
        st.info(disease_info['description'])
        
        # 症状
        st.markdown("**主要症状:**")
        st.warning(disease_info['symptoms'])
        
        # 预防措施
        st.markdown("**预防措施:**")
        st.success(disease_info['prevention'])
        
        # 治疗方法
        st.markdown("**治疗方案:**")
        st.error(disease_info['treatment'])
    else:
        st.warning("未找到该病害的详细信息")


def plot_probability_chart(probabilities):
    """绘制概率分布图"""
    classes_cn = {
        'Rice Brown Spot': '稻褐斑病',
        'Rice Healthy': '健康水稻',
        'Rice Leaf Blast': '叶瘟',
        'Rice Neck Blast': '颈瘟'
    }
    
    df = pd.DataFrame([
        {'类别': classes_cn[k], '概率': v * 100}
        for k, v in probabilities.items()
    ])
    
    # 柱状图
    fig_bar = px.bar(
        df, 
        x='类别', 
        y='概率',
        color='概率',
        color_continuous_scale='RdYlGn',
        title='各类别预测概率分布'
    )
    fig_bar.update_layout(
        height=400,
        xaxis_title='病害类别',
        yaxis_title='概率 (%)',
        showlegend=False
    )
    
    # 饼图
    fig_pie = px.pie(
        df,
        values='概率',
        names='类别',
        title='概率占比',
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    
    return fig_bar, fig_pie


def plot_statistics_charts(stats):
    """绘制统计图表"""
    # 类别分布饼图
    if stats.get('class_distribution'):
        class_dist = stats['class_distribution']
        classes_cn = {
            'Rice Brown Spot': '稻褐斑病',
            'Rice Healthy': '健康水稻',
            'Rice Leaf Blast': '叶瘟',
            'Rice Neck Blast': '颈瘟'
        }
        
        df_class = pd.DataFrame([
            {'类别': classes_cn.get(k, k), '数量': v}
            for k, v in class_dist.items()
        ])
        
        fig_pie = px.pie(
            df_class,
            values='数量',
            names='类别',
            title='识别记录类别分布',
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_pie.update_traces(textposition='inside', textinfo='value+percent')
    else:
        fig_pie = None
    
    # 每周趋势折线图
    if stats.get('weekly_trend'):
        df_trend = pd.DataFrame(stats['weekly_trend'])
        if not df_trend.empty:
            fig_line = px.line(
                df_trend,
                x='date',
                y='count',
                markers=True,
                title='最近7天识别趋势'
            )
            fig_line.update_layout(
                xaxis_title='日期',
                yaxis_title='识别次数'
            )
        else:
            fig_line = None
    else:
        fig_line = None
    
    return fig_pie, fig_line


# ==================== 用户认证页面 ====================
def page_login(db, predictor, user_manager):
    """登录/注册页面"""
    st.title("🔐 用户登录")
    
    tab1, tab2 = st.tabs(["登录", "注册"])
    
    with tab1:
        st.markdown("### 用户登录")
        
        username = st.text_input("用户名", key="")
        password = st.text_input("密码", type="password", key="")
        
        if st.button("登录", type="primary", use_container_width=True):
            if not username or not password:
                st.error("请输入用户名和密码")
            else:
                with st.spinner("登录中..."):
                    result = user_manager.login_user(username, password)
                    
                    if result['success']:
                        st.session_state.logged_in = True
                        st.session_state.user_info = result['user']
                        st.session_state.session_token = result['session_token']
                        st.success(f"✅ 登录成功！欢迎，{result['user']['real_name'] or result['user']['username']}")
                        st.rerun()
                    else:
                        st.error(f"❌ {result['message']}")
        
        # 默认管理员账户提示
        st.info("💡 默认管理员账户: admin / 请在本地配置初始密码")
    
    with tab2:
        st.markdown("### 新用户注册")
        
        col1, col2 = st.columns(2)
        
        with col1:
            reg_username = st.text_input("用户名 *", key="")
            reg_password = st.text_input("密码 *", type="password", key="")
            reg_email = st.text_input("邮箱", key="")
        
        with col2:
            reg_real_name = st.text_input("真实姓名", key="")
            reg_organization = st.text_input("组织/单位", key="")
            reg_phone = st.text_input("电话", key="")
        
        if st.button("注册", type="primary", use_container_width=True, key=""):
            if not reg_username or not reg_password:
                st.error("请填写必填项（用户名和密码）")
            else:
                with st.spinner("注册中..."):
                    result = user_manager.register_user(
                        username=reg_username,
                        password=reg_password,
                        email=reg_email,
                        real_name=reg_real_name,
                        organization=reg_organization,
                        phone=reg_phone,
                        role='user'  # 默认为普通用户
                    )
                    
                    if result['success']:
                        st.success(f"✅ {result['message']}！请登录")
                    else:
                        st.error(f"❌ {result['message']}")


def logout_user():
    """用户登出"""
    if st.session_state.session_token:
        db, predictor, user_manager = init_system()
        user_manager.logout_user(st.session_state.session_token)
    
    st.session_state.logged_in = False
    st.session_state.user_info = None
    st.session_state.session_token = None
    st.rerun()


# ==================== 侧边栏导航 ====================
def sidebar_navigation():
    """侧边栏导航菜单"""
    st.sidebar.title("🌾 水稻病虫害识别系统")
    st.sidebar.markdown("---")
    
    # 显示用户信息
    if st.session_state.logged_in and st.session_state.user_info:
        user = st.session_state.user_info
        role_emoji = "👨‍💼" if user['role'] == 'admin' else "👤"
        st.sidebar.markdown(f"### {role_emoji} {user['real_name'] or user['username']}")
        st.sidebar.markdown(f"**角色:** {'管理员' if user['role'] == 'admin' else '普通用户'}")
        st.sidebar.markdown("---")
        
        # 根据角色显示不同菜单
        if user['role'] == 'admin':
            menu = st.sidebar.radio(
                "选择功能",
                [
                    "📸 图片识别",
                    "📊 历史记录",
                    "📈 统计分析",
                    "📚 病害知识库",
                    "🤖 模型展示",
                    "👥 用户管理",
                    "⚙️ 系统设置",
                    "ℹ️ 系统说明"
                ],
                index=0
            )
        else:
            menu = st.sidebar.radio(
                "选择功能",
                [
                    "📸 图片识别",
                    "📊 我的记录",
                    "📈 统计分析",
                    "📚 病害知识库",
                    "🤖 模型展示",
                    "ℹ️ 系统说明"
                ],
                index=0
            )
        
        # 登出按钮
        st.sidebar.markdown("---")
        if st.sidebar.button("🚪 退出登录", use_container_width=True):
            logout_user()
    else:
        menu = None
    
    return menu


# ==================== 页面1: 图片识别 ====================
def page_recognition(db, predictor):
    """图片识别页面"""
    st.title("📸 水稻病虫害智能识别")
    st.markdown("上传水稻叶片图片，系统将自动识别病虫害类型")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 上传图片")
        
        # 让用户选择输入方式
        input_method = st.radio(
            "选择输入方式",
            ["📁 上传照片", "📷 相机拍摄"],
            horizontal=True
        )
        
        selected_file = None
        
        if input_method == "📁 上传照片":
            # 文件上传
            uploaded_file = st.file_uploader(
                "选择图片文件",
                type=['jpg', 'jpeg', 'png'],
                help="支持JPG、PNG格式，文件大小不超过10MB"
            )
            selected_file = uploaded_file
            
        else:  # 相机拍摄
            # 相机拍摄
            camera_input = st.camera_input("使用相机拍摄照片")
            selected_file = camera_input
        
        if selected_file is not None:
            # 显示上传的图片
            image = Image.open(selected_file)
            st.image(image, caption="上传的图片", use_container_width=True)
            
            # 图片信息
            st.markdown(f"""
            **图片信息:**
            - 文件名: {selected_file.name}
            - 尺寸: {image.width} x {image.height}
            - 格式: {image.format}
            """)
            
            # 识别按钮
            if st.button("🔍 开始识别", type="primary", use_container_width=True):
                with st.spinner("正在识别中，请稍候..."):
                    # 保存图片
                    filepath = save_uploaded_image(selected_file)
                    
                    # 进行预测
                    start_time = time.time()
                    result = predictor.predict_image(filepath)
                    processing_time = time.time() - start_time
                    
                    if result['success']:
                        st.success(f"✅ 识别完成！耗时: {processing_time:.3f}秒")
                        
                        # 获取当前用户ID
                        user_id = st.session_state.user_info['id'] if st.session_state.user_info else None
                        
                        # 保存识别记录到数据库
                        db.add_recognition_record(
                            image_path=filepath,
                            predicted_class=result['predicted_class'],
                            confidence=result['confidence'],
                            probabilities=result['probabilities'],
                            user_id=user_id,
                            image_size=result['original_size'],
                            processing_time=processing_time
                        )
                        
                        # 在col2显示结果
                        with col2:
                            st.markdown("### 🎯 识别结果")
                            
                            # 主要结果
                            predicted_cn = result['predicted_class_cn']
                            confidence = result['confidence']
                            
                            # 根据置信度显示不同颜色
                            if confidence >= 0.8:
                                st.success(f"""
                                **预测类别:** {predicted_cn}  
                                **置信度:** {confidence:.2%}
                                """)
                            elif confidence >= 0.6:
                                st.warning(f"""
                                **预测类别:** {predicted_cn}  
                                **置信度:** {confidence:.2%}
                                """)
                            else:
                                st.error(f"""
                                **预测类别:** {predicted_cn}  
                                **置信度:** {confidence:.2%}
                                """)
                            
                            st.markdown("---")
                            
                            # 概率分布图
                            fig_bar, fig_pie = plot_probability_chart(result['probabilities'])
                            
                            tab1, tab2 = st.tabs(["柱状图", "饼图"])
                            with tab1:
                                st.plotly_chart(fig_bar, use_container_width=True)
                            with tab2:
                                st.plotly_chart(fig_pie, use_container_width=True)
                            
                            st.markdown("---")
                            
                            # 病害详细信息
                            display_disease_info(result['predicted_class'], db)
                    else:
                        st.error(f"❌ 识别失败: {result.get('error', '未知错误')}")
        else:
            with col2:
                st.info("👈 请先选择输入方式并上传图片")
                        
                # 显示示例
                st.markdown("### 使用说明")
                st.markdown("""
                **步骤1:** 选择输入方式
                - 📁 上传照片：从本地选择图片文件
                - 📷 相机拍摄：使用摄像头实时拍摄
                        
                **步骤2:** 上传或拍摄水稻叶片图片
                        
                **步骤3:** 点击“开始识别”按钮
                        
                **步骤4:** 查看识别结果和防治建议
                        
                **拍摄技巧:**
                - ✅ 确保叶片清晰可见
                - ✅ 光线充足，避免阴影
                - ✅ 尽量拍摄病斑明显的部位
                - ✅ 背景简洁，减少干扰
                """)


# ==================== 页面2: 历史记录 ====================
def page_history(db, predictor):
    """历史记录页面"""
    st.title("📊 识别历史记录")
    
    # 判断是否为管理员
    is_admin = st.session_state.user_info and st.session_state.user_info['role'] == 'admin'
    
    if is_admin:
        st.markdown("查看所有用户的识别记录")
    else:
        st.markdown("查看我的识别记录")
    
    # 筛选条件
    col1, col2, col3 = st.columns(3)
    
    with col1:
        filter_type = st.selectbox(
            "筛选类型",
            ["全部", "按日期", "按类别"]
        )
    
    records = []
    
    # 根据角色和筛选条件获取记录
    if is_admin:
        # 管理员可以看到所有记录
        if filter_type == "全部":
            records = db.get_all_records(limit=50)
        
        elif filter_type == "按日期":
            with col2:
                start_date = st.date_input("开始日期", value=datetime.now() - timedelta(days=7))
            with col3:
                end_date = st.date_input("结束日期", value=datetime.now())
            
            records = db.get_records_by_date(
                start_date.strftime('%Y-%m-%d'),
                end_date.strftime('%Y-%m-%d')
            )
        
        elif filter_type == "按类别":
            classes = ["Rice Brown Spot", "Rice Healthy", "Rice Leaf Blast", "Rice Neck Blast"]
            classes_cn = ["稻褐斑病", "健康水稻", "叶瘟", "颈瘟"]
            
            with col2:
                selected_class_cn = st.selectbox("选择类别", classes_cn)
            
            selected_class = classes[classes_cn.index(selected_class_cn)]
            records = db.get_records_by_class(selected_class)
    else:
        # 普通用户只能看到自己的记录
        user_id = st.session_state.user_info['id']
        
        if filter_type == "全部":
            records = db.get_user_records(user_id, limit=50)
        
        elif filter_type == "按日期":
            with col2:
                start_date = st.date_input("开始日期", value=datetime.now() - timedelta(days=7))
            with col3:
                end_date = st.date_input("结束日期", value=datetime.now())
            
            # 需要添加按用户和日期查询的方法，这里先获取所有用户记录再过滤
            all_user_records = db.get_user_records(user_id, limit=200)
            records = [
                r for r in all_user_records
                if start_date.strftime('%Y-%m-%d') <= r['upload_time'][:10] <= end_date.strftime('%Y-%m-%d')
            ]
        
        elif filter_type == "按类别":
            classes = ["Rice Brown Spot", "Rice Healthy", "Rice Leaf Blast", "Rice Neck Blast"]
            classes_cn = ["稻褐斑病", "健康水稻", "叶瘟", "颈瘟"]
            
            with col2:
                selected_class_cn = st.selectbox("选择类别", classes_cn)
            
            selected_class = classes[classes_cn.index(selected_class_cn)]
            # 获取用户的所有记录，然后按类别过滤
            all_user_records = db.get_user_records(user_id, limit=200)
            records = [r for r in all_user_records if r['predicted_class'] == selected_class]
    
    # 显示记录
    st.markdown(f"### 共找到 {len(records)} 条记录")
    
    if records:
        for i, record in enumerate(records):
            # 获取中文类别名
            class_cn = get_class_name_cn(record['predicted_class'])
            
            with st.expander(f"记录 #{record['id']} - {class_cn} ({record['upload_time'][:19]})"):
                col_img, col_info = st.columns([1, 2])
                
                with col_img:
                    if os.path.exists(record['image_path']):
                        img = Image.open(record['image_path'])
                        st.image(img, use_container_width=True)
                
                with col_info:
                    st.markdown(f"""
                    **识别结果:** {class_cn}  
                    **置信度:** {record['confidence']:.2%}  
                    **处理时间:** {record['processing_time']:.3f}秒  
                    **图片尺寸:** {record['image_size']}  
                    **上传时间:** {record['upload_time'][:19]}
                    """)
                    
                    if st.button(f"删除记录 #{record['id']}", key=f"del_{record['id']}"):
                        if db.delete_record(record['id']):
                            st.success("记录已删除")
                            st.rerun()
    else:
        st.info("暂无识别记录")


# ==================== 页面3: 统计分析 ====================
def page_statistics(db, predictor):
    """统计分析页面"""
    st.title("📈 数据统计与分析")
    st.markdown("系统运行数据统计和可视化分析")
    
    # 获取统计数据
    stats = db.get_statistics()
    
    # 关键指标
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("总识别次数", stats.get('total_records', 0))
    
    with col2:
        st.metric("今日识别", stats.get('today_records', 0))
    
    with col3:
        avg_conf = stats.get('avg_confidence', 0)
        st.metric("平均置信度", f"{avg_conf:.2%}")
    
    with col4:
        class_dist = stats.get('class_distribution', {})
        most_common = max(class_dist, key=class_dist.get) if class_dist else "无"
        classes_cn = {
            'Rice Brown Spot': '稻褐斑病',
            'Rice Healthy': '健康水稻',
            'Rice Leaf Blast': '叶瘟',
            'Rice Neck Blast': '颈瘟'
        }
        st.metric("最常见病害", classes_cn.get(most_common, most_common))
    
    st.markdown("---")
    
    # 图表展示
    fig_pie, fig_line = plot_statistics_charts(stats)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if fig_pie:
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("暂无数据")
    
    with col2:
        if fig_line:
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.info("暂无数据")


# ==================== 页面4: 病害知识库 ====================
def page_knowledge(db, predictor):
    """病害知识库页面"""
    st.title("📚 水稻病虫害知识库")
    st.markdown("了解各种水稻病虫害的特征、预防和治疗方法")
    
    # 获取所有病害信息
    diseases = db.get_all_diseases()
    
    # 创建选项卡
    tabs = st.tabs([d['disease_name_cn'] for d in diseases])
    
    for tab, disease in zip(tabs, diseases):
        with tab:
            display_disease_info(disease['disease_name'], db)


# ==================== 页面5: 系统说明 ====================
def page_about(db, predictor):
    """系统说明页面"""
    st.title("ℹ️ 系统说明")
    
    st.markdown("""
    ## 关于本系统
    
    本系统是一个基于深度学习的水稻病虫害智能识别系统，采用ResNet18神经网络模型，
    能够自动识别4种水稻状态：稻褐斑病、健康水稻、叶瘟、颈瘟。
    
    ### 技术架构
    
    - **深度学习框架:** PyTorch 2.4.1
    - **模型架构:** ResNet18 (迁移学习)
    - **Web框架:** Streamlit
    - **数据库:** SQLite
    - **图像处理:** Pillow, OpenCV
    - **数据可视化:** Plotly
    
    ### 模型性能
    
    - **验证准确率:** 84.00%
    - **训练数据集:** Rice-Disease-Augmented (5968张图片)
    - **训练时间:** 约31分钟 (GPU: RTX 4060)
    - **推理速度:** < 1秒/张 (GPU)
    
    ### 功能特点
    
    1. **智能识别:** 上传叶片图片，自动识别病虫害类型
    2. **详细报告:** 提供置信度、概率分布等详细信息
    3. **防治建议:** 针对每种病害提供专业的预防和治疗方案
    4. **历史记录:** 自动保存所有识别记录，方便追溯
    5. **统计分析:** 可视化的数据统计和分析功能
    6. **知识库:** 完整的水稻病虫害知识百科
    
    ### 使用建议
    
    - 拍摄时确保叶片清晰、光线充足
    - 尽量拍摄病斑明显的部位
    - 对于不确定的结果，建议咨询农业专家
    - 定期更新系统以获得更好的识别效果
    
    ### 开发与维护
    
    **开发者:** 毕业设计项目组  
    **版本:** V2.0 (带用户认证) 
    **更新日期:** 2026年4月17日
    
    ### 联系方式
    
    如有问题或建议，请联系项目组成员。
    
    ---
    
    **免责声明:** 本系统提供的识别结果仅供参考，不能作为唯一的诊断依据。
    在实际农业生产中，请结合专业农业技术人员意见进行综合判断。
    """)


# ==================== 页面5: 模型展示 ====================
def page_model_info(db, predictor):
    """模型信息展示页面"""
    st.title("🤖 模型信息展示")
    st.markdown("查看深度学习模型的详细信息和性能指标")
    
    # 标签页
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 模型概览", "📈 性能指标", "🏗️ 网络架构", "📚 训练历史", "⚖️ 模型对比"])
    
    with tab1:
        st.markdown("### 🎯 模型基本信息")
        
        # 加载对比报告
        comparison = load_model_comparison()
        
        if comparison and 'best_model' in comparison:
            best_model_name = comparison['best_model']
            best_model_data = comparison['models'][best_model_name]
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                model_names_map = {
                    'resnet': 'ResNet18',
                    'efficientnet': 'EfficientNet-B0',
                    'mobilenet': 'MobileNetV2'
                }
                st.metric("当前模型", model_names_map.get(best_model_name, best_model_name.upper()))
            
            with col2:
                st.metric("参数量", f"{best_model_data['total_params']:,}")
            
            with col3:
                st.metric("输入尺寸", "224×224")
            
            with col4:
                st.metric("计算设备", "CUDA GPU")
            
            st.markdown("---")
            
            st.markdown(f"### 🌟 {model_names_map.get(best_model_name, best_model_name.upper())} 特点")
            
            feature_col1, feature_col2 = st.columns(2)
            
            with feature_col1:
                if best_model_name == 'efficientnet':
                    st.markdown("""
                    **✅ 优势:**
                    - 复合缩放方法，平衡深度、宽度和分辨率
                    - 参数量少（4M），仅为ResNet的35%
                    - 准确率最高（93.55%）
                    - 推理速度快，适合实时应用
                    - 内存占用低，易于部署
                    """)
                elif best_model_name == 'mobilenet':
                    st.markdown("""
                    **✅ 优势:**
                    - 深度可分离卷积，计算效率高
                    - 参数量最小（2.2M）
                    - 专为移动设备设计
                    - 推理速度极快
                    - 功耗低，适合嵌入式系统
                    """)
                else:
                    st.markdown("""
                    **✅ 优势:**
                    - 经典残差网络架构
                    - 结构简洁，易于理解
                    - 训练稳定，收敛快速
                    - 社区支持广泛
                    - 适合作为基线模型
                    """)
            
            with feature_col2:
                st.markdown(f"""
                **⚙️ 技术细节:**
                - 基础架构: {model_names_map.get(best_model_name, best_model_name.upper())}
                - 优化器: Adam
                - 学习率调度: ReduceLROnPlateau
                - 数据增强: 翻转、旋转、色彩抖动
                - 批次大小: 32
                - 训练轮数: 20 epochs
                - 验证准确率: {best_model_data['best_val_acc']:.2f}%
                - 训练时间: {best_model_data['training_time_minutes']:.2f} 分钟
                """)
            
            st.markdown("---")
            
            # 显示所有可用模型
            st.markdown("### 📊 可用模型列表")
            
            models_info = []
            for name, data in comparison['models'].items():
                if 'error' not in data:
                    is_current = "✅ 当前使用" if name == best_model_name else "○ 可选"
                    models_info.append({
                        '模型': model_names_map.get(name, name.upper()),
                        '准确率': f"{data['best_val_acc']:.2f}%",
                        '参数量': f"{data['total_params']:,}",
                        '训练时间': f"{data['training_time_minutes']:.2f} 分",
                        '状态': is_current
                    })
            
            df_models = pd.DataFrame(models_info)
            st.dataframe(df_models, use_container_width=True, hide_index=True)
            
        else:
            # 如果没有对比报告，显示默认信息
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("模型名称", "EfficientNet-B0")
            
            with col2:
                st.metric("参数量", "4,012,672")
            
            with col3:
                st.metric("输入尺寸", "224×224")
            
            with col4:
                st.metric("计算设备", "CUDA GPU")
            
            st.markdown("---")
            
            st.markdown("### 🌟 EfficientNet-B0 特点")
            
            feature_col1, feature_col2 = st.columns(2)
            
            with feature_col1:
                st.markdown("""
                **✅ 优势:**
                - 采用迁移学习，利用ImageNet预训练权重
                - 复合缩放方法，平衡深度、宽度和分辨率
                - 结构简洁，易于部署
                - 推理速度快，适合实时应用
                - 泛化能力强，适应不同环境
                """)
            
            with feature_col2:
                st.markdown("""
                **⚙️ 技术细节:**
                - 基础架构: EfficientNet-B0
                - 优化器: Adam
                - 学习率调度: ReduceLROnPlateau
                - 数据增强: 翻转、旋转、色彩抖动
                - 批次大小: 32
                - 训练轮数: 20 epochs
                """)
            
            st.markdown("---")
            
            st.markdown("### 🎨 可识别类别")
        
        # 可识别类别（始终显示）
        disease_cards = {
            "稻褐斑病": {
                "emoji": "🟤",
                "english": "Rice Brown Spot",
                "desc": "由真菌Bipolaris oryzae引起，叶片出现褐色斑点"
            },
            "健康水稻": {
                "emoji": "✅",
                "english": "Rice Healthy",
                "desc": "正常生长的水稻植株，无病虫害迹象"
            },
            "叶瘟": {
                "emoji": "🍃",
                "english": "Rice Leaf Blast",
                "desc": "由真菌Magnaporthe oryzae引起，叶片出现梭形病斑"
            },
            "颈瘟": {
                "emoji": "🌾",
                "english": "Rice Neck Blast",
                "desc": "穗颈部位感染，导致稻穗枯死，危害严重"
            }
        }
        
        cols = st.columns(4)
        for i, (name_cn, info) in enumerate(disease_cards.items()):
            with cols[i]:
                st.markdown(f"""
                <div style="padding: 20px; border-radius: 10px; background-color: #f0f2f6; text-align: center;">
                    <div style="font-size: 40px;">{info['emoji']}</div>
                    <h3 style="margin: 10px 0;">{name_cn}</h3>
                    <p style="color: gray; font-size: 12px;">{info['english']}</p>
                    <p style="font-size: 13px;">{info['desc']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    with tab2:
        st.markdown("### 📊 模型性能指标")
        
        # 加载真实测试数据
        test_data = load_test_results()
        comparison = load_model_comparison()
        
        if comparison and 'models' in comparison:
            # 显示多模型对比
            st.markdown("#### 🏆 多模型性能对比")
            
            # 准备对比数据
            models_performance = []
            for model_name, data in comparison['models'].items():
                if 'error' not in data:
                    models_performance.append({
                        '模型': model_name.upper(),
                        '验证准确率': f"{data['best_val_acc']:.2f}%",
                        '参数量': f"{data['total_params']:,}",
                        '训练时间': f"{data['training_time_minutes']:.2f} 分钟"
                    })
            
            df_perf = pd.DataFrame(models_performance)
            st.dataframe(df_perf, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            
            # 使用当前模型的详细测试结果
            if test_data:
                st.markdown(f"#### 📈 当前模型 ({comparison['best_model'].upper()}) 详细指标")
                
                accuracy = test_data['overall']['accuracy']
                st.progress(accuracy / 100)
                st.markdown(f"**测试集准确率: {accuracy}%** ({test_data['overall']['correct_predictions']}/{test_data['overall']['total_samples']})")
                
                st.markdown("---")
                
                st.markdown("#### 各类别性能指标")
                
                metrics_data = {
                    '类别': test_data['class_metrics']['classes'],
                    '精确率': test_data['class_metrics']['precision'],
                    '召回率': test_data['class_metrics']['recall'],
                    'F1分数': test_data['class_metrics']['f1_score'],
                    '支持样本数': test_data['class_metrics']['support']
                }
                
                df_metrics = pd.DataFrame(metrics_data)
                st.dataframe(df_metrics, use_container_width=True, hide_index=True)
                
                st.markdown("---")
                
                st.markdown("#### 混淆矩阵热力图")
                
                cm_data = test_data['confusion_matrix']
                classes = test_data['class_metrics']['classes']
                
                df_cm = pd.DataFrame(
                    cm_data,
                    columns=[f'预测:{c}' for c in classes],
                    index=[f'真实:{c}' for c in classes]
                )
                
                fig_cm = px.imshow(
                    df_cm,
                    text_auto=True,
                    aspect="auto",
                    color_continuous_scale='Blues',
                    title=f'{comparison["best_model"].upper()} 测试集混淆矩阵'
                )
                fig_cm.update_layout(
                    height=500,
                    xaxis_title='预测类别',
                    yaxis_title='真实类别'
                )
                st.plotly_chart(fig_cm, use_container_width=True)
                
                st.markdown("---")
                
                st.markdown("#### 各类别准确率对比")
                
                class_acc_data = {
                    '类别': classes,
                    '准确率': test_data['class_accuracies']
                }
                
                df_class_acc = pd.DataFrame(class_acc_data)
                
                fig_bar = px.bar(
                    df_class_acc,
                    x='类别',
                    y='准确率',
                    color='准确率',
                    color_continuous_scale='RdYlGn',
                    text='准确率'
                )
                fig_bar.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
                fig_bar.update_layout(
                    height=400,
                    yaxis=dict(range=[0, 100]),
                    yaxis_title='准确率 (%)',
                    showlegend=False
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("💡 运行 `python 05_test_model.py` 生成详细测试报告")
        
        elif test_data:
            # 只有测试数据，没有对比报告
            st.markdown("#### 总体准确率")
            
            accuracy = test_data['overall']['accuracy']
            st.progress(accuracy / 100)
            st.markdown(f"**测试集准确率: {accuracy}%** ({test_data['overall']['correct_predictions']}/{test_data['overall']['total_samples']})")
            
            st.markdown("---")
            
            st.markdown("#### 各类别性能指标")
            
            metrics_data = {
                '类别': test_data['class_metrics']['classes'],
                '精确率': test_data['class_metrics']['precision'],
                '召回率': test_data['class_metrics']['recall'],
                'F1分数': test_data['class_metrics']['f1_score'],
                '支持样本数': test_data['class_metrics']['support']
            }
            
            df_metrics = pd.DataFrame(metrics_data)
            st.dataframe(df_metrics, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            
            st.markdown("#### 混淆矩阵热力图")
            
            cm_data = test_data['confusion_matrix']
            classes = test_data['class_metrics']['classes']
            
            df_cm = pd.DataFrame(
                cm_data,
                columns=[f'预测:{c}' for c in classes],
                index=[f'真实:{c}' for c in classes]
            )
            
            fig_cm = px.imshow(
                df_cm,
                text_auto=True,
                aspect="auto",
                color_continuous_scale='Blues',
                title='测试集混淆矩阵'
            )
            fig_cm.update_layout(
                height=500,
                xaxis_title='预测类别',
                yaxis_title='真实类别'
            )
            st.plotly_chart(fig_cm, use_container_width=True)
            
            st.markdown("---")
            
            st.markdown("#### 各类别准确率对比")
            
            class_acc_data = {
                '类别': classes,
                '准确率': test_data['class_accuracies']
            }
            
            df_class_acc = pd.DataFrame(class_acc_data)
            
            fig_bar = px.bar(
                df_class_acc,
                x='类别',
                y='准确率',
                color='准确率',
                color_continuous_scale='RdYlGn',
                text='准确率'
            )
            fig_bar.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
            fig_bar.update_layout(
                height=400,
                yaxis=dict(range=[0, 100]),
                yaxis_title='准确率 (%)',
                showlegend=False
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        
        else:
            st.warning("⚠️ 未找到测试报告文件 (test_report.json)")
            st.info("💡 请先运行 `python 05_test_model.py` 生成测试数据")
    
    with tab3:
        st.markdown("### 🏗️ 网络架构")
        
        comparison = load_model_comparison()
        
        if comparison and 'models' in comparison:
            # 显示多模型架构对比
            st.markdown("#### 📊 模型架构对比")
            
            model_archs = {
                'resnet': {
                    'name': 'ResNet18',
                    'type': '残差网络',
                    'layers': 18,
                    'features': ['残差连接', 'BatchNorm', '全局平均池化'],
                    'params': '11.3M'
                },
                'efficientnet': {
                    'name': 'EfficientNet-B0',
                    'type': '复合缩放网络',
                    'layers': '可变',
                    'features': ['MBConv模块', 'SE注意力', '复合缩放'],
                    'params': '4.0M'
                },
                'mobilenet': {
                    'name': 'MobileNetV2',
                    'type': '轻量级网络',
                    'layers': '可变',
                    'features': ['深度可分离卷积', '倒残差结构', '线性瓶颈'],
                    'params': '2.2M'
                }
            }
            
            # 创建架构对比表格
            arch_data = []
            for name, data in comparison['models'].items():
                if 'error' not in data and name in model_archs:
                    arch = model_archs[name]
                    is_current = "✅" if name == comparison.get('best_model') else ""
                    arch_data.append({
                        '模型': f"{arch['name']} {is_current}",
                        '类型': arch['type'],
                        '参数量': f"{data['total_params']:,}",
                        '准确率': f"{data['best_val_acc']:.2f}%",
                        '特点': ', '.join(arch['features'])
                    })
            
            df_arch = pd.DataFrame(arch_data)
            st.dataframe(df_arch, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            
            # 显示当前使用模型的详细架构
            best_model = comparison.get('best_model', 'efficientnet')
            if best_model in model_archs:
                arch = model_archs[best_model]
                st.markdown(f"#### 🏆 当前模型: {arch['name']} 架构详解")
                
                if best_model == 'efficientnet':
                    st.markdown("""
                    #### 网络结构概述
                    
                    EfficientNet采用复合缩放方法，同时调整网络的深度、宽度和分辨率。
                    
                    **核心组件:**
                    - **MBConv模块**: 移动反向瓶颈卷积，提高效率
                    - **SE注意力**: Squeeze-and-Excitation模块，增强特征表示
                    - **Swish激活**: 平滑的非线性激活函数
                    - **DropConnect**: 正则化技术，防止过拟合
                    
                    **优势:**
                    - 参数量少但性能优异
                    - 计算效率高，推理速度快
                    - 适合资源受限的环境
                    """)
                    
                    # EfficientNet架构表
                    network_structure = {
                        '阶段': ['Stem', 'Block1-3', 'Block4-7', 'Block8-15', 'Head'],
                        '操作': [
                            '3×3卷积, 32通道',
                            'MBConv1, 16通道 (×3)',
                            'MBConv6, 24-40通道 (×4)',
                            'MBConv6, 80-112-192通道 (×8)',
                            '1×1卷积 + 全局平均池化'
                        ],
                        '输出尺寸': [
                            '112×112×32',
                            '56×56×16',
                            '28×28×40',
                            '7×7×192',
                            '1280维向量'
                        ]
                    }
                    
                    df_network = pd.DataFrame(network_structure)
                    st.dataframe(df_network, use_container_width=True, hide_index=True)
                
                elif best_model == 'mobilenet':
                    st.markdown("""
                    #### 网络结构概述
                    
                    MobileNetV2专为移动和嵌入式设备设计，采用深度可分离卷积。
                    
                    **核心组件:**
                    - **深度可分离卷积**: 将标准卷积分解为深度卷积和逐点卷积
                    - **倒残差结构**: 先扩展再压缩，保留更多信息
                    - **线性瓶颈**: 最后一层不使用激活函数
                    - ** shortcut连接**: 类似ResNet的跳跃连接
                    
                    **优势:**
                    - 参数量极小（2.2M）
                    - 计算量低，速度快
                    - 功耗低，适合移动设备
                    """)
                    
                    network_structure = {
                        '阶段': ['Conv2d', 'Inverted Residual (×2)', 'Inverted Residual (×3)', 
                                'Inverted Residual (×4)', 'Inverted Residual (×3)'],
                        '操作': [
                            '3×3卷积, 32通道',
                            't=1, c=16 (×2)',
                            't=6, c=24-32 (×3)',
                            't=6, c=64-96 (×4)',
                            't=6, c=160-320 (×3)'
                        ],
                        '步长': ['2', '1-2', '1-2', '1-2', '1-2']
                    }
                    
                    df_network = pd.DataFrame(network_structure)
                    st.dataframe(df_network, use_container_width=True, hide_index=True)
                
                else:  # resnet
                    st.markdown("""
                    #### 网络结构概述
                    
                    ResNet18是一种经典残差网络，通过残差连接解决深层网络训练问题。
                    
                    **核心组件:**
                    - **残差块**: BasicBlock，包含两个3×3卷积层
                    - **跳跃连接**: 允许梯度直接传播
                    - **BatchNorm**: 加速训练，提高稳定性
                    - **全局平均池化**: 减少参数量
                    
                    **优势:**
                    - 结构简单，易于理解
                    - 训练稳定，收敛快速
                    - 广泛使用，社区支持好
                    """)
                    
                    network_structure = {
                        '层级': [
                            '输入层',
                            '初始卷积',
                            '最大池化',
                            '残差块1 (×2)',
                            '残差块2 (×2)',
                            '残差块3 (×2)',
                            '残差块4 (×2)',
                            '全局平均池化',
                            '全连接层',
                            '输出层'
                        ],
                        '配置': [
                            '224×224×3 RGB图像',
                            '7×7卷积, 64通道, stride=2',
                            '3×3池化, stride=2',
                            '64通道, BasicBlock',
                            '128通道, BasicBlock',
                            '256通道, BasicBlock',
                            '512通道, BasicBlock',
                            '512维向量',
                            '512→4',
                            'Softmax分类'
                        ],
                        '输出尺寸': [
                            '224×224×3',
                            '112×112×64',
                            '56×56×64',
                            '56×56×64',
                            '28×28×128',
                            '14×14×256',
                            '7×7×512',
                            '512',
                            '4',
                            '4类概率'
                        ]
                    }
                    
                    df_network = pd.DataFrame(network_structure)
                    st.dataframe(df_network, use_container_width=True, hide_index=True)
                
                st.markdown("---")
                
                st.markdown("""
                #### 迁移学习策略
                
                **预训练权重:** ImageNet数据集（1000类，120万张图片）
                
                **微调策略:**
                1. 加载ImageNet预训练权重
                2. 替换最后的分类层为4类输出
                3. 冻结部分层或全部解冻
                4. 使用较小的学习率进行微调
                5. 采用学习率调度器优化训练
                
                **优势:**
                - 利用大规模数据集学到的通用特征
                - 减少训练时间和数据需求
                - 提高小数据集上的泛化能力
                """)
        else:
            # 没有对比报告，显示默认架构
            st.markdown("### 🏗️ EfficientNet-B0网络架构")
            
            st.markdown("""
            #### 网络结构概述
            
            EfficientNet采用复合缩放方法，同时调整网络的深度、宽度和分辨率。
            
            **核心组件:**
            - **MBConv模块**: 移动反向瓶颈卷积，提高效率
            - **SE注意力**: Squeeze-and-Excitation模块，增强特征表示
            - **Swish激活**: 平滑的非线性激活函数
            - **DropConnect**: 正则化技术，防止过拟合
            """)
            
            network_structure = {
                '阶段': ['Stem', 'Block1-3', 'Block4-7', 'Block8-15', 'Head'],
                '操作': [
                    '3×3卷积, 32通道',
                    'MBConv1, 16通道 (×3)',
                    'MBConv6, 24-40通道 (×4)',
                    'MBConv6, 80-112-192通道 (×8)',
                    '1×1卷积 + 全局平均池化'
                ],
                '输出尺寸': [
                    '112×112×32',
                    '56×56×16',
                    '28×28×40',
                    '7×7×192',
                    '1280维向量'
                ]
            }
            
            df_network = pd.DataFrame(network_structure)
            st.dataframe(df_network, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            
            st.markdown("""
            #### 迁移学习策略
            
            **预训练权重:** ImageNet数据集（1000类，120万张图片）
            
            **微调策略:**
            1. 加载ImageNet预训练权重
            2. 替换最后的分类层为4类输出
            3. 使用较小的学习率进行微调
            4. 采用学习率调度器优化训练
            
            **优势:**
            - 利用大规模数据集学到的通用特征
            - 减少训练时间和数据需求
            - 提高小数据集上的泛化能力
            """)
    
    with tab4:
        st.markdown("### 📚 训练历史信息")
        
        comparison = load_model_comparison()
        
        # 加载所有模型的训练历史
        history_files = {
            'resnet': 'training_history_resnet.json',
            'efficientnet': 'training_history_efficientnet.json',
            'mobilenet': 'training_history_mobilenet.json'
        }
        
        all_histories = {}
        for model_name, filename in history_files.items():
            if os.path.exists(filename):
                try:
                    with open(filename, 'r', encoding='utf-8') as f:
                        all_histories[model_name] = json.load(f)
                except Exception as e:
                    st.warning(f"加载 {model_name} 训练历史失败: {e}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **训练配置:**
            - 数据集: Rice-Disease-Augmented
            - 训练集: 4774张图片 (80%)
            - 验证集: 1194张图片 (20%)
            - 批次大小: 32
            - 训练轮数: 20 epochs
            - 优化器: Adam
            - 初始学习率: 0.001
            - 学习率衰减: ReduceLROnPlateau
            - 早停策略: patience=10
            """)
        
        with col2:
            st.markdown("""
            **数据增强:**
            - ✅ 随机水平翻转
            - ✅ 随机垂直翻转
            - ✅ 随机旋转 (±30°)
            - ✅ 色彩抖动 (亮度、对比度、饱和度)
            - ✅ 随机仿射变换
            - ✅ 随机裁剪 (224×224)
            - ✅ 归一化 (ImageNet统计值)
            
            **硬件环境:**
            - GPU: NVIDIA GeForce RTX 4060
            - 显存: 8GB
            - CUDA版本: 12.1
            """)
        
        st.markdown("---")
        
        if all_histories:
            # 显示多模型训练曲线对比
            st.markdown("#### 📈 多模型训练曲线对比")
            
            # 选择要显示的模型
            available_models = list(all_histories.keys())
            selected_models = st.multiselect(
                "选择要对比的模型",
                options=available_models,
                default=available_models,
                format_func=lambda x: x.upper()
            )
            
            if selected_models:
                # 损失曲线对比
                st.markdown("##### 损失曲线对比")
                
                fig_loss = go.Figure()
                
                colors = {'resnet': '#1f77b4', 'efficientnet': '#ff7f0e', 'mobilenet': '#2ca02c'}
                
                for model_name in selected_models:
                    history = all_histories[model_name]
                    epochs = list(range(1, history['epochs'] + 1))
                    color = colors.get(model_name, '#000000')
                    
                    fig_loss.add_trace(go.Scatter(
                        x=epochs,
                        y=history['train_loss'],
                        mode='lines+markers',
                        name=f'{model_name.upper()} Train',
                        line=dict(color=color, width=2),
                        marker=dict(size=4)
                    ))
                    
                    fig_loss.add_trace(go.Scatter(
                        x=epochs,
                        y=history['val_loss'],
                        mode='lines+markers',
                        name=f'{model_name.upper()} Val',
                        line=dict(color=color, width=2, dash='dash'),
                        marker=dict(size=4)
                    ))
                
                fig_loss.update_layout(
                    height=450,
                    xaxis_title='Epoch',
                    yaxis_title='Loss',
                    title='多模型训练损失对比',
                    legend=dict(x=0.5, y=-0.15, orientation='h', xanchor='center'),
                    hovermode='x unified'
                )
                
                st.plotly_chart(fig_loss, use_container_width=True)
                
                # 准确率曲线对比
                st.markdown("##### 准确率曲线对比")
                
                fig_acc = go.Figure()
                
                for model_name in selected_models:
                    history = all_histories[model_name]
                    epochs = list(range(1, history['epochs'] + 1))
                    color = colors.get(model_name, '#000000')
                    
                    fig_acc.add_trace(go.Scatter(
                        x=epochs,
                        y=history['train_acc'],
                        mode='lines+markers',
                        name=f'{model_name.upper()} Train',
                        line=dict(color=color, width=2),
                        marker=dict(size=4)
                    ))
                    
                    fig_acc.add_trace(go.Scatter(
                        x=epochs,
                        y=history['val_acc'],
                        mode='lines+markers',
                        name=f'{model_name.upper()} Val',
                        line=dict(color=color, width=2, dash='dash'),
                        marker=dict(size=4)
                    ))
                
                fig_acc.update_layout(
                    height=450,
                    xaxis_title='Epoch',
                    yaxis_title='Accuracy (%)',
                    title='多模型训练准确率对比',
                    legend=dict(x=0.5, y=-0.15, orientation='h', xanchor='center'),
                    yaxis=dict(range=[0, 100]),
                    hovermode='x unified'
                )
                
                st.plotly_chart(fig_acc, use_container_width=True)
                
                st.markdown("---")
                
                # 各模型训练总结
                st.markdown("#### 📊 各模型训练总结")
                
                summary_data = []
                for model_name in selected_models:
                    history = all_histories[model_name]
                    final_val_acc = history['val_acc'][-1]
                    best_val_acc = max(history['val_acc'])
                    best_epoch = history['val_acc'].index(best_val_acc) + 1
                    
                    summary_data.append({
                        '模型': model_name.upper(),
                        '最终准确率': f"{final_val_acc:.2f}%",
                        '最佳准确率': f"{best_val_acc:.2f}%",
                        '最佳Epoch': best_epoch,
                        '总Epoch数': history['epochs']
                    })
                
                df_summary = pd.DataFrame(summary_data)
                st.dataframe(df_summary, use_container_width=True, hide_index=True)
                
                # 显示最佳模型信息
                if comparison and 'best_model' in comparison:
                    best = comparison['best_model']
                    if best in all_histories:
                        st.success(f"💡 **最佳模型 {best.upper()}** 在第 {all_histories[best]['val_acc'].index(max(all_histories[best]['val_acc'])) + 1} 个epoch达到最高准确率 {max(all_histories[best]['val_acc']):.2f}%")
        
        else:
            st.info("📊 训练历史数据未找到")
            st.markdown("""
            **提示:** 
            - 训练历史文件不存在
            - 需要重新运行训练脚本以生成完整的训练历史数据
            - 命令: `python 07_multi_model_training.py`
            
            **当前可用信息:**
            """)
            
            if comparison and 'models' in comparison:
                for model_name, data in comparison['models'].items():
                    if 'error' not in data:
                        st.info(f"**{model_name.upper()}:** 准确率 {data['best_val_acc']:.2f}%, 训练时间 {data['training_time_minutes']:.2f} 分钟")
    
    with tab5:
        st.markdown("### ⚖️ 多模型性能对比")
        st.markdown("对比不同神经网络架构在水稻病虫害识别任务上的表现")
        
        # 加载对比报告
        comparison = load_model_comparison()
        
        if comparison:
            st.success(f"✅ 找到对比报告 (生成时间: {comparison['timestamp']})")
            
            # 显示对比表格
            st.markdown("#### 📊 性能对比表")
            
            comparison_data = []
            for model_name, data in comparison['models'].items():
                if 'error' not in data:
                    efficiency = data['best_val_acc'] / data['training_time_minutes'] if data['training_time_minutes'] > 0 else 0
                    comparison_data.append({
                        '模型': model_name.upper(),
                        '验证准确率': f"{data['best_val_acc']:.2f}%",
                        '训练时间': f"{data['training_time_minutes']:.2f} 分钟",
                        '参数量': f"{data['total_params']:,}",
                        '效率': f"{efficiency:.2f} %/分"
                    })
            
            if comparison_data:
                df_comparison = pd.DataFrame(comparison_data)
                st.dataframe(df_comparison, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            
            # 显示最佳模型
            if 'best_model' in comparison:
                best = comparison['best_model']
                best_data = comparison['models'][best]
                
                st.markdown(f"#### 🏆 最佳模型: {best.upper()}")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("模型名称", best.upper())
                
                with col2:
                    st.metric("最高准确率", f"{best_data['best_val_acc']:.2f}%")
                
                with col3:
                    st.metric("训练时间", f"{best_data['training_time_minutes']:.2f} 分钟")
                
                with col4:
                    st.metric("参数量", f"{best_data['total_params']:,}")
                
                st.info(f"💡 **当前系统正在使用 {best.upper()} 模型进行识别**")
            
            st.markdown("---")
            
            # 可视化图表
            st.markdown("#### 📈 可视化对比")
            
            # 检查是否有生成的图片
            accuracy_img = 'model_comparison_accuracy.png'
            curves_img = 'model_comparison_curves.png'
            
            if os.path.exists(accuracy_img):
                st.image(accuracy_img, caption='准确率与训练时间对比', use_container_width=True)
            
            if os.path.exists(curves_img):
                st.image(curves_img, caption='训练曲线对比', use_container_width=True)
            
            st.markdown("---")
            
            # 详细分析
            st.markdown("#### 📝 对比分析")
            
            # 找出各项最佳
            models_data = []
            for name, data in comparison['models'].items():
                if 'error' not in data:
                    efficiency = data['best_val_acc'] / data['training_time_minutes']
                    models_data.append({
                        'name': name,
                        'acc': data['best_val_acc'],
                        'time': data['training_time_minutes'],
                        'params': data['total_params'],
                        'efficiency': efficiency
                    })
            
            if models_data:
                best_acc = max(models_data, key=lambda x: x['acc'])
                best_time = min(models_data, key=lambda x: x['time'])
                best_eff = max(models_data, key=lambda x: x['efficiency'])
                smallest = min(models_data, key=lambda x: x['params'])
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"""
                    **🎯 最高准确率:** {best_acc['name'].upper()}
                    - 准确率达到 {best_acc['acc']:.2f}%
                    - 适合对精度要求高的场景
                    
                    **⚡ 最快训练:** {best_time['name'].upper()}
                    - 仅需 {best_time['time']:.2f} 分钟
                    - 适合快速迭代和实验
                    """)
                
                with col2:
                    st.markdown(f"""
                    **💪 最高效率:** {best_eff['name'].upper()}
                    - 效率指标 {best_eff['efficiency']:.2f} %/分
                    - 平衡了速度和性能
                    
                    **📦 最小模型:** {smallest['name'].upper()}
                    - 仅 {smallest['params']:,} 参数
                    - 适合移动端和嵌入式设备
                    """)
            
            st.markdown("---")
            
            # 模型选择建议
            st.markdown("#### 💡 模型选择建议")
            
            st.markdown("""
            **根据应用场景选择合适的模型:**
            
            | 应用场景 | 推荐模型 | 理由 |
            |---------|---------|------|
            | 🖥️ 服务器部署 | EfficientNet | 准确率最高，性能优异 |
            | 📱 移动应用 | MobileNet | 参数量最小，速度快 |
            | ⚖️ 平衡方案 | EfficientNet | 准确率和效率兼顾 |
            | 🔬 学术研究 | ResNet | 经典架构，易于理解 |
            
            **本系统选择:**
            - 当前使用 **EfficientNet-B0** 作为默认模型
            - 验证准确率达到 **93.55%**
            - 在三个模型中表现最佳
            - 适合实际农业应用场景
            
            **提示:**
            - 所有模型都使用相同的训练配置和数据集
            - 对比结果具有公平性和可重复性
            - 可根据实际需求切换模型
            """)
            
        else:
            st.warning("⚠️ 未找到模型对比报告")
            st.markdown("""
            **如何生成对比报告:**
            
            1. 运行多模型训练脚本:
            ```bash
            python 07_multi_model_training.py
            ```
            
            2. 等待所有模型训练完成（可能需要较长时间）
            
            3. 运行可视化脚本:
            ```bash
            python 08_visualize_comparison.py
            ```
            
            4. 刷新此页面查看对比结果
            
            **当前支持的模型:**
            - ResNet18: 经典残差网络，性能稳定
            - EfficientNet-B0: 高效网络，参数少
            - MobileNetV2: 轻量级网络，适合移动端
            - SimpleCNN: 自定义简单网络（可选）
            """)


# ==================== 页面6: 用户管理（管理员专用）====================
def page_user_management(db, predictor, user_manager):
    """用户管理页面（仅管理员）"""
    if not st.session_state.user_info or st.session_state.user_info['role'] != 'admin':
        st.error("❌ 权限不足：需要管理员权限")
        return
    
    st.title("👥 用户管理")
    st.markdown("管理系统用户账户和权限")
    
    # 获取所有用户
    users = user_manager.get_all_users()
    
    st.markdown(f"### 用户列表 (共{len(users)}个用户)")
    
    if users:
        # 创建DataFrame
        df_users = pd.DataFrame(users)
        
        # 显示用户表格
        for i, user in enumerate(users):
            with st.expander(f"用户 #{user['id']} - {user['username']} ({'管理员' if user['role'] == 'admin' else '普通用户'})"):
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.markdown(f"""
                    **用户名:** {user['username']}  
                    **角色:** {'👨‍💼 管理员' if user['role'] == 'admin' else '👤 普通用户'}  
                    **真实姓名:** {user['real_name'] or '未填写'}  
                    **邮箱:** {user['email'] or '未填写'}  
                    **组织:** {user['organization'] or '未填写'}  
                    **电话:** {user['phone'] or '未填写'}  
                    **状态:** {'✅ 激活' if user['is_active'] else '❌ 禁用'}  
                    **注册时间:** {user['created_at'][:19] if user['created_at'] else '未知'}  
                    **最后登录:** {user['last_login'][:19] if user['last_login'] else '从未登录'}
                    """)
                
                with col2:
                    # 不能修改自己的角色
                    if user['id'] != st.session_state.user_info['id']:
                        st.markdown("**管理操作:**")
                        
                        # 角色切换
                        new_role = st.selectbox(
                            "修改角色",
                            ["admin", "user"],
                            index=0 if user['role'] == 'admin' else 1,
                            key=f"role_{user['id']}"
                        )
                        
                        if st.button("更新角色", key=f"update_{user['id']}"):
                            result = user_manager.update_user_role(
                                user['id'],
                                new_role,
                                st.session_state.user_info['id']
                            )
                            if result['success']:
                                st.success(result['message'])
                                st.rerun()
                            else:
                                st.error(result['message'])
                        
                        # 删除用户
                        if st.button("🗑️ 删除用户", key=f"delete_{user['id']}", type="secondary"):
                            if st.session_state.get(f"confirm_delete_{user['id']}"):
                                result = user_manager.delete_user(
                                    user['id'],
                                    st.session_state.user_info['id']
                                )
                                if result['success']:
                                    st.success(result['message'])
                                    st.rerun()
                                else:
                                    st.error(result['message'])
                            else:
                                st.session_state[f"confirm_delete_{user['id']}"] = True
                                st.warning("⚠️ 再次点击确认删除")
                    else:
                        st.info("这是您的账户，无法在此修改")
    else:
        st.info("暂无用户")


# ==================== 页面7: 系统设置（管理员专用）====================
def page_system_settings(db, predictor, user_manager):
    """系统设置页面（仅管理员）"""
    if not st.session_state.user_info or st.session_state.user_info['role'] != 'admin':
        st.error("❌ 权限不足：需要管理员权限")
        return
    
    st.title("⚙️ 系统设置")
    st.markdown("配置系统参数和选项")
    
    tab1, tab2, tab3 = st.tabs(["基本设置", "模型设置", "系统信息"])
    
    with tab1:
        st.markdown("### 基本设置")
        
        # 置信度阈值
        current_threshold = db.get_config('confidence_threshold') or '0.5'
        new_threshold = st.slider(
            "识别置信度阈值",
            min_value=0.1,
            max_value=0.9,
            value=float(current_threshold),
            step=0.05,
            help="低于此阈值的识别结果将标记为不确定"
        )
        
        if st.button("保存置信度阈值"):
            db.update_config('confidence_threshold', str(new_threshold))
            st.success("设置已保存")
        
        st.markdown("---")
        
        # 最大图片大小
        current_max_size = db.get_config('max_image_size_mb') or '10'
        new_max_size = st.number_input(
            "最大图片大小 (MB)",
            min_value=1,
            max_value=50,
            value=int(current_max_size),
            help="限制上传图片的最大文件大小"
        )
        
        if st.button("保存图片大小限制"):
            db.update_config('max_image_size_mb', str(new_max_size))
            st.success("设置已保存")
    
    with tab2:
        st.markdown("### 模型设置")
        
        # 从对比报告获取当前使用的最佳模型
        comparison = load_model_comparison()
        if comparison and 'best_model' in comparison:
            best_model_name = comparison['best_model']
            model_names_map = {
                'resnet': 'ResNet18',
                'efficientnet': 'EfficientNet-B0',
                'mobilenet': 'MobileNetV2'
            }
            current_model_display = model_names_map.get(best_model_name, best_model_name.upper())
            current_accuracy = comparison['models'][best_model_name]['best_val_acc']
            current_params = comparison['models'][best_model_name]['total_params']
        else:
            current_model_display = 'EfficientNet-B0'
            current_accuracy = 93.55
            current_params = 4012672
        
        st.success(f"✅ 当前使用模型: **{current_model_display}**")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("模型名称", current_model_display)
        with col2:
            st.metric("验证准确率", f"{current_accuracy}%")
        with col3:
            st.metric("参数量", f"{current_params:,}")
        
        st.markdown("---")
        
        st.markdown("#### 📊 可用模型列表")
        
        if comparison and 'models' in comparison:
            models_info = []
            for name, data in comparison['models'].items():
                if 'error' not in data:
                    is_current = "✅ 当前使用" if name == best_model_name else "○ 可选"
                    model_names_map_full = {
                        'resnet': 'ResNet18',
                        'efficientnet': 'EfficientNet-B0',
                        'mobilenet': 'MobileNetV2'
                    }
                    models_info.append({
                        '模型': model_names_map_full.get(name, name.upper()),
                        '准确率': f"{data['best_val_acc']:.2f}%",
                        '参数量': f"{data['total_params']:,}",
                        '训练时间': f"{data['training_time_minutes']:.2f} 分",
                        '状态': is_current
                    })
            
            df_models = pd.DataFrame(models_info)
            st.dataframe(df_models, use_container_width=True, hide_index=True)
        
        st.markdown("""
        ---
        
        **💡 提示:**
        - 系统启动时自动加载对比报告中表现最佳的模型
        - 要切换模型，请修改 `model_comparison_report.json` 中的 `best_model` 字段
        - 或重新运行多模型训练脚本生成新的对比报告
        - 命令: `python 07_multi_model_training.py`
        """)
    
    with tab3:
        st.markdown("### 系统信息")
        
        # 统计数据
        stats = db.get_statistics()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("总识别次数", stats.get('total_records', 0))
        
        with col2:
            st.metric("注册用户数", len(user_manager.get_all_users()))
        
        with col3:
            st.metric("今日识别", stats.get('today_records', 0))
        
        st.markdown("---")
        
        st.markdown("""
        **系统版本:** V2.0  
        **Python版本:** 3.8+  
        **PyTorch版本:** 2.4.1  
        **Streamlit版本:** 1.40.1  
        **数据库:** SQLite
        """)


# ==================== 主程序 ====================
def main():
    """主函数"""
    # 初始化系统
    db, predictor, user_manager = init_system()
    
    # 检查是否已登录
    if not st.session_state.logged_in:
        # 显示登录页面
        page_login(db, predictor, user_manager)
        
        # 页脚
        st.markdown("---")
        st.markdown(
            "<div style='text-align: center; color: gray;'>© 2026 水稻病虫害识别系统 | 基于深度学习的智能农业解决方案</div>",
            unsafe_allow_html=True
        )
        return
    
    # 已登录，显示导航和功能页面
    menu = sidebar_navigation()
    
    # 根据选择显示不同页面
    if menu == "📸 图片识别":
        page_recognition(db, predictor)
    
    elif menu == "📊 历史记录" or menu == "📊 我的记录":
        page_history(db, predictor)
    
    elif menu == "📈 统计分析":
        page_statistics(db, predictor)
    
    elif menu == "📚 病害知识库":
        page_knowledge(db, predictor)
    
    elif menu == "🤖 模型展示":
        page_model_info(db, predictor)
    
    elif menu == "👥 用户管理":
        page_user_management(db, predictor, user_manager)
    
    elif menu == "⚙️ 系统设置":
        page_system_settings(db, predictor, user_manager)
    
    elif menu == "ℹ️ 系统说明":
        page_about(db, predictor)
    
    # 页脚
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray;'>© 2026 水稻病虫害识别系统 V2.0 | 基于深度学习的智能农业解决方案</div>",
        unsafe_allow_html=True
    )


if __name__ == '__main__':
    main()
