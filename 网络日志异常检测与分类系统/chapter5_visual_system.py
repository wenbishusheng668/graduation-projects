"""
第五章 网络日志异常检测可视化系统
基于 Streamlit 的 Web 可视化界面
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import rcParams
import hashlib
import json

# 配置中文字体（修复图表汉字显示问题）
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 页面配置
st.set_page_config(
    page_title="网络日志异常检测系统",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS 样式
st.markdown("""
<style>
.big-font {
    font-size:20px !important;
    font-weight: bold;
}
.metric-card {
    background-color: #f0f2f6;
    padding: 20px;
    border-radius: 10px;
    margin: 10px 0;
}
.success-box {
    background-color: #d4edda;
    padding: 15px;
    border-radius: 5px;
    border-left: 5px solid #28a745;
}
.warning-box {
    background-color: #fff3cd;
    padding: 15px;
    border-radius: 5px;
    border-left: 5px solid #ffc107;
}
.danger-box {
    background-color: #f8d7da;
    padding: 15px;
    border-radius: 5px;
    border-left: 5px solid #dc3545;
}
.login-container {
    max-width: 400px;
    margin: 100px auto;
    padding: 40px;
    border-radius: 10px;
    background-color: #f0f2f6;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}
</style>
""", unsafe_allow_html=True)


# 用户认证相关函数
def hash_password(password):
    """对密码进行哈希加密"""
    return hashlib.sha256(password.encode()).hexdigest()


def load_users():
    """加载用户数据库"""
    if os.path.exists('users.json'):
        with open('users.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_user(username, password, email=""):
    """保存新用户"""
    users = load_users()
    if username in users:
        return False
    users[username] = {
        'password': hash_password(password),
        'email': email,
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'login_count': 0
    }
    with open('users.json', 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)
    return True


def verify_user(username, password):
    """验证用户登录"""
    users = load_users()
    if username in users:
        if users[username]['password'] == hash_password(password):
            # 更新登录次数
            users[username]['login_count'] += 1
            with open('users.json', 'w', encoding='utf-8') as f:
                json.dump(users, f, ensure_ascii=False, indent=2)
            return True
    return False


class VisualDetector:
    """可视化检测器"""
    
    def __init__(self):
        self.models = {}
        self.scaler = None
        self.final_features = []
        self.is_loaded = False
        self.label_map = {
            0: 'Attempted-relabel-as-Benign',
            1: 'Benign',
            2: 'Botnet',
            3: 'DDoS',
            4: 'DoS GoldenEye',
            5: 'DoS Hulk',
            6: 'DoS Slowhttptest',
            7: 'DoS Slowloris',
            8: 'FTP-Patator',
            9: 'Heartbleed',
            10: 'Infiltration',
            11: 'Infiltration - Portscan',
            12: 'Portscan',
            13: 'SSH-Patator',
            14: 'Web Attack - Brute Force',
            15: 'Web Attack - SQL Injection',
            16: 'Web Attack - XSS'
        }
        
    @st.cache_resource
    def load_system(_self, model_path='models'):
        """加载系统"""
        try:
            # 加载特征列表
            with open('models/final_features.txt', 'r', encoding='utf-8') as f:
                _self.final_features = [line.strip() for line in f.readlines()]
            
            # 加载标准化器
            _self.scaler = joblib.load(f'{model_path}/scaler.pkl')
            
            # 加载所有模型
            model_files = [f for f in os.listdir(model_path) if f.endswith('.pkl') and f != 'scaler.pkl']
            for model_file in model_files:
                model_name = model_file.replace('.pkl', '').replace('_', ' ')
                _self.models[model_name] = joblib.load(f'{model_path}/{model_file}')
            
            # 加载模型性能数据
            try:
                _self.models_summary = pd.read_csv(f'{model_path}/models_summary.csv')
            except:
                _self.models_summary = None
            
            _self.is_loaded = True
            return True
            
        except Exception as e:
            st.error(f"❌ 加载失败：{str(e)}")
            return False
    
    def predict(self, input_data, model_name='随机森林'):
        """预测"""
        if not self.is_loaded:
            return None
        
        # 提取特征并标准化
        X = input_data[self.final_features]
        X_scaled = self.scaler.transform(X)
        
        # 预测
        model = self.models.get(model_name)
        if model:
            prediction = model.predict(X_scaled)[0]
            proba = model.predict_proba(X_scaled)[0] if hasattr(model, 'predict_proba') else None
            return prediction, proba
        return None


def show_login_page():
    """显示登录页面"""
    st.markdown("""
    <div class="login-container">
        <h2 style="text-align: center; color: #2c3e50;">🛡️ 用户登录</h2>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("login_form"):
        username = st.text_input("用户名", placeholder="请输入用户名")
        password = st.text_input("密码", type="password", placeholder="请输入密码")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            submit_login = st.form_submit_button("登录", type="primary", use_container_width=True)
        with col2:
            submit_register = st.form_submit_button("注册", use_container_width=True)
        
        if submit_login:
            if not username or not password:
                st.error("❌ 请输入用户名和密码")
            elif verify_user(username, password):
                st.session_state.logged_in = True
                st.session_state.current_user = username
                st.success("✅ 登录成功！")
                st.rerun()
            else:
                st.error("❌ 用户名或密码错误")
        
        if submit_register:
            st.session_state.show_register = True
            st.rerun()
    
    # 注册表单
    if st.session_state.get('show_register', False):
        st.markdown("---")
        st.markdown("""
        <div style="background-color: #f0f2f6; padding: 30px; border-radius: 10px; max-width: 500px; margin: 20px auto;">
            <h3 style="text-align: center; color: #2c3e50;">📝 用户注册</h3>
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("register_form"):
            new_username = st.text_input("新用户名", key="", placeholder="请输入用户名（3-20 位）")
            new_password = st.text_input("新密码", type="password", key="", placeholder="请输入密码（至少 6 位）")
            confirm_password = st.text_input("确认密码", type="password", key="", placeholder="请再次输入密码")
            email = st.text_input("邮箱（可选）", key="", placeholder="example@example.org")
            
            submit_new_user = st.form_submit_button("立即注册", type="secondary")
            
            if submit_new_user:
                if not new_username or not new_password:
                    st.error("❌ 用户名和密码不能为空")
                elif len(new_username) < 3 or len(new_username) > 20:
                    st.error("❌ 用户名长度应为 3-20 位")
                elif len(new_password) < 6:
                    st.error("❌ 密码长度至少 6 位")
                elif new_password != confirm_password:
                    st.error("❌ 两次输入的密码不一致")
                elif save_user(new_username, new_password, email):
                    st.success("✅ 注册成功！请登录")
                    st.session_state.show_register = False
                    st.rerun()
                else:
                    st.error("❌ 用户名已存在")
        
        if st.button("返回登录"):
            st.session_state.show_register = False
            st.rerun()


def init_detector():
    """初始化检测器"""
    if 'detector' not in st.session_state:
        detector = VisualDetector()
        st.session_state.detector = detector
        if detector.load_system():
            st.success("✅ 系统加载成功！")
        else:
            st.error("❌ 系统加载失败，请确保已运行 chapter4_model_training.py")
    return st.session_state.detector


def show_home_page(detector):
    """显示首页"""
    st.title("🛡️ 网络日志异常检测系统")
    st.markdown("---")
    
    # 系统状态
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("系统状态", "✅ 运行中" if detector.is_loaded else "❌ 未加载")
    
    with col2:
        st.metric("可用模型数", len(detector.models))
    
    with col3:
        st.metric("特征数量", len(detector.final_features))
    
    with col4:
        st.metric("支持类别数", len(detector.label_map))
    
    st.markdown("---")
    
    # 模型性能展示
    if detector.models_summary is not None:
        st.subheader("📊 模型性能概览")
        
        # 按准确率排序（注意列名是'测试集准确率'）
        df_sorted = detector.models_summary.sort_values('测试集准确率', ascending=False)
        
        # 创建图表
        fig, ax = plt.subplots(figsize=(12, 6))
        colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(df_sorted)))
        bars = ax.barh(df_sorted['模型名称'], df_sorted['测试集准确率'], color=colors)
        
        ax.set_xlabel('准确率')
        ax.set_title('各模型准确率对比', fontsize=14, fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        
        # 添加数值标签
        for bar, acc in zip(bars, df_sorted['测试集准确率']):
            ax.text(acc + 0.001, bar.get_y() + bar.get_height()/2, 
                   f'{acc:.4f}', va='center', fontsize=9)
        
        plt.tight_layout()
        st.pyplot(fig)
        
        # 显示详细数据表
        with st.expander("查看详细性能数据"):
            st.dataframe(df_sorted.style.format({
                '测试集准确率': '{:.4f}',
                'F1 分数': '{:.4f}'
            }), use_container_width=True)
    
    # 功能导航
    st.markdown("---")
    st.subheader("🎯 功能导航")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="success-box">
        <h4>🔍 单条检测</h4>
        <p>输入网络流特征数据，实时预测是否为攻击</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="warning-box">
        <h4>📁 批量检测</h4>
        <p>上传 CSV 文件，批量分析网络流量数据</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="danger-box">
        <h4>📈 模型对比</h4>
        <p>对比不同模型的检测性能和特征重要性</p>
        </div>
        """, unsafe_allow_html=True)


def show_single_prediction(detector):
    """显示单条预测页面"""
    st.title("🔍 单条数据检测")
    
    if not detector.is_loaded:
        st.error("系统未加载，请返回首页等待加载完成")
        return
    
    # 初始化 session_state
    if 'sample_data' not in st.session_state:
        st.session_state.sample_data = None
    
    # 加载真实测试数据到 session_state
    if 'test_data_file' not in st.session_state:
        try:
            # 从标准测试集路径加载
            test_data_path = 'data/test_with_custom_features.csv'
            if os.path.exists(test_data_path):
                st.session_state.test_data_file = pd.read_csv(test_data_path)
                st.success(f"✅ 已加载测试集：{test_data_path}（共 {len(st.session_state.test_data_file):,} 条样本）")
            else:
                st.session_state.test_data_file = None
                st.warning(f"⚠️ 未找到测试集文件：{test_data_path}")
        except Exception as e:
            st.session_state.test_data_file = None
            st.error(f"加载测试数据失败：{e}")
    
    # 如果没有样本数据，从测试集中随机选择一条正常流量
    if st.session_state.sample_data is None and st.session_state.test_data_file is not None:
        benign_data = st.session_state.test_data_file[
            st.session_state.test_data_file['Label'] == 1
        ]
        if len(benign_data) > 0:
            random_idx = np.random.randint(0, len(benign_data))
            st.session_state.sample_data = benign_data[detector.final_features].iloc[random_idx].to_dict()
            st.info(f"ℹ️ 已从测试集随机选择一条正常流量样本（索引：{random_idx}）")
        else:
            # 如果没有正常流量，使用默认值
            st.session_state.sample_data = {
                'Flow_Asymmetry': 0.25,
                'Small_Packet_Ratio': 0.35,
                'Win_Bytes_Anomaly': 500.0,
                'Fwd Packet Length Max': 1500.0,
                'SYN_Ratio': 0.33,
                'ACK_Ratio': 0.65,
                'Infiltration_Score': 0.2,
                'Total TCP Flow Time': 30000.0,
                'Init Bwd Win Bytes': 65535.0,
                'Subflow_Activity': 5.0,
                'Bwd IAT Max': 1000.0,
                'Bwd IAT Total': 5000.0,
                'Fwd Packets/s': 50.0,
                'Bwd Packets/s': 45.0,
                'Subflow Bwd Bytes': 10000.0
            }
    
    st.markdown("### 输入网络流特征数据")
    
    # 自动填充示例数据按钮
    if st.button("📝 使用示例数据"):
        # 正常流量的典型特征值
        sample_data = {
            'Flow_Asymmetry': 0.25,  # 正常双向通信，不对称性较低
            'Small_Packet_Ratio': 0.35,  # 正常混合包大小
            'Win_Bytes_Anomaly': 500.0,  # 窗口大小正常
            'Fwd Packet Length Max': 1500.0,  # 标准 MTU
            'SYN_Ratio': 0.33,  # 正常 TCP 握手（1SYN:2ACK）
            'ACK_Ratio': 0.65,  # 正常 ACK 占比
            'Infiltration_Score': 0.2,  # 低渗透风险
            'Total TCP Flow Time': 30000.0,  # 30 秒流持续时间
            'Init Bwd Win Bytes': 65535.0,  # 标准窗口大小
            'Subflow_Activity': 5.0,  # 适中的子流活动
            'Bwd IAT Max': 1000.0,  # 后向包间隔正常
            'Bwd IAT Total': 5000.0,  # 后向总间隔时间
            'Fwd Packets/s': 50.0,  # 正常前向速率
            'Bwd Packets/s': 45.0,  # 正常后向速率
            'Subflow Bwd Bytes': 10000.0  # 合理的后向字节数
        }
        st.session_state.sample_data = sample_data
        st.success("✅ 已加载【正常流量】示例数据，请滚动到下方查看或修改")
    
    # 快速填充攻击样本按钮
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔴 DDoS 攻击样本", use_container_width=True):
            if st.session_state.test_data_file is not None:
                # 从测试集中提取 DDoS 样本（标签=3）
                ddos_data = st.session_state.test_data_file[
                    st.session_state.test_data_file['Label'] == 3
                ]
                if len(ddos_data) > 0:
                    random_idx = np.random.randint(0, len(ddos_data))
                    sample_data = ddos_data[detector.final_features].iloc[random_idx].to_dict()
                    st.session_state.sample_data = sample_data
                    st.success(f"✅ 已从测试集随机选择【真实 DDoS 攻击】样本（索引：{random_idx}）")
                    st.rerun()
                else:
                    st.warning("⚠️ 测试集中没有 DDoS 样本")
            else:
                st.error("⚠️ 测试集未加载，无法使用真实样本")
    
    with col2:
        if st.button("🟠 Portscan 扫描样本", use_container_width=True):
            if st.session_state.test_data_file is not None:
                # 从测试集中提取 Portscan 样本（标签=12）
                portscan_data = st.session_state.test_data_file[
                    st.session_state.test_data_file['Label'] == 12
                ]
                if len(portscan_data) > 0:
                    random_idx = np.random.randint(0, len(portscan_data))
                    sample_data = portscan_data[detector.final_features].iloc[random_idx].to_dict()
                    st.session_state.sample_data = sample_data
                    st.success(f"✅ 已从测试集随机选择【真实 Portscan 扫描】样本（索引：{random_idx}）")
                    st.rerun()
                else:
                    st.warning("⚠️ 测试集中没有 Portscan 样本")
            else:
                st.error("⚠️ 测试集未加载，无法使用真实样本")
    
    with col3:
        if st.button("🟡 Web 攻击样本", use_container_width=True):
            if st.session_state.test_data_file is not None:
                # 从测试集中提取 Web 攻击样本（标签=14/15/16）
                web_data = st.session_state.test_data_file[
                    st.session_state.test_data_file['Label'].isin([14, 15, 16])
                ]
                if len(web_data) > 0:
                    random_idx = np.random.randint(0, len(web_data))
                    sample_data = web_data[detector.final_features].iloc[random_idx].to_dict()
                    st.session_state.sample_data = sample_data
                    st.success(f"✅ 已从测试集随机选择【真实 Web 攻击】样本（索引：{random_idx}）")
                    st.rerun()
                else:
                    st.warning("⚠️ 测试集中没有 Web 攻击样本")
            else:
                st.error("⚠️ 测试集未加载，无法使用真实样本")
    
    # 创建特征输入表单
    st.markdown("### 特征值输入")
    
    input_data = {}
    
    # 分三列显示特征输入框
    cols = st.columns(3)
    for i, feature in enumerate(detector.final_features):
        col_idx = i % 3
        with cols[col_idx]:
            # 从 session_state 获取当前值
            current_value = st.session_state.get('sample_data', {}).get(feature, 0.0)
            # 不使用 key 参数，直接使用 value 参数传递值
            input_data[feature] = st.number_input(
                feature,
                value=float(current_value),
                format="%.6f"
            )
    
    # 显示当前使用的样本数据来源
    if st.session_state.get('sample_data'):
        with st.expander("📋 查看当前样本数据来源"):
            st.write(f"**数据来源**: 已加载的特征值")
            sample_df = pd.DataFrame([st.session_state.sample_data])
            st.dataframe(sample_df.T, column_config={0: "特征值"})
    
    # 模型选择
    st.markdown("### 选择检测模型")
    model_names = list(detector.models.keys())
    selected_model = st.selectbox(
        "选择一个模型进行检测",
        model_names,
        index=model_names.index('随机森林') if '随机森林' in model_names else 0
    )
    
    # 预测按钮
    if st.button("🚀 开始检测", type="primary"):
        with st.spinner("正在分析..."):
            # 转换为 DataFrame
            input_df = pd.DataFrame([input_data])
            
            # 预测
            result = detector.predict(input_df, selected_model)
            
            if result:
                prediction, proba = result
                
                # 显示结果
                st.markdown("---")
                st.subheader("📊 检测结果")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    predicted_class = detector.label_map.get(prediction, f"Unknown-{prediction}")
                    
                    # 根据类别显示不同颜色
                    if predicted_class == 'Benign':
                        st.success(f"✅ **正常流量**")
                        st.metric("预测类别", predicted_class)
                    elif 'Attack' in predicted_class or 'DoS' in predicted_class or 'DDoS' in predicted_class:
                        st.error(f"⚠️ **攻击检测**")
                        st.metric("预测类别", predicted_class)
                    else:
                        st.warning(f"⚠️ **可疑流量**")
                        st.metric("预测类别", predicted_class)
                
                with col2:
                    if proba is not None:
                        confidence = np.max(proba)
                        st.metric("置信度", f"{confidence:.4f}")
                        
                        # 绘制概率分布图
                        fig, ax = plt.subplots(figsize=(10, 6))
                        classes = list(detector.label_map.values())[:len(proba)]
                        colors = ['green' if i == prediction else 'gray' for i in range(len(proba))]
                        ax.barh(range(len(proba)), proba, color=colors)
                        ax.set_yticks(range(len(proba)))
                        ax.set_yticklabels(classes, rotation=45, ha='right', fontsize=8)
                        ax.set_xlabel('概率')
                        ax.set_title('各类别预测概率', fontsize=12, fontweight='bold')
                        ax.grid(axis='x', alpha=0.3)
                        plt.tight_layout()
                        st.pyplot(fig)
                
                # 显示输入的原始特征值
                with st.expander("查看输入的特征值"):
                    st.write(input_data)
            else:
                st.error("预测失败，请检查输入数据")


def show_batch_detection(detector):
    """显示批量检测页面"""
    st.title("📁 批量数据检测")
    
    if not detector.is_loaded:
        st.error("系统未加载")
        return
    
    st.markdown("### 上传 CSV 文件")
    st.info("💡 提示：CSV 文件需要包含以下 15 个特征列：" + ", ".join(detector.final_features))
    
    uploaded_file = st.file_uploader("选择 CSV 文件", type=['csv'])
    
    if uploaded_file is not None:
        try:
            # 读取文件
            data = pd.read_csv(uploaded_file)
            st.success(f"✅ 成功加载 {len(data):,} 条记录")
            
            # 检查必需特征
            missing_cols = [col for col in detector.final_features if col not in data.columns]
            if missing_cols:
                st.error(f"❌ 缺少必需特征：{missing_cols}")
                return
            
            # 模型选择
            model_names = list(detector.models.keys())
            selected_model = st.selectbox("选择检测模型", model_names)
            
            if st.button("🚀 开始批量检测", type="primary"):
                with st.spinner("正在分析，请稍候..."):
                    # 预测
                    X = data[detector.final_features]
                    X_scaled = detector.scaler.transform(X)
                    
                    model = detector.models[selected_model]
                    predictions = model.predict(X_scaled)
                    
                    # 添加结果列
                    results = data.copy()
                    results['Predicted_Label'] = predictions
                    # 修复 map 错误：将 predictions 转换为 Series
                    results['Predicted_Class'] = pd.Series(predictions).map(detector.label_map)
                    
                    if hasattr(model, 'predict_proba'):
                        probas = model.predict_proba(X_scaled)
                        results['Confidence'] = np.max(probas, axis=1)
                    
                    # 显示统计信息
                    st.markdown("### 📊 检测结果统计")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("总样本数", f"{len(results):,}")
                    
                    with col2:
                        avg_conf = results['Confidence'].mean() if 'Confidence' in results.columns else 0
                        st.metric("平均置信度", f"{avg_conf:.4f}")
                    
                    with col3:
                        st.metric("检测模型", selected_model)
                    
                    # 类别分布
                    st.markdown("### 类别分布")
                    class_dist = results['Predicted_Class'].value_counts()
                    
                    fig, ax = plt.subplots(figsize=(12, 6))
                    colors = plt.cm.Set3(np.linspace(0, 1, len(class_dist)))
                    wedges, texts, autotexts = ax.pie(class_dist.values, labels=class_dist.index, 
                                                     autopct='%1.1f%%', colors=colors)
                    ax.set_title('预测类别占比', fontsize=14, fontweight='bold')
                    plt.tight_layout()
                    st.pyplot(fig)
                    
                    # 显示数据表
                    with st.expander("查看完整检测结果"):
                        st.dataframe(results.head(100))
                    
                    # 下载结果
                    csv = results.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
                    st.download_button(
                        label="📥 下载检测结果 (CSV)",
                        data=csv,
                        file_name=f"detection_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        type="primary"
                    )
                    
        except Exception as e:
            st.error(f"❌ 处理失败：{str(e)}")
    else:
        st.info("👆 请先上传 CSV 文件")


def show_model_analysis(detector):
    """显示模型分析页面"""
    st.title("📈 模型分析与对比")
    
    if not detector.is_loaded:
        st.error("系统未加载")
        return
    
    # 模型性能对比
    if detector.models_summary is not None:
        st.markdown("### 模型性能对比")
        
        df_sorted = detector.models_summary.sort_values('测试集准确率', ascending=False)
        
        # 柱状图
        fig, ax = plt.subplots(figsize=(14, 8))
        colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(df_sorted)))
        bars = ax.barh(df_sorted['模型名称'], df_sorted['测试集准确率'], color=colors)
        
        ax.set_xlabel('准确率', fontsize=12)
        ax.set_title('各模型准确率对比', fontsize=14, fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        
        for bar, acc in zip(bars, df_sorted['测试集准确率']):
            ax.text(acc + 0.001, bar.get_y() + bar.get_height()/2, 
                   f'{acc:.4f}', va='center', fontsize=10)
        
        plt.tight_layout()
        st.pyplot(fig)
        
        # 数据表
        st.dataframe(df_sorted.style.format({
            '测试集准确率': '{:.4f}',
            '精确率': '{:.4f}',
            '召回率': '{:.4f}',
            'F1 分数': '{:.4f}'
        }), use_container_width=True)
    
    # 特征重要性分析
    st.markdown("---")
    st.markdown("### Top 模型特征重要性")
    
    selected_model = st.selectbox(
        "选择要分析的模型",
        list(detector.models.keys()),
        key=""
    )
    
    if selected_model:
        model = detector.models[selected_model]
        
        if hasattr(model, 'feature_importances_'):
            importance = model.feature_importances_
            
            # 创建 DataFrame
            importance_df = pd.DataFrame({
                '特征名': detector.final_features,
                '重要性': importance
            }).sort_values('重要性', ascending=False)
            
            # 绘制 Top 15
            fig, ax = plt.subplots(figsize=(12, 8))
            top15 = importance_df.head(15)
            colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(top15)))
            
            ax.barh(range(len(top15)), top15['重要性'], color=colors)
            ax.set_yticks(range(len(top15)))
            ax.set_yticklabels(top15['特征名'], fontsize=10)
            ax.set_xlabel('重要性得分', fontsize=12)
            ax.set_title(f'{selected_model} - Top 15 重要特征', fontsize=14, fontweight='bold')
            ax.invert_yaxis()
            ax.grid(axis='x', alpha=0.3)
            
            plt.tight_layout()
            st.pyplot(fig)
            
            # 显示详细数据
            with st.expander("查看完整特征重要性排名"):
                st.dataframe(importance_df.style.format({'重要性': '{:.6f}'}))


