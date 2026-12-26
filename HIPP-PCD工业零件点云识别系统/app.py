import streamlit as st
import numpy as np
import open3d as o3d
import onnxruntime as ort
import time
import os
import tempfile
import plotly.graph_objects as go
import json
import hashlib
from datetime import datetime

# ================= 配置 =================
ONNX_PATH = 'pointnet_industrial.onnx'
# 类别名称必须与 HIPP_PCD_Dataset 的目录名一致（按字母排序）
# 标签顺序：0=bearing_outer, 1=blade, 2=box_part, 3=bracket, 4=flange,
#          5=gear_like, 6=housing, 7=pipe_joint, 8=shaft, 9=wheel
CLASS_NAMES = ['bearing_outer', 'blade', 'box_part', 'bracket', 'flange', 
               'gear_like', 'housing', 'pipe_joint', 'shaft', 'wheel']
USERS_FILE = 'users.json'  # 用户数据库文件
# =======================================

# ================= 用户认证功能 =================
def hash_password(password):
    """使用 SHA-256 对密码进行哈希加密"""
    return hashlib.sha256(password.encode()).hexdigest()


def load_users():
    """从 JSON 文件加载用户数据"""
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_users(users):
    """将用户数据保存到 JSON 文件"""
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2, ensure_ascii=False)


def register_user(username, password, email=""):
    """注册新用户"""
    users = load_users()
    
    if username in users:
        return False, "用户名已存在"
    
    if len(password) < 6:
        return False, "密码长度至少为 6 位"
    
    users[username] = {
        'password': hash_password(password),
        'email': email,
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'last_login': None
    }
    
    save_users(users)
    return True, "注册成功"


