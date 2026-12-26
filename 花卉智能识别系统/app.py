# app.py
# -*- coding: utf-8 -*-
"""
基于 ResNet50 的花卉分类系统 - Streamlit Web 应用
毕业设计演示系统
"""

import streamlit as st
from PIL import Image
import hashlib
import pandas as pd
from datetime import datetime
import io
import warnings
import logging
from pathlib import Path

# 抑制 PyTorch 警告
warnings.filterwarnings('ignore', message='.*Examining the path of torch.classes.*')
logging.getLogger('torch').setLevel(logging.ERROR)

# 导入自定义模块
from db_utils import (
    authenticate_user, get_user_by_id, get_all_flowers, get_flower_by_id,
    search_flowers, get_all_models, save_recognition_log, log_system_action,
    get_user_recognition_history, get_statistics, create_user, check_username_exists,
    update_user_password, update_user_email, get_all_users, delete_user,
    get_user_statistics
)
from model_inference import classifier
from user_pages import show_register_page, show_profile_page, show_user_management_page


# ==================== 页面配置 ====================

st.set_page_config(
    page_title="花卉智能识别系统",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================== 初始化会话状态 ====================

def init_session_state():
    """初始化 Session State"""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.user_info = None
        st.session_state.current_page = "home"
    
    if 'models_loaded' not in st.session_state:
        st.session_state.models_loaded = False


# ==================== 工具函数 ====================

def hash_password(password: str) -> str:
    """密码哈希"""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def load_models_on_startup():
    """启动时加载模型"""
    if not st.session_state.models_loaded:
        with st.spinner("🔄 正在加载深度学习模型..."):
            try:
                # 从数据库获取模型配置
                models_config = get_all_models()
                if models_config:
                    classifier.load_all_models(models_config)
                    st.session_state.models_loaded = True
                    st.success("✅ 模型加载成功！")
                else:
                    st.warning("⚠️ 数据库中未找到模型配置")
            except Exception as e:
                st.error(f"❌ 模型加载失败: {str(e)}")


# ==================== 登录页面 ====================

def login_page():
    """用户登录页面"""
    st.markdown("""
        <div style='text-align: center; padding: 50px;'>
            <h1 style='color: #FF69B4;'>🌸 花卉智能识别系统</h1>
            <h3 style='color: #666;'>基于 ResNet50 的深度学习分类系统</h3>
            <p style='color: #999;'>毕业设计演示平台</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.container(border=True):
            st.subheader("🔐 用户登录")
            
            username = st.text_input("用户名", placeholder="请输入用户名")
            password = st.text_input("密码", type="password", placeholder="请输入密码")
            
            if st.button("🔐 登录", type="primary", use_container_width=True):
                if username and password:
                    pwd_hash = hash_password(password)
                    user = authenticate_user(username, pwd_hash)
                    
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.user_info = user
                        log_system_action(user['user_id'], "LOGIN", f"用户 {username} 登录成功")
                        st.success(f"欢迎回来，{user['username']}！")
                        st.rerun()
                    else:
                        st.error("❌ 用户名或密码错误")
                else:
                    st.warning("⚠️ 请输入用户名和密码")
            
            st.divider()
            
            col_register, col_guest = st.columns(2)
            
            if col_register.button("📝 注册账号", use_container_width=True):
                st.session_state.current_page = "register"
                st.rerun()
            
            if col_guest.button("👤 访客模式", use_container_width=True):
                # 自动使用 guest 账号
                pwd_hash = hash_password("guest")
                user = authenticate_user("guest", pwd_hash)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user_info = user
                    st.success("✅ 以访客身份进入")
                    st.rerun()
        
        # 显示默认账号提示
        with st.expander("📋 测试账号信息"):
            st.markdown("""
                **管理员账号**  
                - 用户名: `admin`  
                - 密码: `123456`  
                
                **访客账号**  
                - 用户名: `guest`  
                - 密码: `guest`  
                
                **测试账号**  
                - 用户名: `testuser`  
                - 密码: `test123`  
            """)


# ==================== 侧边栏导航 ====================

def sidebar_navigation():
    """侧边栏导航菜单"""
    with st.sidebar:
        # 用户信息
        if st.session_state.user_info:
            user = st.session_state.user_info
            role_icon = "👑" if user['role'] == 'admin' else "👤"
            st.markdown(f"""
                <div style='text-align: center; padding: 10px; background: #f0f2f6; border-radius: 10px;'>
                    <h3>{role_icon} {user['username']}</h3>
                    <p style='color: #666; font-size: 12px;'>角色: {user['role']}</p>
                </div>
            """, unsafe_allow_html=True)
        
        st.divider()
        
        # 导航菜单
        st.markdown("### 📑 功能导航")
        
        menu_items = {
            "home": "🏠 首页",
            "recognition": "🔍 花卉识别",
            "knowledge": "📚 花卉知识库",
            "history": "📋 识别历史",
            "profile": "👤 个人中心",
            "comparison": "⚖️ 模型对比",
            "evaluation": "📊 性能评估"
        }
        
        # 管理员额外菜单
        if st.session_state.user_info and st.session_state.user_info['role'] == 'admin':
            menu_items["user_mgmt"] = "👥 用户管理"
            menu_items["admin"] = "⚙️ 后台管理"
        
        for page_key, page_name in menu_items.items():
            if st.button(page_name, use_container_width=True, 
                        type="primary" if st.session_state.current_page == page_key else "secondary"):
                st.session_state.current_page = page_key
                st.rerun()
        
        st.divider()
        
        # 退出登录
        if st.button("🚪 退出登录", use_container_width=True):
            log_system_action(st.session_state.user_info['user_id'], "LOGOUT", "用户退出登录")
            st.session_state.logged_in = False
            st.session_state.user_info = None
            st.session_state.current_page = "home"
            st.rerun()


# ==================== 主应用逻辑 ====================

def main():
    """主应用入口"""
    init_session_state()
    
    # 如果未登录，检查是否是注册页面
    if not st.session_state.logged_in:
        if st.session_state.current_page == "register":
            show_register_page()
        else:
            login_page()
        return
    
    # 已登录，加载模型并显示主界面
    load_models_on_startup()
    sidebar_navigation()
    
    # 根据当前页面显示内容
    page = st.session_state.current_page
    
    if page == "home":
        show_home_page()
    elif page == "recognition":
        show_recognition_page()
    elif page == "knowledge":
        show_knowledge_page()
    elif page == "history":
        show_history_page()
    elif page == "profile":
        show_profile_page()
    elif page == "comparison":
        show_comparison_page()
    elif page == "evaluation":
        show_evaluation_page()
    elif page == "user_mgmt" and st.session_state.user_info['role'] == 'admin':
        show_user_management_page()
    elif page == "admin" and st.session_state.user_info['role'] == 'admin':
        show_admin_page()


# ==================== 各页面实现（将在后续文件中补充）====================

def show_home_page():
    """首页"""
    st.title("🏠 欢迎使用花卉智能识别系统")
    
    st.markdown("""
        ### 🌟 系统简介
        
        本系统基于 **ResNet50** 深度学习模型，能够准确识别 **102 种**常见花卉。
        系统采用迁移学习技术，在 Oxford 102 Flowers 数据集上训练，达到了 **99%+** 的识别准确率。
        
        ### ✨ 核心功能
        
        - **1、 智能识别**: 上传花卉图片，秒级返回识别结果
        - **2、 知识库**: 浏览 102 种花卉的详细信息（中英文名称、花语、养护建议等）
        - **3、 模型对比**: 对比 ResNet50、DenseNet121、VGG16 三种模型的性能
        - **4、 性能评估**: 查看模型的训练曲线、混淆矩阵、各项指标
        - **5、 历史记录**: 查看您的识别历史，支持导出
        
        ### 🎯 技术架构
        
        | 组件 | 技术选型 |
        |------|---------|
        | 深度学习框架 | PyTorch 1.9+ |
        | 骨干网络 | ResNet50 / DenseNet121 / VGG16 |
        | Web 框架 | Streamlit |
        | 数据库 | SQLite |
        | 图像处理 | Pillow + OpenCV |
        
        ### 🚀 快速开始
        
        1. 点击左侧 **"🔍 花卉识别"** 开始识别花卉
        2. 或在 **"📚 花卉知识库"** 中浏览各种花卉信息
        3. 管理员可进入 **"⚙️ 后台管理"** 查看系统统计
    """)
    
    # 显示统计数据
    stats = get_statistics()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📸 总识别次数", stats['total_recognitions'])
    with col2:
        st.metric("📅 今日识别", stats['today_recognitions'])
    with col3:
        st.metric("👥 注册用户", stats['total_users'])


def show_recognition_page():
    """花卉识别页面"""
    st.title("🔍 花卉智能识别")
    
    col1, col2 = st.columns([2, 3])
    
    with col1:
        st.subheader("📤 上传图片")
        
        # 模型选择
        available_models = classifier.get_available_models()
        selected_model = st.selectbox(
            "选择识别模型",
            options=available_models,
            index=0 if "resnet50" in available_models else 0,
            help="推荐使用 ResNet50（速度与精度平衡）"
        )
        
        # 图片上传
        uploaded_file = st.file_uploader(
            "选择一张花卉图片",
            type=['jpg', 'jpeg', 'png', 'bmp', 'webp'],
            help="支持 JPG、PNG、BMP、WEBP 格式"
        )
        
        if uploaded_file is not None:
            # 显示图片
            image = Image.open(uploaded_file).convert("RGB")
            st.image(image, caption="上传的图片")
            
            # 识别按钮
            if st.button("🔍 开始识别", type="primary", use_container_width=True):
                with st.spinner("正在识别中..."):
                    try:
                        # 执行预测
                        result = classifier.predict(image, backbone=selected_model, top_k=5)
                        
                        # 保存识别记录
                        if st.session_state.user_info:
                            save_recognition_log(
                                user_id=st.session_state.user_info['user_id'],
                                image_path=uploaded_file.name,
                                predicted_class_id=result['top1_class_id'],
                                confidence=result['top1_confidence'],
                                model_used=selected_model,
                                inference_time=result['inference_time_ms']
                            )
                        
                        st.session_state.last_result = result
                        st.session_state.last_image = image
                        
                    except Exception as e:
                        st.error(f"识别失败: {str(e)}")
                        return
    
    with col2:
        st.subheader("🎯 识别结果")
        
        if 'last_result' in st.session_state:
            result = st.session_state.last_result
            
            # 获取 Top-1 花卉信息
            top1_class_id = result['top1_class_id']
            flower_info = get_flower_by_id(top1_class_id)
            
            if flower_info:
                # 显示主要结果
                st.success(f"✅ 识别为：**{flower_info['zh_name']}** ({flower_info['en_name']})")
                
                col_conf, col_time = st.columns(2)
                with col_conf:
                    st.metric("置信度", f"{result['top1_confidence']:.2%}")
                with col_time:
                    st.metric("推理耗时", f"{result['inference_time_ms']:.1f} ms")
                
                # 显示花卉详细信息
                with st.expander("📖 查看花卉详情", expanded=True):
                    st.markdown(f"""
                        **中文名称**: {flower_info['zh_name']}  
                        **英文名称**: {flower_info['en_name']}  
                        **花语**: {flower_info.get('flower_language', '暂无')}  
                        
                        **中文简介**:  
                        {flower_info.get('zh_intro', '暂无简介')}  
                        
                        **英文简介**:  
                        {flower_info.get('en_intro', 'No introduction available')}  
                    """)
                    
                    if flower_info.get('morphology'):
                        st.markdown(f"**形态特征**: {flower_info['morphology']}")
                    if flower_info.get('care_tips'):
                        st.markdown(f"**养护建议**: {flower_info['care_tips']}")
            
            # 显示 Top-5 概率分布
            st.markdown("### 📊 Top-5 预测结果")
            
            pred_data = []
            for pred in result['predictions']:
                flower = get_flower_by_id(pred['class_id'])
                name = f"{flower['zh_name']} ({flower['en_name']})" if flower else f"Class {pred['class_id']}"
                pred_data.append({
                    '排名': pred['rank'],
                    '花卉': name,
                    '类别ID': pred['class_id'],
                    '置信度': f"{pred['probability']:.2%}"
                })
            
            df_pred = pd.DataFrame(pred_data)
            st.dataframe(df_pred, hide_index=True)
            
            # 可视化概率分布
            probs = [p['probability'] * 100 for p in result['predictions']]
            names = [get_flower_by_id(p['class_id'])['zh_name'] if get_flower_by_id(p['class_id']) else f"Class {p['class_id']}" 
                    for p in result['predictions']]
            
            st.bar_chart(probs, horizontal=True)
        
        else:
            st.info("👈 请上传图片并点击「开始识别」按钮")


def show_knowledge_page():
    """花卉知识库页面"""
    st.title("📚 花卉知识库")
    
    # 搜索框
    search_query = st.text_input("🔍 搜索花卉（支持中文名、英文名、花语）", placeholder="例如：玫瑰、rose、爱情")
    
    # 获取花卉数据
    if search_query:
        flowers = search_flowers(search_query)
        st.caption(f"找到 {len(flowers)} 个结果")
    else:
        flowers = get_all_flowers()
    
    # 分页显示
    page_size = 9
    total_pages = (len(flowers) + page_size - 1) // page_size
    
    if total_pages > 1:
        page_num = st.slider("页码", 1, total_pages, 1)
        start_idx = (page_num - 1) * page_size
        end_idx = start_idx + page_size
        flowers_page = flowers[start_idx:end_idx]
    else:
        flowers_page = flowers
    
    # 卡片式展示（带图片）
    cols = st.columns(3)
    for idx, flower in enumerate(flowers_page):
        col = cols[idx % 3]
        with col:
            with st.container(border=True):
                # 尝试加载花卉图片
                image_loaded = False
                try:
                    # 从训练集中查找该类别的图片
                    class_id = flower['class_id']
                    train_dir = Path(f"flower_data/train/{class_id}")
                    if train_dir.exists():
                        # 获取该类别下的第一张图片
                        img_files = list(train_dir.glob("*.jpg")) + list(train_dir.glob("*.jpeg"))
                        if img_files:
                            sample_img = Image.open(img_files[0]).convert("RGB")
                            # 调整大小以适应显示
                            sample_img.thumbnail((200, 200))
                            st.image(sample_img)
                            image_loaded = True
                except Exception as e:
                    pass
                
                # 如果没有图片，显示占位符
                if not image_loaded:
                    st.markdown("<div style='height:150px;background:#f0f2f6;display:flex;align-items:center;justify-content:center;border-radius:5px;'><span style='color:#999;font-size:48px;'>🌸</span></div>", unsafe_allow_html=True)
                
                st.markdown(f"#### {flower['zh_name']}")
                st.markdown(f"*{flower['en_name']}*")
                st.markdown(f"🏷️ 花语: {flower.get('flower_language', '暂无')[:30]}...")
                
                if st.button("查看详情", key=f"detail_{flower['class_id']}"):
                    st.session_state.selected_flower = flower
                    st.rerun()
    
    # 显示选中花卉的详细信息（带大图）
    if 'selected_flower' in st.session_state:
        flower = st.session_state.selected_flower
        with st.expander("📖 详细信息", expanded=True):
            col_img, col_info = st.columns([1, 2])
            
            with col_img:
                # 尝试加载该类别的多张图片
                try:
                    class_id = flower['class_id']
                    train_dir = Path(f"flower_data/train/{class_id}")
                    if train_dir.exists():
                        img_files = list(train_dir.glob("*.jpg")) + list(train_dir.glob("*.jpeg"))
                        if img_files:
                            # 显示第一张作为主图
                            main_img = Image.open(img_files[0]).convert("RGB")
                            st.image(main_img, caption=f"{flower['zh_name']} ({flower['en_name']})")
                            
                            # 如果有更多图片，显示缩略图
                            if len(img_files) > 1:
                                st.markdown("**更多示例**:")
                                thumb_cols = st.columns(4)
                                for i, img_file in enumerate(img_files[1:5]):  # 最多显示4张缩略图
                                    try:
                                        thumb_img = Image.open(img_file).convert("RGB")
                                        thumb_img.thumbnail((100, 100))
                                        thumb_cols[i % 4].image(thumb_img)
                                    except:
                                        pass
                except Exception as e:
                    st.warning(f"无法加载图片: {str(e)}")
                
                st.markdown(f"**类别 ID**: {flower['class_id']}")
            
            with col_info:
                st.markdown(f"""
                    **中文名称**: {flower['zh_name']}  
                    **英文名称**: {flower['en_name']}  
                    **花语**: {flower.get('flower_language', '暂无')}  
                    
                    **中文简介**:  
                    {flower.get('zh_intro', '暂无')}  
                    
                    **英文简介**:  
                    {flower.get('en_intro', 'N/A')}  
                """)
                
                if flower.get('morphology'):
                    st.markdown(f"**形态特征**: {flower['morphology']}")
                if flower.get('care_tips'):
                    st.markdown(f"**养护建议**: {flower['care_tips']}")
                if flower.get('recommended_scene'):
                    st.markdown(f"**推荐场景**: {flower['recommended_scene']}")


def show_history_page():
    """识别历史页面"""
    st.title("📋 识别历史记录")
    
    if st.session_state.user_info:
        history = get_user_recognition_history(
            st.session_state.user_info['user_id'],
            limit=50
        )
        
        if history:
            # 转换为 DataFrame
            df_history = pd.DataFrame(history)
            df_history['created_at'] = pd.to_datetime(df_history['created_at']).dt.strftime('%Y-%m-%d %H:%M:%S')
            
            # 重命名列
            df_history = df_history.rename(columns={
                'created_at': '识别时间',
                'image_path': '图片名称',
                'zh_name': '中文名称',
                'en_name': '英文名称',
                'confidence_score': '置信度',
                'model_used': '使用模型',
                'inference_time': '耗时(ms)'
            })
            
            # 显示表格
            st.dataframe(
                df_history[['识别时间', '图片名称', '中文名称', '英文名称', '置信度', '使用模型', '耗时(ms)']],
                hide_index=True
            )
            
            # 导出功能
            if st.button("📥 导出为 CSV"):
                csv = df_history.to_csv(index=False, encoding='utf-8-sig')
                st.download_button(
                    label="下载 CSV 文件",
                    data=csv,
                    file_name=f"recognition_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        else:
            st.info("您还没有识别记录，快去试试吧！")
    else:
        st.warning("请先登录")


def show_comparison_page():
    """模型对比页面"""
    st.title("⚖️ 模型性能对比")
    
    models = get_all_models()
    
    if models:
        # 性能指标对比表
        st.subheader("📊 性能指标对比")
        
        df_models = pd.DataFrame(models)
        df_models = df_models.rename(columns={
            'backbone_name': '模型',
            'label': '描述',
            'top1_accuracy': 'Top-1 准确率',
            'param_count': '参数量',
            'avg_inference_time': '平均推理耗时(ms)'
        })
        
        # 格式化显示
        df_display = df_models[['模型', 'Top-1 准确率', '参数量', '平均推理耗时(ms)']].copy()
        df_display['Top-1 准确率'] = df_display['Top-1 准确率'].apply(lambda x: f"{x:.2%}")
        df_display['参数量'] = df_display['参数量'].apply(lambda x: f"{x/1e6:.2f}M")
        df_display['平均推理耗时(ms)'] = df_display['平均推理耗时(ms)'].apply(lambda x: f"{x:.1f}")
        
        st.dataframe(df_display, hide_index=True)
        
        # 可视化对比
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### 准确率对比")
            acc_data = pd.DataFrame({
                '模型': df_models['模型'],
                '准确率': df_models['Top-1 准确率'] * 100
            })
            st.bar_chart(acc_data.set_index('模型'))
        
        with col2:
            st.markdown("##### 推理速度对比")
            speed_data = pd.DataFrame({
                '模型': df_models['模型'],
                '耗时(ms)': df_models['平均推理耗时(ms)']
            })
            st.bar_chart(speed_data.set_index('模型'))
        
        # 结论
        st.info("""
            **💡 结论**:  
            - **ResNet50**: 综合性能最优，准确率最高且速度较快，**推荐使用**  
            - **DenseNet121**: 参数量最少，适合资源受限场景  
            - **VGG16**: 经典模型，但参数量大、速度慢，仅作对比参考  
        """)
    else:
        st.warning("数据库中暂无模型数据")


def show_evaluation_page():
    """性能评估页面"""
    st.title("📊 模型性能评估")
    
    st.info("📌 此处展示 ResNet50 模型的详细评估指标和可视化图表")
    
    # 可以从 outputs 目录读取评估结果
    st.markdown("""
        ### 🎯 核心指标
        
        | 指标 | 数值 |
        |------|------|
        | Top-1 准确率 | 99.27% |
        | Top-5 准确率 | 99.88% |
        | Macro Precision | 0.9934 |
        | Macro Recall | 0.9897 |
        | Macro F1-Score | 0.9907 |
        
        ### 📈 训练曲线
        
        训练过程中的准确率和损失变化曲线展示了模型的收敛过程。
        
        ### 🔍 混淆矩阵分析
        
        混淆矩阵直观地展示了模型在各个类别上的分类表现，帮助识别容易混淆的花卉种类。
    """)
    
    # 如果有生成的图表，可以显示
    from pathlib import Path
    chart_paths = {
        "训练曲线对比": "outputs/training_curves_comparison.png",
        "混淆矩阵对比": "outputs/confusion_matrices_comparison.png",
        "指标对比": "outputs/metrics_comparison.png"
    }
    
    for title, path in chart_paths.items():
        if Path(path).exists():
            st.subheader(title)
            st.image(path)


def show_admin_page():
    """后台管理页面（仅管理员）"""
    st.title("⚙️ 后台管理")
    
    if st.session_state.user_info['role'] != 'admin':
        st.error("权限不足")
        return
    
    # 系统统计
    stats = get_statistics()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📸 总识别次数", stats['total_recognitions'])
    with col2:
        st.metric("📅 今日识别", stats['today_recognitions'])
    with col3:
        st.metric("👥 注册用户", stats['total_users'])
    
    st.divider()
    
    # 热门类别
    st.subheader("🔥 热门识别类别 Top 10")
    if stats['top_classes']:
        df_top = pd.DataFrame(stats['top_classes'])
        df_top = df_top.rename(columns={
            'zh_name': '中文名称',
            'en_name': '英文名称',
            'count': '识别次数'
        })
        st.dataframe(df_top[['中文名称', '英文名称', '识别次数']], hide_index=True)
    
    st.divider()
    
    # 最近识别记录
    st.subheader("📋 最近识别记录")
    recent_logs = get_user_recognition_history(st.session_state.user_info['user_id'], limit=10)
    if recent_logs:
        df_recent = pd.DataFrame(recent_logs)
        st.dataframe(df_recent, hide_index=True)


# ==================== 运行应用 ====================

if __name__ == "__main__":
    main()
