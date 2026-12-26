"""
垃圾邮件分类系统 - Web 可视化界面 (Streamlit)
包含所有 7 个功能模块
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import re
import os
from PIL import Image
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, classification_report
import json
from collections import Counter
import hashlib
import sqlite3
from datetime import datetime

# 页面配置
st.set_page_config(
    page_title="垃圾邮件分类系统",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# 工具函数
# ============================================

def init_db():
    """初始化数据库，创建用户表"""
    conn = sqlite3.connect('data/users.db')
    cursor = conn.cursor()
    
    # 创建用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def hash_password(password):
    """使用 SHA-256 加密密码"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(username, password, email=None):
    """创建新用户"""
    try:
        init_db()
        conn = sqlite3.connect('data/users.db')
        cursor = conn.cursor()
        
        password_hash = hash_password(password)
        cursor.execute(
            'INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)',
            (username, password_hash, email)
        )
        
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        # 用户名已存在
        return False

def verify_user(username, password):
    """验证用户名和密码"""
    try:
        init_db()
        conn = sqlite3.connect('data/users.db')
        cursor = conn.cursor()
        
        password_hash = hash_password(password)
        cursor.execute(
            'SELECT id, username, email FROM users WHERE username = ? AND password_hash = ?',
            (username, password_hash)
        )
        
        user = cursor.fetchone()
        
        if user:
            # 更新最后登录时间
            cursor.execute(
                'UPDATE users SET last_login = ? WHERE username = ?',
                (datetime.now(), username)
            )
            conn.commit()
        
        conn.close()
        return user
    except Exception as e:
        print(f"验证失败：{e}")
        return None

def get_user_info(username):
    """获取用户信息"""
    try:
        conn = sqlite3.connect('data/users.db')
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT id, username, email, created_at, last_login FROM users WHERE username = ?',
            (username,)
        )
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return {
                'id': user[0],
                'username': user[1],
                'email': user[2],
                'created_at': user[3],
                'last_login': user[4]
            }
        return None
    except Exception as e:
        print(f"获取用户信息失败：{e}")
        return None

def extract_subject(email_text):
    """
    增强的主题提取函数
    支持多种邮件格式、MIME 编码、多行主题等
    """
    if not email_text or len(email_text) < 10:
        return ""
    
    # 清理 MIME 编码（如 =?UTF-8?B?...?=）
    email_text = re.sub(r'=\?.*?\?=', '', email_text)
    
    # 匹配 Subject 行（支持多行 continuation）
    subject_pattern = r'Subject:\s*(.*?)(?=\n[A-Z]|$)'
    match = re.search(subject_pattern, email_text, re.IGNORECASE | re.DOTALL)
    
    if match:
        subject = match.group(1).strip()
        # 处理多行主题（去除 continuation 空格）
        subject = re.sub(r'\n\s+', ' ', subject)
        # 清理 HTML 标签
        subject = re.sub(r'<[^>]+>', '', subject)
        # 去除引号和回复标记
        subject = re.sub(r'^(Re:|Fw:|Fwd:)\s*', '', subject, flags=re.IGNORECASE)
        # 清理 MIME 编码残留
        subject = re.sub(r'=\?.*?\?=', lambda m: m.group(0)[2:-2], subject)
        return subject.strip()
    
    return ""

def extract_sender(email_text):
    """
    增强的发件人提取函数
    支持多种发件人格式
    """
    if not email_text or len(email_text) < 10:
        return ""
    
    # 模式 1: From: "Name" <example@example.org>
    from_pattern = r'From:\s*["\']?([^"\'>\s][^"\'>]*?)["\']?\s*<([^>]+)>'
    match = re.search(from_pattern, email_text, re.IGNORECASE)
    if match:
        name = match.group(1).strip()
        email = match.group(2).strip()
        return f"{name} <{email}>" if name else email
    
    # 模式 2: From: example@example.org
    from_pattern2 = r'From:\s*([^\s\n\r<]+@[^\s\n\r>]+)'
    match2 = re.search(from_pattern2, email_text, re.IGNORECASE)
    if match2:
        return match2.group(1).strip()
    
    # 模式 3: From: any text
    from_pattern3 = r'From:\s*([^\n\r]+)'
    match3 = re.search(from_pattern3, email_text, re.IGNORECASE)
    if match3:
        return match3.group(1).strip()
    
    return ""