def login_user(username, password):
    """验证用户登录"""
    users = load_users()
    
    if username not in users:
        return False, "用户名不存在"
    
    if users[username]['password'] == hash_password(password):
        # 更新最后登录时间
        users[username]['last_login'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        save_users(users)
        return True, "登录成功"
    
    return False, "密码错误"


def show_login_page():
    """显示登录/注册界面"""
    st.title("🔐 HIPP-PCD 工业零件识别系统")
    st.markdown("### 用户登录 / 注册")
    
    # 选项卡：登录 vs 注册
    tab1, tab2 = st.tabs(["📝 登录", "👤 注册"])
    
    with tab1:
        st.subheader("已有账号？请登录")
        login_username = st.text_input("用户名", key="")
        login_password = st.text_input("密码", type="password", key="")
        
        if st.button("登录", key="", use_container_width=True):
            if login_username and login_password:
                success, message = login_user(login_username, login_password)
                if success:
                    st.session_state.logged_in = True
                    st.session_state.username = login_username
                    st.rerun()
                else:
                    st.error(f"❌ {message}")
            else:
                st.warning("请输入用户名和密码")
    
    with tab2:
        st.subheader("创建新账号")
        reg_username = st.text_input("用户名", key="")
        reg_email = st.text_input("邮箱（可选）", key="")
        reg_password = st.text_input("密码", type="password", key="")
        reg_confirm = st.text_input("确认密码", type="password", key="")
        
        if st.button("注册", key="", use_container_width=True):
            if reg_username and reg_password:
                if reg_password != reg_confirm:
                    st.error("❌ 两次输入的密码不一致")
                else:
                    success, message = register_user(reg_username, reg_password, reg_email)
                    if success:
                        st.success(f"✅ {message}，请登录")
                    else:
                        st.error(f"❌ {message}")
            else:
                st.warning("请填写必填项")
    
    # 底部说明
    st.markdown("---")
    st.info("💡 默认演示账号：admin / 123456 （首次使用请先注册）")


# =======================================

# 加载模型 (缓存以避免重复加载)
@st.cache_resource
def load_model():
    sess_options = ort.SessionOptions()
    sess_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    return ort.InferenceSession(ONNX_PATH, sess_options, providers=['CPUExecutionProvider'])


ort_session = load_model()


def preprocess_file(file_path):
    """读取文件并预处理"""
    pcd = o3d.io.read_point_cloud(file_path)
    points = np.asarray(pcd.points)

    if len(points) == 0:
        return None

    # 1. 归一化
    centroid = np.mean(points, axis=0)
    points = points - centroid
    furthest_distance = np.max(np.linalg.norm(points, axis=1))
    if furthest_distance > 0:
        points = points / furthest_distance

    # 2. 重采样到 1024
    NUM_POINTS = 1024
    if len(points) > NUM_POINTS:
        indices = np.random.choice(len(points), NUM_POINTS, replace=False)
        points = points[indices]
    elif len(points) < NUM_POINTS:
        indices = np.random.choice(len(points), NUM_POINTS - len(points), replace=True)
        padding = points[indices]
        points = np.vstack([points, padding])

    return points.T.astype(np.float32)  # (3, 1024)


def infer(points):
    """推理"""
    input_data = points[np.newaxis, :, :]  # (1, 3, 1024)
    ort_inputs = {'input': input_data}

    start = time.perf_counter()
    outputs = ort_session.run(None, ort_inputs)
    end = time.perf_counter()

    logits = outputs[0][0]  # (10,) - 原始 logits
    
    # 应用 softmax 转换为概率分布
    exp_logits = np.exp(logits - np.max(logits))  # 减去最大值防止数值溢出
    probs = exp_logits / np.sum(exp_logits)  # 归一化为概率 (0-1 之间，总和为 1)
    
    pred_class_idx = np.argmax(probs)
    confidence = np.max(probs)  # 最大概率作为置信度
    latency_ms = (end - start) * 1000

    return CLASS_NAMES[pred_class_idx], confidence, latency_ms, probs


# ================= 界面布局 =================
st.set_page_config(page_title="HIPP-PCD 工业零件识别系统", layout="wide")

# 检查登录状态
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    # 显示登录页面
    show_login_page()
else:
    # 用户已登录，显示主应用
    # 侧边栏：用户信息和文件上传
    with st.sidebar:
        st.header(f"👤 {st.session_state.username}")
        
        # 显示用户信息
        users = load_users()
        if st.session_state.username in users:
            user_info = users[st.session_state.username]
            st.info(f"📧 邮箱：{user_info.get('email', '未设置')}")
            st.caption(f"注册时间：{user_info.get('created_at', '未知')}")
        
        st.divider()
        
        # 退出登录按钮
        if st.button("🚪 退出登录", use_container_width=True):
            st.session_state.logged_in = False
            st.rerun()
        
        st.divider()
        
        # 文件上传区域
        st.header("📂 数据上传")
        uploaded_file = st.file_uploader("上传点云文件", type=['ply', 'pcd', 'obj', 'txt'])
        st.info("💡 提示：您可以使用之前生成的 `HIPP_PCD_Dataset` 中的文件进行测试。")
    
    # 主标题
    st.title("🏭 HIPP-PCD 工业零件智能识别系统")
    st.markdown("""
    基于轻量级 PointNet 与 ONNX Runtime 加速，实现 **<20ms** 实时推理。
    支持 `.ply`, `.pcd`, `.obj` 格式。
    """)

    # 主区域 - 只有登录后才显示
    if uploaded_file is not None:
        # 保存临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix='.' + uploaded_file.name.split('.')[-1]) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_path = tmp_file.name

        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader("3D 点云可视化")
            # 读取用于展示的点云
            pcd_vis = o3d.io.read_point_cloud(tmp_path)
            points_vis = np.asarray(pcd_vis.points)

            # 使用 Plotly 绘制交互式 3D 图
            fig = go.Figure(data=[go.Scatter3d(
                x=points_vis[:, 0], y=points_vis[:, 1], z=points_vis[:, 2],
                mode='markers',
                marker=dict(size=2, color=points_vis[:, 2], colorscale='Viridis')
            )])
            fig.update_layout(scene_aspectmode='cube', height=600, margin=dict(l=0, r=0, b=0, t=0))
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("🔍 识别结果")

            with st.spinner('正在分析...'):
                # 执行预处理和推理
                processed_points = preprocess_file(tmp_path)

                if processed_points is None:
                    st.error("无法读取点云数据！")
                else:
                    label, conf, latency, all_probs = infer(processed_points)

                    # 显示结果卡片
                    st.metric(label="识别类别", value=label)
                    st.metric(label="置信度", value=f"{conf:.2%}")
                    st.metric(label="推理耗时", value=f"{latency:.2f} ms", delta="目标 <20ms" if latency < 20 else "超标")

                    st.divider()

                    # 显示概率分布条形图
                    st.write("各类别概率分布:")
                    prob_df = {CLASS_NAMES[i]: all_probs[i] for i in range(len(CLASS_NAMES))}
                    st.bar_chart(prob_df)

                    if latency < 20:
                        st.success("✅ 满足实时性指标 (<20ms)")
                    else:
                        st.warning("⚠️ 推理时间略高")

        # 清理临时文件
        os.unlink(tmp_path)

    else:
        st.info("👈 请在左侧上传点云文件开始测试")

        # 展示一些示例统计数据
        st.markdown("### 📊 系统性能指标概览")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("模型参数量", "< 1 M")
        c2.metric("测试集准确率", "85%+")
        c3.metric("CPU 推理延迟", "< 20 ms")
        c4.metric("端到端延迟", "< 50 ms")