def main():
    """主函数"""
    
    # 初始化 session_state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'show_register' not in st.session_state:
        st.session_state.show_register = False
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None
    
    # 检查登录状态
    if not st.session_state.logged_in:
        # 显示登录页面
        show_login_page()
        return
    
    # 已登录，显示侧边栏和主界面
    with st.sidebar:
        # 用户信息
        st.markdown(f"""
        <div style="background-color: #e3f2fd; padding: 15px; border-radius: 10px; margin-bottom: 20px;">
            <p style="margin: 0; color: #1976d2;"><strong>👤 欢迎:</strong> {st.session_state.current_user}</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🚪 退出登录", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.current_user = None
            st.rerun()
        
        st.markdown("---")
        
        st.image("https://img.icons8.com/color/96/000000/shield.png", width=80)
        st.title("导航菜单")
        
        menu_options = {
            "🏠 首页": "home",
            "🔍 单条检测": "single",
            "📁 批量检测": "batch",
            "📈 模型分析": "analysis"
        }
        
        selection = st.radio("选择功能", list(menu_options.keys()))
        page = menu_options[selection]
        
        st.markdown("---")
        st.markdown("### ℹ️ 系统信息")
        st.info("""
        **版本**: v1.0.0  
        **特征数**: 15 个精选特征  
        **支持类别**: 17 种攻击类型  
        **开发时间**: 2026 年
        """)
    
    # 初始化检测器
    detector = init_detector()
    
    # 根据选择显示页面
    if page == "home":
        show_home_page(detector)
    elif page == "single":
        show_single_prediction(detector)
    elif page == "batch":
        show_batch_detection(detector)
    elif page == "analysis":
        show_model_analysis(detector)


if __name__ == "__main__":
    main()