def extract_date(email_text):
    """
    从邮件头中提取日期
    返回标准化的日期字符串
    """
    if not email_text or len(email_text) < 10:
        return ""
    
    # 常见的 Date 模式
    date_patterns = [
        # RFC 2822: Date: Mon, 1 Jan 2024 12:00:00 +0000
        r'Date:\s*([A-Za-z]{3},\s*\d{1,2}\s+[A-Za-z]{3}\s+\d{4})',
        # ISO: Date: 2024-01-01
        r'Date:\s*(\d{4}-\d{2}-\d{2})',
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, email_text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    
    return ""

def extract_body(email_text):
    """
    增强的邮件正文提取函数
    智能识别正文内容，去除引用和签名
    支持 MIME multipart 和 HTML 邮件
    """
    if not email_text or len(email_text) < 10:
        return ""
    
    # 尝试提取 MIME multipart 中的文本/HTML 部分
    body = None
    
    # 模式 1: 提取 text/html 部分
    html_match = re.search(r'Content-Type:\s*text/html.*?\n\n(.*?)(?=--|$)', email_text, re.DOTALL | re.IGNORECASE)
    if html_match:
        html_content = html_match.group(1).strip()
        # 清理 HTML 标签
        body = re.sub(r'<[^>]+>', ' ', html_content)
        body = re.sub(r'\s+', ' ', body)
    
    # 模式 2: 提取 text/plain 部分
    if not body:
        text_match = re.search(r'Content-Type:\s*text/plain.*?\n\n(.*?)(?=--|$)', email_text, re.DOTALL | re.IGNORECASE)
        if text_match:
            body = text_match.group(1).strip()
    
    # 模式 3: 传统方式 - 找到第一个空行后的内容
    if not body:
        lines = email_text.split('\n')
        body_start = 0
        for i, line in enumerate(lines):
            if line.strip() == '':
                body_start = i + 1
                break
        
        body_lines = lines[body_start:]
        
        # 去除 MIME boundary 行
        cleaned_lines = []
        for line in body_lines:
            stripped = line.strip()
            # 跳过 MIME boundary
            if stripped.startswith('----') or stripped.startswith('--===='):
                continue
            # 去除引用内容（以 > 开头的行）
            if stripped.startswith('>'):
                continue
            cleaned_lines.append(line)
        
        body = '\n'.join(cleaned_lines)
    
    # 清理 HTML 标签（如果还有残留）
    body = re.sub(r'<[^>]+>', ' ', body)
    # 清理特殊字符
    body = re.sub(r'\s+', ' ', body)
    # 去除签名（-- 之后的内容）
    if '--' in body:
        body = body.split('--')[0]
    # 清理转发标记
    body = re.sub(r'-+ Forwarded Message -+', '', body, flags=re.IGNORECASE)
    # 清理 MIME 相关内容
    body = re.sub(r'Content-Type:.*?\n', ' ', body, flags=re.IGNORECASE)
    body = re.sub(r'Content-Transfer-Encoding:.*?\n', ' ', body, flags=re.IGNORECASE)
    
    return body.strip()

def clean_text(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'http[s]?://\S+', ' url ', text)
    text = re.sub(r'\S+@\S+', ' email ', text)
    text = re.sub(r'\d+', ' num ', text)
    text = re.sub(r'[^a-z\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()

@st.cache_resource
def load_all_models():
    """加载所有模型"""
    models = {}
    model_names = {
        'naive_bayes': '朴素贝叶斯',
        'logistic_regression': '逻辑回归',
        'random_forest': '随机森林',
        'linear_svm': '线性 SVM'
    }
    
    for key, name in model_names.items():
        try:
            model_path = f"models/spam_classifier_{key}.pkl"
            if os.path.exists(model_path):
                models[key] = joblib.load(model_path)
        except Exception as e:
            print(f"加载模型 {name} 失败：{e}")
    
    return models, model_names

@st.cache_resource
def load_chi2_selector():
    """加载卡方特征选择器"""
    chi2_path = "models/chi2_selector.pkl"
    if os.path.exists(chi2_path):
        try:
            return joblib.load(chi2_path)
        except Exception as e:
            print(f"加载卡方选择器失败：{e}")
    return None

@st.cache_data
def load_chi2_metadata():
    """加载卡方特征选择的元数据"""
    try:
        with open("models/chi2_feature_selection.json", 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None

@st.cache_resource
def load_vectorizer():
    """加载 TF-IDF 向量化器"""
    # 尝试多个可能的文件名
    possible_paths = [
        "models/tfidf_vectorizer.pkl",
        "models/tfidf_vectorizer_optimized.pkl"
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return joblib.load(path)
    
    return None

@st.cache_data
def load_metadata():
    try:
        with open("models/logistic_regression_metadata.json", 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None

@st.cache_data
def load_sample_data():
    try:
        # 使用增强后的数据
        df = pd.read_csv("data/email_for_modeling_enhanced.csv", encoding='utf-8-sig')
        # 创建 text 列
        df['text'] = df['processed_text'].fillna('')
        return df
    except Exception as e:
        st.error(f"数据加载失败：{e}")
        return None

@st.cache_data
def load_data_with_split():
    """加载包含数据集划分信息的 CSV 文件"""
    try:
        df = pd.read_csv("data/data_with_split.csv", encoding='utf-8-sig')
        return df
    except Exception as e:
        print(f"加载划分数据失败：{e}")
        return None

@st.cache_data
def load_validation_set():
    """加载验证集数据"""
    try:
        df = pd.read_csv("data/validation_set.csv", encoding='utf-8-sig')
        if 'processed_text' in df.columns:
            df['text'] = df['processed_text'].fillna('')
        return df
    except Exception as e:
        print(f"加载验证集失败：{e}")
        return None

@st.cache_data
def load_test_set():
    """加载测试集数据"""
    try:
        df = pd.read_csv("data/test_set.csv", encoding='utf-8-sig')
        if 'processed_text' in df.columns:
            df['text'] = df['processed_text'].fillna('')
        return df
    except Exception as e:
        print(f"加载测试集失败：{e}")
        return None

# ============================================
# 侧边栏
# ============================================

st.sidebar.title("📧 导航菜单")
st.sidebar.markdown("---")

pages = {
    "🏠 首页": "home",
    "🔐 登录": "login",
    "📝 注册": "register", 
    "📤 文本提取": "extract",
    "🧹 数据清洗": "clean",
    "🔮 算法预测": "predict",
    "📊 数据可视化": "data_viz",
    "🤖 模型可视化": "model_viz"
}

selection = st.sidebar.radio("选择功能:", list(pages.keys()))
current_page = pages[selection]

# ============================================
# 用户认证状态显示
# ============================================

if st.session_state.get('logged_in', False):
    username = st.session_state['username']
    user_info = get_user_info(username)
    
    with st.sidebar:
        st.markdown("---")
        st.success(f"👤 **{username}**")
        
        if user_info:
            st.caption(f"注册时间：{user_info['created_at'][:10] if user_info['created_at'] else 'N/A'}")
            if user_info.get('last_login'):
                st.caption(f"最后登录：{str(user_info['last_login'])[:19]}")
        
        if st.button("退出登录", use_container_width=True, key=""):
            st.session_state['logged_in'] = False
            st.session_state['username'] = None
            st.rerun()
else:
    with st.sidebar:
        st.markdown("---")
        st.info("🔐 **未登录**\n\n请先登录或注册以使用完整功能")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("登录", use_container_width=True):
                current_page = 'login'
                st.rerun()
        with col2:
            if st.button("注册", use_container_width=True):
                current_page = 'register'
                st.rerun()

# ============================================
# 1. 首页
# ============================================

if current_page == "home":
    st.markdown('<h1 style="text-align:center;color:#1f77b4;">📧 垃圾邮件智能分类系统</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**🎯 系统功能**\n\n- 智能文本提取\n- 自动化清洗\n- 多算法预测\n- 可视化分析")
    with col2:
        st.success("**🔬 核心算法**\n\n- 逻辑回归 93.66%\n- 线性 SVM 93.55%\n- 随机森林 91.86%\n- 朴素贝叶斯 91.59%")
    with col3:
        st.warning("**💡 技术亮点**\n\n- TF-IDF + N-gram\n- 4 个模型同时预测\n- 实时预测\n- 交互式可视化")
    
    st.markdown("---")
    sample_data = load_sample_data()
    if sample_data is not None:
        c1, c2, c3, c4 = st.columns(4)
        total = len(sample_data)
        spam = (sample_data['label']==1).sum()
        ham = (sample_data['label']==0).sum()
        
        # 计算百分比
        spam_pct = spam / total * 100 if total > 0 else 0
        ham_pct = ham / total * 100 if total > 0 else 0
        
        c1.metric("总样本数", f"{total:,}", help="数据集包含的邮件总数")
        c2.metric("🚫 垃圾邮件", f"{spam:,}", f"{spam_pct:.1f}%", help="标记为垃圾邮件的数量 (label=1)")
        c3.metric("✅ 正常邮件", f"{ham:,}", f"{ham_pct:.1f}%", help="标记为正常邮件的数量 (label=0)")
        c4.metric("最高准确率", "93.66%", "逻辑回归（测试集）")

# ============================================
# 2. 登录
# ============================================

elif current_page == "login":
    st.markdown('<h1 style="text-align:center;">🔐 用户登录</h1>', unsafe_allow_html=True)
    
    # 检查是否已登录
    if st.session_state.get('logged_in', False):
        st.success(f"✓ 您已登录为：{st.session_state['username']}")
        if st.button("退出登录"):
            st.session_state['logged_in'] = False
            st.session_state['username'] = None
            st.rerun()
    else:
        with st.form("login_form"):
            username = st.text_input("用户名", placeholder="请输入用户名")
            password = st.text_input("密码", type="password", placeholder="请输入密码")
            
            col1, col2 = st.columns([3, 1])
            with col1:
                submit = st.form_submit_button("登录", use_container_width=True)
            with col2:
                if st.form_submit_button("注册 →", use_container_width=True):
                    current_page = 'register'
            
            if submit:
                if not username or not password:
                    st.error("❌ 请输入用户名和密码")
                else:
                    # 验证用户
                    user = verify_user(username, password)
                    
                    if user:
                        st.session_state['logged_in'] = True
                        st.session_state['username'] = username
                        st.success(f"✓ 欢迎，{username}!")
                        st.balloons()
                        st.info("正在跳转到首页...")
                        st.rerun()
                    else:
                        st.error("❌ 用户名或密码错误，请重试")
        
        # 演示账户提示
        with st.expander("💡 演示账户说明"):
            st.info("""
**首次使用？请先注册！**

- 这是毕业设计演示系统
- 用户名不能少于 3 个字符
- 密码不能少于 6 个字符
- 请使用邮箱格式注册（可选）

**测试账户**（如有）:
- 用户名：admin / 密码：请在本地配置初始密码
- 用户名：user / 密码：请在本地配置初始密码
""")

# ============================================
# 3. 注册
# ============================================

elif current_page == "register":
    st.markdown('<h1 style="text-align:center;">📝 用户注册</h1>', unsafe_allow_html=True)
    
    with st.form("register_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            new_user = st.text_input("用户名 *", placeholder="至少 3 个字符", help="用户名必须唯一，且不能少于 3 个字符")
            email = st.text_input("邮箱", placeholder="example@example.org", help="用于找回密码（可选）")
        
        with col2:
            pwd = st.text_input("密码 *", type="password", placeholder="至少 6 个字符", help="密码长度至少 6 个字符")
            confirm = st.text_input("确认密码 *", type="password", placeholder="再次输入密码")
        
        # 密码强度提示
        if pwd:
            strength_col = st.columns(3)
            with strength_col[0]:
                if len(pwd) >= 6:
                    st.success("✓ 长度合格")
                else:
                    st.error("✗ 太短")
            with strength_col[1]:
                if any(c.isupper() for c in pwd):
                    st.success("✓ 大写字母")
                else:
                    st.warning("△ 建议大写")
            with strength_col[2]:
                if any(c.isdigit() for c in pwd):
                    st.success("✓ 数字")
                else:
                    st.warning("△ 建议数字")
        
        if st.form_submit_button("立即注册", use_container_width=True):
            # 验证输入
            if not new_user or len(new_user) < 3:
                st.error("❌ 用户名至少 3 个字符")
            elif not pwd or len(pwd) < 6:
                st.error("❌ 密码至少 6 个字符")
            elif pwd != confirm:
                st.error("❌ 两次输入的密码不一致")
            else:
                # 创建用户
                success = create_user(new_user, pwd, email)
                
                if success:
                    st.success(f"✓ {new_user} 注册成功!")
                    st.balloons()
                    st.info("正在跳转到登录页面...")
                    current_page = 'login'
                    st.rerun()
                else:
                    st.error(f"❌ 用户名 '{new_user}' 已被注册，请更换用户名或登录")
    
    # 显示已有账户链接
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("← 返回登录", use_container_width=True):
            current_page = 'login'
            st.rerun()

# ============================================
# 4. 文本提取
# ============================================

elif current_page == "extract":
    # 检查登录状态
    if not st.session_state.get('logged_in', False):
        st.warning("🔐 请先登录以访问文本提取功能")
        st.info("💡 提示：点击侧边栏的'登录'按钮进行登录")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("前往登录 →", use_container_width=True, type="primary"):
                current_page = 'login'
                st.rerun()
        with col2:
            if st.button("注册新账户", use_container_width=True):
                current_page = 'register'
                st.rerun()
        st.stop()
    
    st.markdown('<h1 style="text-align:center;">📤 邮件文本提取</h1>', unsafe_allow_html=True)
    st.markdown("从原始邮件中自动提取主题、发件人、日期和正文内容")
    
    # 提供示例邮件按钮
    col_sample1, col_sample2 = st.columns([3, 1])
    with col_sample1:
        sample_email_example = """From: "John Doe" <example@example.org>
Date: Mon, 15 Jan 2024 10:30:00 +0800
Subject: Meeting Reminder - Project Discussion

Hi Team,

This is a reminder about our meeting tomorrow at 2 PM.
We will discuss the project progress and next steps.

Best regards,
John
-- 
John Doe
Senior Manager"""
    
    with col_sample2:
        if st.button("📋 加载示例", use_container_width=True):
            st.session_state['sample_email'] = sample_email_example
        else:
            st.session_state.get('sample_email', '')
    
    raw_email = st.text_area(
        "粘贴原始邮件内容:",
        value=st.session_state.get('sample_email', ''),
        height=300,
        placeholder="From: example@example.org\nSubject: Test Email\n\nThis is the email body..."
    )
    
    if st.button("开始提取", use_container_width=True, type="primary"):
        if raw_email:
            # 提取所有字段
            subject = extract_subject(raw_email)
            sender = extract_sender(raw_email)
            date = extract_date(raw_email)
            body = extract_body(raw_email)
            
            st.success("✓ 提取完成!")
            
            # 显示提取的元数据
            st.subheader("📋 邮件元数据")
            col_meta1, col_meta2, col_meta3 = st.columns(3)
            
            with col_meta1:
                st.markdown("**📌 主题**")
                if subject:
                    st.info(subject)
                    st.caption(f"长度：{len(subject)} 字符")
                else:
                    st.warning("未检测到主题")
            
            with col_meta2:
                st.markdown("**👤 发件人**")
                if sender:
                    st.info(sender)
                else:
                    st.warning("未检测到发件人")
            
            with col_meta3:
                st.markdown("**📅 日期**")
                if date:
                    st.info(date)
                else:
                    st.warning("未检测到日期")
            
            # 显示正文
            st.subheader("📄 提取的正文")
            if body:
                st.text_area("正文内容", body, height=250)
                st.caption(f"字符数：{len(body)}, 词数：{len(body.split())}")
                
                # 正文统计信息
                col_stats1, col_stats2, col_stats3 = st.columns(3)
                with col_stats1:
                    avg_word_len = len(body) / len(body.split()) if body.split() else 0
                    st.metric("平均词长", f"{avg_word_len:.1f}")
                with col_stats2:
                    sentence_count = body.count('.') + body.count('!') + body.count('?')
                    st.metric("句子数量", sentence_count)
                with col_stats3:
                    paragraph_count = len(body.split('\n'))
                    st.metric("段落数量", paragraph_count)
            else:
                st.warning("未检测到正文内容")
            
            # 保存到 session state
            st.session_state['extracted_subject'] = subject
            st.session_state['extracted_sender'] = sender
            st.session_state['extracted_date'] = date
            st.session_state['extracted_body'] = body
            
            # 一键复制功能
            st.markdown("---")
            st.markdown("**💾 导出选项**")
            col_export1, col_export2 = st.columns(2)
            with col_export1:
                st.code(f"主题：{subject}\n发件人：{sender}\n日期：{date}\n\n正文:\n{body}", language="text")
            with col_export2:
                st.download_button(
                    label="📥 下载提取结果",
                    data=f"Subject: {subject}\nSender: {sender}\nDate: {date}\n\nBody:\n{body}",
                    file_name="extracted_email.txt",
                    mime="text/plain",
                    use_container_width=True
                )
        else:
            st.warning("请输入邮件内容")

# ============================================
# 5. 数据清洗
# ============================================

elif current_page == "clean":
    # 检查登录状态
    if not st.session_state.get('logged_in', False):
        st.warning("🔐 请先登录以访问数据清洗功能")
        st.info("💡 提示：点击侧边栏的'登录'按钮进行登录")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("前往登录 →", use_container_width=True, type="primary"):
                current_page = 'login'
                st.rerun()
        with col2:
            if st.button("注册新账户", use_container_width=True):
                current_page = 'register'
                st.rerun()
        st.stop()
    
    st.markdown('<h1 style="text-align:center;">🧹 数据清洗</h1>', unsafe_allow_html=True)
    st.markdown("对提取的文本进行清洗、分词、去停用词等处理")
    
    # 使用之前提取的内容或手动输入
    extracted_subject = st.session_state.get('extracted_subject', '')
    extracted_body = st.session_state.get('extracted_body', '')
    
    # 默认显示合并后的文本（主题 + 正文），与训练模型一致
    default_combined = f"{extracted_subject} {extracted_body}".strip()
    
    # 提供选项：只清洗正文 或 清洗完整文本（主题 + 正文）
    st.subheader("📝 清洗模式选择")
    clean_mode = st.radio(
        "选择要清洗的内容:",
        options=["完整文本 (主题 + 正文)", "仅正文", "仅主题"],
        horizontal=True,
        index=0 if default_combined else 1
    )
    
    # 根据模式设置默认文本
    if clean_mode == "完整文本 (主题 + 正文)":
        default_text = default_combined
        st.info("ℹ️ 使用完整文本（主题 + 正文），与模型训练时的输入一致")
    elif clean_mode == "仅正文":
        default_text = extracted_body
    else:  # 仅主题
        default_text = extracted_subject
    
    input_text = st.text_area(
        "输入要清洗的文本:",
        value=default_text,
        height=250,
        placeholder="请输入邮件内容..."
    )
    
    col1, col2, col3 = st.columns(3)
    with col1:
        do_lowercase = st.checkbox("转小写", value=True)
        do_url = st.checkbox("去除 URL", value=True)
    with col2:
        do_email = st.checkbox("去除邮箱", value=True)
        do_number = st.checkbox("去除数字", value=True)
    with col3:
        do_tokenize = st.checkbox("分词", value=True)
        do_stopwords = st.checkbox("去除停用词", value=True)
    
    if st.button("开始清洗", use_container_width=True):
        if input_text:
            cleaned = input_text
            
            steps = []
            if do_lowercase:
                cleaned = cleaned.lower()
                steps.append("✓ 转小写")
            
            if do_url:
                cleaned = re.sub(r'http[s]?://\S+', ' url ', cleaned)
                steps.append("✓ 去除 URL")
            
            if do_email:
                cleaned = re.sub(r'\S+@\S+', ' email ', cleaned)
                steps.append("✓ 去除邮箱")
            
            if do_number:
                cleaned = re.sub(r'\d+', ' num ', cleaned)
                steps.append("✓ 去除数字")
            
            cleaned = re.sub(r'[^a-z\s]', ' ', cleaned)
            cleaned = re.sub(r'\s+', ' ', cleaned).strip()
            steps.append("✓ 清理特殊字符")
            
            st.success("✓ 清洗完成!")
            st.info("清洗步骤：" + " → ".join(steps))
            
            # 显示模式提示
            if clean_mode == "完整文本 (主题 + 正文)":
                st.caption("📌 当前使用完整文本（主题 + 正文），与模型训练时的输入格式一致")
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("清洗前")
                st.text_area("原始文本", input_text, height=200, key="")
                st.caption(f"字符数：{len(input_text)}, 词数：{len(input_text.split())}")
            
            with col2:
                st.subheader("清洗后")
                st.text_area("清洗后文本", cleaned, height=200, key="")
                st.caption(f"字符数：{len(cleaned)}, 词数：{len(cleaned.split())}")
            
            if do_tokenize:
                tokens = cleaned.split()
                st.subheader("分词结果")
                st.write(tokens[:50])  # 显示前 50 个词
                
                if do_stopwords:
                    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                                 'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been'}
                    filtered_tokens = [t for t in tokens if t not in stop_words]
                    st.subheader("去除停用词后")
                    st.write(filtered_tokens[:50])
                    st.caption(f"原始词数：{len(tokens)} → 过滤后：{len(filtered_tokens)}")
            
            st.session_state['cleaned_text'] = cleaned

# ============================================
# 6. 算法预测
# ============================================

elif current_page == "predict":
    # 检查登录状态
    if not st.session_state.get('logged_in', False):
        st.warning("🔐 请先登录以访问算法预测功能")
        st.info("💡 提示：点击侧边栏的'登录'按钮进行登录")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("前往登录 →", use_container_width=True, type="primary"):
                current_page = 'login'
                st.rerun()
        with col2:
            if st.button("注册新账户", use_container_width=True):
                current_page = 'register'
                st.rerun()
        st.stop()
    
    st.markdown('<h1 style="text-align:center;">🔮 算法预测</h1>', unsafe_allow_html=True)
    st.markdown("使用四种机器学习算法进行垃圾邮件检测")
    
    # 加载所有模型和向量化器
    models, model_names = load_all_models()
    vectorizer = load_vectorizer()
    chi2_selector = load_chi2_selector()
    chi2_metadata = load_chi2_metadata()
    
    if not models:
        st.error("❌ 未找到任何模型，请先运行训练脚本")
        st.stop()
    
    # 显示已加载的模型
    st.success(f"✓ 已加载 {len(models)} 个模型：{', '.join([model_names[k] for k in models.keys()])}")
    
    # 显示特征工程信息
    if chi2_metadata:
        with st.expander("📊 特征工程信息"):
            st.info(f"""
            **特征提取流程**:
            - TF-IDF 原始特征数：{chi2_metadata.get('original_features', 'N/A')}
            - 卡方选择后特征数：{chi2_metadata.get('selected_features', 'N/A')}
            - 特征保留比例：{chi2_metadata.get('selection_ratio', 0)*100:.1f}%
            """)
    
    predict_text = st.text_area(
        "输入要预测的邮件内容:",
        value=st.session_state.get('cleaned_text', ''),
        height=200,
        placeholder="请输入邮件内容..."
    )
    
    if st.button("开始预测", use_container_width=True):
        if predict_text:
            st.subheader("🎯 预测结果")
            
            # 如果没有向量化器，尝试使用旧模型
            if vectorizer is None:
                st.warning("⚠️ 未找到 TF-IDF 向量化器，使用原始模型（可能不准确）")
            
            results = {}
            for model_key, model in models.items():
                try:
                    # 如果有向量化器，先转换文本
                    if vectorizer is not None:
                        # 清洗文本
                        cleaned_text = clean_text(predict_text)
                        # TF-IDF 转换
                        text_features = vectorizer.transform([cleaned_text])
                        
                        # 应用卡方特征选择（如果可用）
                        if chi2_selector is not None:
                            text_features_chi2 = chi2_selector.transform(text_features)
                        else:
                            text_features_chi2 = text_features
                            if chi2_metadata:
                                st.caption("ℹ️ 未找到卡方选择器，使用原始 TF-IDF 特征")
                        
                        # 预测
                        prediction = model.predict(text_features_chi2)[0]
                        
                        # 获取概率（LinearSVC 需要特殊处理）
                        if hasattr(model, 'predict_proba'):
                            proba = model.predict_proba(text_features_chi2)[0]
                        else:
                            # LinearSVC 使用决策函数值转换为概率
                            decision = model.decision_function(text_features_chi2)[0]
                            # 使用 sigmoid 转换到 [0, 1]
                            from scipy.special import expit
                            prob_positive = expit(decision)
                            proba = np.array([1 - prob_positive, prob_positive])
                    else:
                        # 直接使用原始文本（旧模型）
                        prediction = model.predict([predict_text])[0]
                        if hasattr(model, 'predict_proba'):
                            proba = model.predict_proba([predict_text])[0]
                        else:
                            decision = model.decision_function([predict_text])[0]
                            from scipy.special import expit
                            prob_positive = expit(decision)
                            proba = np.array([1 - prob_positive, prob_positive])
                    
                    label = "🚫 垃圾邮件" if prediction == 1 else "✅ 正常邮件"
                    confidence = max(proba) * 100
                    
                    results[model_key] = {
                        'label': label,
                        'confidence': confidence,
                        'proba': proba
                    }
                    
                    with st.expander(f"{model_names[model_key]} - {label}"):
                        st.write(f"**置信度**: {confidence:.2f}%")
                        st.write(f"**概率分布**:")
                        st.write(f"- 正常邮件：{proba[0]*100:.2f}%")
                        st.write(f"- 垃圾邮件：{proba[1]*100:.2f}%")
                        
                        # 进度条显示
                        st.progress(float(proba[1]))
                
                except Exception as e:
                    st.error(f"{model_names[model_key]} 预测失败：{str(e)}")
            
            # 投票结果
            if results:
                st.subheader("📊 综合判断")
                spam_count = sum(1 for r in results.values() if "垃圾" in r['label'])
                normal_count = len(results) - spam_count
                
                if spam_count >= 2:
                    st.error(f"⚠️ 判定为：**垃圾邮件** ({spam_count}:{normal_count})")
                elif normal_count >= 2:
                    st.success(f"✓ 判定为：**正常邮件** ({normal_count}:{spam_count})")
                else:
                    st.warning("⚖️ 结果不确定")
        else:
            st.warning("请输入文本")

# ============================================
# 7. 数据可视化
# ============================================

elif current_page == "data_viz":
    # 检查登录状态
    if not st.session_state.get('logged_in', False):
        st.warning("🔐 请先登录以访问数据可视化功能")
        st.info("💡 提示：点击侧边栏的'登录'按钮进行登录")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("前往登录 →", use_container_width=True, type="primary"):
                current_page = 'login'
                st.rerun()
        with col2:
            if st.button("注册新账户", use_container_width=True):
                current_page = 'register'
                st.rerun()
        st.stop()
    
    st.markdown('<h1 style="text-align:center;">📊 数据可视化</h1>', unsafe_allow_html=True)
    st.markdown("数据统计分析和分布展示")
    
    sample_data = load_sample_data()
    
    if sample_data is not None:
        # 基本统计
        st.subheader("📈 数据概览")
        c1, c2, c3 = st.columns(3)
        c1.metric("总记录数", len(sample_data))
        c2.metric("垃圾邮件数", (sample_data['label']==1).sum())
        c3.metric("正常邮件数", (sample_data['label']==0).sum())
        
        # ============================================
        # 新增：数据集划分展示
        # ============================================
        st.markdown("---")
        st.subheader("🔪 数据集划分")
        st.markdown("展示训练集、验证集和测试集的分布情况")
        
        data_with_split = load_data_with_split()
        
        if data_with_split is not None and 'split' in data_with_split.columns:
            # 显示划分统计
            col_split1, col_split2, col_split3 = st.columns(3)
            
            train_count = len(data_with_split[data_with_split['split'] == 'train'])
            val_count = len(data_with_split[data_with_split['split'] == 'val'])
            test_count = len(data_with_split[data_with_split['split'] == 'test'])
            
            col_split1.metric("训练集样本数", f"{train_count:,}", 
                            help=f"占比 {train_count/len(data_with_split)*100:.1f}%")
            col_split2.metric("验证集样本数", f"{val_count:,}", 
                            help=f"占比 {val_count/len(data_with_split)*100:.1f}%")
            col_split3.metric("测试集样本数", f"{test_count:,}", 
                            help=f"占比 {test_count/len(data_with_split)*100:.1f}%")
            
            # 划分饼图
            col_pie1, col_pie2 = st.columns(2)
            with col_pie1:
                split_counts = data_with_split['split'].value_counts()
                split_labels = {'train': '训练集', 'val': '验证集', 'test': '测试集'}
                labels_cn = [split_labels.get(s, s) for s in split_counts.index]
                
                fig_split = px.pie(
                    values=split_counts.values,
                    names=labels_cn,
                    title='数据集划分比例',
                    color_discrete_sequence=['#36D1DC', '#FFB74D', '#FF6B6B'],
                    hole=0.3
                )
                st.plotly_chart(fig_split, use_container_width=True)
            
            with col_pie2:
                # 每个集合的类别分布
                train_val_counts = data_with_split[data_with_split['split'] == 'train']['label'].value_counts().sort_index()
                val_val_counts = data_with_split[data_with_split['split'] == 'val']['label'].value_counts().sort_index()
                test_val_counts = data_with_split[data_with_split['split'] == 'test']['label'].value_counts().sort_index()
                
                split_label_df = pd.DataFrame({
                    '训练集': train_val_counts,
                    '验证集': val_val_counts,
                    '测试集': test_val_counts
                }).fillna(0)
                
                fig_bar = px.bar(
                    split_label_df,
                    title='各数据集的类别分布',
                    labels={'index': '类别', 'value': '样本数'},
                    color_discrete_map={0: '#36D1DC', 1: '#FF6B6B'}
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            
            # 显示每个集合的详细统计
            with st.expander("📊 查看详细统计信息"):
                st.write("**训练集统计**:")
                train_data = data_with_split[data_with_split['split'] == 'train']
                st.write(f"- 总样本数：{len(train_data):,}")
                st.write(f"- 正常邮件：{(train_data['label']==0).sum():,}")
                st.write(f"- 垃圾邮件：{(train_data['label']==1).sum():,}")
                st.write(f"- 垃圾邮件比例：{(train_data['label']==1).sum()/len(train_data)*100:.1f}%")
                
                st.write("\n**验证集统计**:")
                val_data = data_with_split[data_with_split['split'] == 'val']
                st.write(f"- 总样本数：{len(val_data):,}")
                st.write(f"- 正常邮件：{(val_data['label']==0).sum():,}")
                st.write(f"- 垃圾邮件：{(val_data['label']==1).sum():,}")
                st.write(f"- 垃圾邮件比例：{(val_data['label']==1).sum()/len(val_data)*100:.1f}%")
                
                st.write("\n**测试集统计**:")
                test_data = data_with_split[data_with_split['split'] == 'test']
                st.write(f"- 总样本数：{len(test_data):,}")
                st.write(f"- 正常邮件：{(test_data['label']==0).sum():,}")
                st.write(f"- 垃圾邮件：{(test_data['label']==1).sum():,}")
                st.write(f"- 垃圾邮件比例：{(test_data['label']==1).sum()/len(test_data)*100:.1f}%")
        else:
            st.info("ℹ️ 未找到数据集划分信息，请先运行训练脚本生成 data/data_with_split.csv")
        
        # 类别分布饼图
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("类别分布")
            # 明确指定 label 值和标签的映射
            label_counts = sample_data['label'].value_counts().sort_index()
            # label=0 是正常邮件，label=1 是垃圾邮件
            labels_map = {0: '正常邮件', 1: '垃圾邮件'}
            labels = [labels_map[label] for label in label_counts.index]
            
            fig_pie = px.pie(
                values=label_counts.values,
                names=labels,
                title='邮件类别分布',
                color_discrete_sequence=['#36D1DC', '#FF6B6B']
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            st.subheader("邮件长度分布")
            sample_data['text_length'] = sample_data['text'].str.len()
            fig_hist = px.histogram(
                sample_data,
                x='text_length',
                color='label',
                nbins=50,
                labels={'text_length': '字符数', 'label': '类别'},
                title='邮件长度分布直方图',
                color_discrete_map={0: '#36D1DC', 1: '#FF6B6B'}
            )
            st.plotly_chart(fig_hist, use_container_width=True)
        
        # 词云
        st.subheader("🔤 词云展示")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**正常邮件高频词**")
            ham_texts = sample_data[sample_data['label']==0]['text'].tolist()
            if ham_texts:
                ham_text = ' '.join(ham_texts[:500])
                wc_ham = WordCloud(width=400, height=300, background_color='white').generate(ham_text)
                fig_ham, ax_ham = plt.subplots(figsize=(6, 4))
                ax_ham.imshow(wc_ham, interpolation='bilinear')
                ax_ham.axis('off')
                st.pyplot(fig_ham)
        
        with col2:
            st.markdown("**垃圾邮件高频词**")
            spam_texts = sample_data[sample_data['label']==1]['text'].tolist()
            if spam_texts:
                spam_text = ' '.join(spam_texts[:500])
                wc_spam = WordCloud(width=400, height=300, background_color='white').generate(spam_text)
                fig_spam, ax_spam = plt.subplots(figsize=(6, 4))
                ax_spam.imshow(wc_spam, interpolation='bilinear')
                ax_spam.axis('off')
                st.pyplot(fig_spam)
        
        # ============================================
        # 数据处理前后对比
        # ============================================
        st.markdown("---")
        st.subheader("🔄 数据处理前后对比")
        st.markdown("展示原始文本与清洗后文本的差异")
        
        # 加载完整特征数据（包含原始主题和正文）
        try:
            full_data = pd.read_csv("data/email_features.csv", encoding='utf-8-sig')
            has_full_data = 'subject' in full_data.columns and 'body' in full_data.columns
        except:
            full_data = None
            has_full_data = False
        
        if has_full_data:
            # 显示示例数据 - 使用清洗前的 subject_clean 和 body_clean
            sample_emails = full_data[['subject', 'body', 'subject_clean', 'body_clean']].head(5)
            
            for idx, row in sample_emails.iterrows():
                with st.expander(f"📧 示例 {idx+1}: {str(row['subject'])[:80] if pd.notna(row['subject']) else '无主题'}"):
                    col_orig, col_clean = st.columns(2)
                    
                    with col_orig:
                        st.markdown("**📝 原始文本**")
                        original_subject = str(row['subject']) if pd.notna(row['subject']) else ""
                        original_body = str(row['body']) if pd.notna(row['body']) else ""
                        original_text = f"{original_subject}\n\n{original_body}"
                        st.text_area("原始内容", original_text[:500], height=300)
                        st.caption(f"字符数：{len(original_text)} | 词数：{len(original_text.split())}")
                    
                    with col_clean:
                        st.markdown("**✨ 清洗后文本**")
                        cleaned_subject = str(row['subject_clean']) if pd.notna(row['subject_clean']) else ""
                        cleaned_body = str(row['body_clean']) if pd.notna(row['body_clean']) else ""
                        cleaned_text = f"{cleaned_subject} {cleaned_body}".strip()
                        st.text_area("清洗后内容", cleaned_text[:500], height=300)
                        st.caption(f"字符数：{len(cleaned_text)} | 词数：{len(cleaned_text.split())}")
        else:
            st.info("ℹ️ 未找到完整的原始数据，仅显示处理后的文本示例")
            # 只显示处理后的文本
            for idx in range(min(3, len(sample_data))):
                with st.expander(f"📧 示例 {idx+1}"):
                    text = sample_data.iloc[idx]['text']
                    st.text_area("处理后文本", text[:500], height=200)
                    st.caption(f"字符数：{len(text)} | 词数：{len(text.split())}")
        
        # 统计对比图表
        st.markdown("### 📊 处理效果统计")
        
        # 计算长度变化 - 优先使用完整数据，如果没有则使用 processed_text
        if has_full_data and full_data is not None:
            # 使用完整特征数据计算原始长度和清洗后长度
            full_data['original_total'] = full_data.apply(
                lambda x: len(str(x['subject']) + ' ' + str(x['body'])) if pd.notna(x['subject']) and pd.notna(x['body']) else 0, 
                axis=1
            )
            full_data['cleaned_total'] = full_data.apply(
                lambda x: len(str(x['subject_clean']) + ' ' + str(x['body_clean'])) if pd.notna(x['subject_clean']) and pd.notna(x['body_clean']) else 0, 
                axis=1
            )
            
            avg_orig = full_data['original_total'].mean()
            avg_clean = full_data['cleaned_total'].mean()
            reduction_rate = (avg_orig - avg_clean) / avg_orig * 100 if avg_orig > 0 else 0
            
            col1, col2, col3 = st.columns(3)
            col1.metric("平均原始长度", f"{avg_orig:.0f} 字符",
                       help="原始主题 + 正文的总字符数")
            col2.metric("平均清洗后长度", f"{avg_clean:.0f} 字符",
                       help="清洗后主题 + 正文的总字符数")
            col3.metric("压缩率", f"{reduction_rate:.1f}%", 
                       help="文本长度减少的百分比")
            
            # 使用完整数据绘制图表
            plot_data = full_data
            orig_col = 'original_total'
            clean_col = 'cleaned_total'
        else:
            # 退而求其次，使用 processed_text 列（但这不是真正的原始数据）
            st.info("ℹ️ 使用 processed_text 列进行估算（缺少完整原始数据）")
            
            sample_data['original_length'] = sample_data['processed_text'].apply(
                lambda x: len(str(x)) if pd.notna(x) else 0
            )
            sample_data['cleaned_length'] = sample_data['processed_text'].apply(
                lambda x: len(str(x)) if pd.notna(x) else 0
            )
            
            avg_orig = sample_data['original_length'].mean()
            avg_clean = sample_data['cleaned_length'].mean()
            reduction_rate = (avg_orig - avg_clean) / avg_orig * 100 if avg_orig > 0 else 0
            
            col1, col2, col3 = st.columns(3)
            col1.metric("平均原始长度", f"{avg_orig:.0f} 字符")
            col2.metric("平均清洗后长度", f"{avg_clean:.0f} 字符")
            col3.metric("压缩率", f"{reduction_rate:.1f}%")
            
            plot_data = sample_data
            orig_col = 'original_length'
            clean_col = 'cleaned_length'
        
        # 长度对比直方图
        fig_hist_compare = px.histogram(
            plot_data,
            x=orig_col,
            opacity=0.7,
            nbins=50,
            title='原始文本长度分布',
            labels={'original_length': '字符数'},
            color_discrete_sequence=['#FF6B6B']
        )
        
        fig_hist_compare.add_trace(px.histogram(
            plot_data,
            x=clean_col,
            opacity=0.7,
            nbins=50,
            labels={'cleaned_length': '字符数'},
            color_discrete_sequence=['#36D1DC']
        ).data[0])
        
        fig_hist_compare.update_layout(
            title='📏 原始 vs 清洗后文本长度分布',
            xaxis_title='字符数',
            yaxis_title='邮件数量',
            showlegend=True
        )
        
        st.plotly_chart(fig_hist_compare, use_container_width=True)
        
        # 散点图对比
        fig_scatter = px.scatter(
            plot_data.sample(min(1000, len(plot_data))),  # 采样避免过多数据点
            x=orig_col,
            y=clean_col,
            color='label',
            opacity=0.5,
            title='🔍 原始长度 vs 清洗后长度关系',
            labels={'original_length': '原始字符数', 'cleaned_length': '清洗后字符数'},
            color_discrete_map={0: '#36D1DC', 1: '#FF6B6B'}
        )
        
        # 添加对角线（y=x）
        max_len = max(plot_data[orig_col].max(), plot_data[clean_col].max())
        fig_scatter.add_shape(
            type='line',
            x0=0, y0=0, x1=max_len, y1=max_len,
            line=dict(color='gray', dash='dash'),
            name='理想对角线'
        )
        
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        # ============================================
        # 整体数据对比图表
        # ============================================
        st.markdown("### 📊 整体数据统计对比")
        
        if has_full_data:
            # 计算完整数据的统计信息
            full_data['original_total'] = full_data.apply(
                lambda x: len(str(x['subject']) + ' ' + str(x['body'])) if pd.notna(x['subject']) and pd.notna(x['body']) else 0, 
                axis=1
            )
            full_data['cleaned_total'] = full_data.apply(
                lambda x: len(str(x['subject_clean']) + ' ' + str(x['body_clean'])) if pd.notna(x['subject_clean']) and pd.notna(x['body_clean']) else 0, 
                axis=1
            )
            
            # 1. 箱线图对比
            tab_box1, tab_box2 = st.tabs(["📦 箱线图", "📊 小提琴图"])
            
            with tab_box1:
                fig_box = px.box(
                    pd.DataFrame({
                        '类型': ['原始文本'] * len(full_data) + ['清洗后'] * len(full_data),
                        '长度': list(full_data['original_total']) + list(full_data['cleaned_total'])
                    }),
                    y='长度',
                    color='类型',
                    title='📦 原始 vs 清洗后文本长度箱线图',
                    color_discrete_sequence=['#FF6B6B', '#36D1DC']
                )
                fig_box.update_layout(showlegend=False)
                st.plotly_chart(fig_box, use_container_width=True)
            
            with tab_box2:
                fig_violin = px.violin(
                    pd.DataFrame({
                        '类型': ['原始文本'] * len(full_data) + ['清洗后'] * len(full_data),
                        '长度': list(full_data['original_total']) + list(full_data['cleaned_total'])
                    }),
                    y='长度',
                    color='类型',
                    box=True,
                    points='all',
                    title='🎻 原始 vs 清洗后文本长度小提琴图',
                    color_discrete_sequence=['#FF6B6B', '#36D1DC']
                )
                fig_violin.update_layout(showlegend=False)
                st.plotly_chart(fig_violin, use_container_width=True)
            
            # 2. 压缩率分布
            full_data['compression_rate'] = (
                (full_data['original_total'] - full_data['cleaned_total']) / 
                full_data['original_total'] * 100
            ).fillna(0).clip(lower=0)
            
            col_comp1, col_comp2 = st.columns(2)
            
            with col_comp1:
                fig_comp_hist = px.histogram(
                    full_data,
                    x='compression_rate',
                    nbins=50,
                    title='📉 文本压缩率分布',
                    labels={'compression_rate': '压缩率 (%)'},
                    color_discrete_sequence=['#95E1D3']
                )
                fig_comp_hist.update_xaxes(range=[0, 100])
                st.plotly_chart(fig_comp_hist, use_container_width=True)
            
            with col_comp2:
                avg_compression = full_data['compression_rate'].mean()
                median_compression = full_data['compression_rate'].median()
                
                st.metric("平均压缩率", f"{avg_compression:.1f}%")
                st.metric("中位数压缩率", f"{median_compression:.1f}%")
                
                # 按类别统计
                spam_comp = full_data[full_data['label']==1]['compression_rate'].mean()
                ham_comp = full_data[full_data['label']==0]['compression_rate'].mean()
                
                st.write(f"**🚫 垃圾邮件平均压缩率**: {spam_comp:.1f}%")
                st.write(f"**✅ 正常邮件平均压缩率**: {ham_comp:.1f}%")
            
            # 3. 词数对比
            full_data['original_words'] = full_data.apply(
                lambda x: len((str(x['subject']) + ' ' + str(x['body'])).split()) if pd.notna(x['subject']) and pd.notna(x['body']) else 0, 
                axis=1
            )
            full_data['cleaned_words'] = full_data.apply(
                lambda x: len((str(x['subject_clean']) + ' ' + str(x['body_clean'])).split()) if pd.notna(x['subject_clean']) and pd.notna(x['body_clean']) else 0, 
                axis=1
            )
            
            fig_words = px.scatter(
                full_data.sample(min(500, len(full_data))),
                x='original_words',
                y='cleaned_words',
                color='label',
                opacity=0.4,
                title='💬 原始词数 vs 清洗后词数',
                labels={'original_words': '原始词数', 'cleaned_words': '清洗后词数'},
                color_discrete_map={0: '#36D1DC', 1: '#FF6B6B'}
            )
            
            max_words = max(full_data['original_words'].max(), full_data['cleaned_words'].max())
            fig_words.add_shape(
                type='line',
                x0=0, y0=0, x1=max_words, y1=max_words,
                line=dict(color='gray', dash='dash')
            )
            
            st.plotly_chart(fig_words, use_container_width=True)
        
        st.info("""
        **💡 图表解读：**
        - **箱线图/小提琴图**: 展示数据分布的中位数、四分位数和异常值
        - **压缩率**: 文本长度减少的百分比，越高说明处理力度越大
        - **词数对比**: 显示清洗前后词汇量的变化
        """)

        st.info("""
        **💡 解读提示：**
        - 大部分点应该在对角线下方，说明清洗后文本变短了
        - 离对角线越远，说明处理力度越大
        - 正常邮件和垃圾邮件的处理效果可能有差异
        """)
    else:
        st.error("无法加载数据")

# ============================================
# 8. 模型可视化
# ============================================

elif current_page == "model_viz":
    # 检查登录状态
    if not st.session_state.get('logged_in', False):
        st.warning("🔐 请先登录以访问模型可视化功能")
        st.info("💡 提示：点击侧边栏的'登录'按钮进行登录")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("前往登录 →", use_container_width=True, type="primary"):
                current_page = 'login'
                st.rerun()
        with col2:
            if st.button("注册新账户", use_container_width=True):
                current_page = 'register'
                st.rerun()
        st.stop()
    
    st.markdown('<h1 style="text-align:center;">🤖 模型可视化与解释</h1>', unsafe_allow_html=True)
    st.markdown("展示模型性能对比和详细评估指标")
    
    # 导入增强可视化模块
    try:
        from visualizations_enhanced import main as viz_main
        viz_main()
    except Exception as e:
        st.error(f"加载可视化模块失败：{e}")
        st.info("请确保 visualizations_enhanced.py 文件存在")

# ============================================
# Footer
# ============================================

st.sidebar.markdown("---")
st.sidebar.info("""
**关于系统**
- 版本：v3.0 (快速训练版)
- 毕业设计项目
- 基于机器学习
- Streamlit + sklearn + Plotly
- 支持 4 个模型：朴素贝叶斯、逻辑回归、随机森林、线性 SVM
""")
