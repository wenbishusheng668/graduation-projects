# -*- coding: utf-8 -*-
"""
耳机评论情感分析与 LDA 主题挖掘可视化系统
基于 Streamlit 构建的交互式数据可视化平台
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
import warnings
from auth import init_db, register_user, login_user, check_username_exists

warnings.filterwarnings('ignore')

# 初始化数据库
init_db()

# ==================== 页面配置 ====================
st.set_page_config(
    page_title="耳机评论情感分析可视化系统",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== 自定义 CSS 样式 ====================
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    font-weight: bold;
    color: #1f77b4;
    text-align: center;
    margin-bottom: 1rem;
}
.sub-header {
    font-size: 1.5rem;
    font-weight: bold;
    color: #2c3e50;
    margin-top: 2rem;
    margin-bottom: 1rem;
}
.metric-card {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 0.5rem;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# ==================== 数据加载函数 ====================
@st.cache_data
def load_data():
    """加载所有必要的数据集"""
    try:
        # 加载合并后的数据集
        merged_df = pd.read_csv('Step5_Merged_Dataset.csv')
        
        # 加载主题结果
        topics_df = pd.read_csv('Step3_LDA_Topics_Result.csv')
        
        # 加载情感百分比矩阵
        sentiment_pct_df = pd.read_csv('Step5_Topic_Sentiment_Percentage.csv')
        
        return merged_df, topics_df, sentiment_pct_df
    except Exception as e:
        st.error(f"数据加载失败：{str(e)}")
        return None, None, None

# ==================== 会话状态初始化 ====================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = None

# ==================== 登录/注册页面 ====================
def login_page():
    """登录和注册页面"""
    st.markdown('<p class="main-header">🎧 用户登录</p>', unsafe_allow_html=True)
    st.markdown("---")
    
    # 选项卡：登录 vs 注册
    tab1, tab2 = st.tabs(["🔐 登录", "📝 注册"])
    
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
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
            else:
                st.warning("请输入用户名和密码")
    
    with tab2:
        st.subheader("新用户注册")
        
        reg_username = st.text_input("用户名", key="")
        reg_email = st.text_input("邮箱（可选）", key="")
        reg_password = st.text_input("密码", type="password", key="")
        reg_password_confirm = st.text_input("确认密码", type="password", key="")
        
        if st.button("注册", key="", use_container_width=True):
            if not reg_username or not reg_password:
                st.warning("用户名和密码不能为空")
            elif reg_password != reg_password_confirm:
                st.error("两次输入的密码不一致")
            elif len(reg_password) < 6:
                st.warning("密码长度至少为 6 位")
            else:
                success, message = register_user(reg_username, reg_password, reg_email)
                if success:
                    st.success(message)
                    st.info("注册成功！请登录")
                else:
                    st.error(message)

def logout():
    """登出用户"""
    st.session_state.logged_in = False
    st.session_state.username = None
    st.rerun()

# ==================== 主应用 ====================
def main_app():
    """主应用界面（登录后显示）"""
    st.sidebar.title("🎧 导航菜单")
    st.sidebar.markdown("---")
    
    # 导入模型预测和性能评估模块
    from model_predictor import SentimentPredictor, TopicPredictor
    from model_performance import ModelPerformanceEvaluator, load_and_evaluate_model, generate_performance_summary
    
    # 初始化预测器（使用缓存）
    @st.cache_resource
    def init_predictors():
        """初始化预测器"""
        sentiment_pred = None
        topic_pred = None
        
        try:
            sentiment_pred = SentimentPredictor()
            st.success("✅ SVM 情感预测器已加载")
        except Exception as e:
            st.warning(f"⚠️ SVM 预测器加载失败：{str(e)}")
        
        try:
            topic_pred = TopicPredictor()
            st.success("✅ LDA 主题预测器已加载")
        except Exception as e:
            st.warning(f"⚠️ LDA 预测器加载失败：{str(e)}")
        
        return sentiment_pred, topic_pred
    
    # 页面选择
    page = st.sidebar.radio(
        "选择页面",
        ["📊 系统总览", 
         "🔍 主题分布分析", 
         "❤️ 情感分析", 
         "📈 关联分析",
         "💬 评论详情",
         "🤖 模型预测",
         "📊 模型性能"],
        index=0
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info("""
    **技术栈**
    - Streamlit (Web 框架)
    - Plotly (交互式图表)
    - Pandas (数据处理)
    - LDA (主题模型)
    """)
    
    # 显示当前用户
    if st.session_state.username:
        st.sidebar.success(f"👤 欢迎：{st.session_state.username}")
        if st.sidebar.button("🚪 退出登录"):
            logout()
    
    # ==================== 主界面 ====================
    if page == "📊 系统总览":
        st.markdown('<p class="main-header">🎧 耳机评论情感分析与 LDA 主题挖掘可视化系统</p>', unsafe_allow_html=True)
        st.markdown("---")
        
        # 加载数据
        merged_df, topics_df, sentiment_pct_df = load_data()
        
        if merged_df is not None:
            # 关键指标展示
            col1, col2, col3, col4 = st.columns(4)

            total_comments = len(merged_df)
            total_topics = len(topics_df)
            positive_rate = (merged_df['sentiment_label'] == '正面').sum() / total_comments * 100
            negative_rate = (merged_df['sentiment_label'] == '负面').sum() / total_comments * 100

            with col1:
                st.metric(label="📝 总评论数", value=f"{total_comments:,}", delta=None)
            with col2:
                st.metric(label="🎯 主题数量", value=total_topics, delta=None)
            with col3:
                st.metric(label="😊 正面情感占比", value=f"{positive_rate:.2f}%", delta=f"{positive_rate - 34.43:.2f}%")
            with col4:
                st.metric(label="😞 负面情感占比", value=f"{negative_rate:.2f}%", delta=f"{negative_rate - 5.30:.2f}%")

            st.markdown("---")

            # 两个主要图表
            col_left, col_right = st.columns(2)

            with col_left:
                st.markdown('<p class="sub-header">📊 主题分布</p>', unsafe_allow_html=True)

                topic_counts = merged_df['dominant_topic_name'].value_counts().reset_index()
                topic_counts.columns = ['主题名称', '评论数量']

                fig_pie = px.pie(
                    topic_counts,
                    values='评论数量',
                    names='主题名称',
                    title='主题分布饼图',
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                fig_pie.update_layout(height=400)
                st.plotly_chart(fig_pie, use_container_width=True)

            with col_right:
                st.markdown('<p class="sub-header">❤️ 情感分布</p>', unsafe_allow_html=True)

                sentiment_counts = merged_df['sentiment_label'].value_counts().reset_index()
                sentiment_counts.columns = ['情感标签', '数量']

                # 定义颜色映射
                color_map = {'正面': '#2ecc71', '中性': '#95a5a6', '负面': '#e74c3c'}

                fig_bar = px.bar(
                    sentiment_counts,
                    x='情感标签',
                    y='数量',
                    title='整体情感分布',
                    color='情感标签',
                    color_discrete_map=color_map,
                    text_auto='.2s'
                )
                fig_bar.update_layout(height=400)
                st.plotly_chart(fig_bar, use_container_width=True)

            # 主题关键词预览
            st.markdown('<p class="sub-header">🔑 主题关键词预览</p>', unsafe_allow_html=True)

            for idx, row in topics_df.iterrows():
                with st.expander(f"**主题{row['topic_id']}: {row['topic_name']}**"):
                    st.write(f"**Top 10 关键词**: {row['top_10_words']}")
                    st.write(f"**关键词权重**: {row['top_10_probs']}")

    elif page == "🔍 主题分布分析":
        st.markdown('<p class="main-header">🔍 主题分布深度分析</p>', unsafe_allow_html=True)
        st.markdown("---")
        
        merged_df, topics_df, sentiment_pct_df = load_data()
        
        if merged_df is not None:
            # 主题分布柱状图
            st.markdown('<p class="sub-header">📊 各主题评论数量对比</p>', unsafe_allow_html=True)

            topic_dist = merged_df['dominant_topic_name'].value_counts().reset_index()
            topic_dist.columns = ['主题名称', '评论数量']
            topic_dist = topic_dist.sort_values('评论数量', ascending=False)

            fig = px.bar(
                topic_dist,
                x='主题名称',
                y='评论数量',
                title='各主题评论数量对比',
                color='评论数量',
                color_continuous_scale='Blues',
                text_auto='.2s'
            )
            fig.update_layout(xaxis_title='主题名称', yaxis_title='评论数量')
            st.plotly_chart(fig, use_container_width=True)

            # 主题词云（用表格代替）
            st.markdown('<p class="sub-header">🔑 主题详细关键词</p>', unsafe_allow_html=True)

            topics_display = topics_df[['topic_id', 'topic_name', 'top_10_words', 'top_10_probs']].copy()
            topics_display.columns = ['主题 ID', '主题名称', 'Top 10 关键词', '关键词权重']
            st.dataframe(topics_display, use_container_width=True, height=400)

    elif page == "❤️ 情感分析":
        st.markdown('<p class="main-header">❤️ 情感深度分析</p>', unsafe_allow_html=True)
        st.markdown("---")
        
        merged_df, topics_df, sentiment_pct_df = load_data()
        
        if merged_df is not None:
            # 各主题情感分布堆叠柱状图
            st.markdown('<p class="sub-header">📊 各主题情感分布（百分比堆叠）</p>', unsafe_allow_html=True)

            # 准备数据
            heatmap_data = sentiment_pct_df[sentiment_pct_df['dominant_topic_name'] != '总计'].copy()

            fig = go.Figure()

            sentiments = ['正面', '中性', '负面']
            colors = {'正面': '#2ecc71', '中性': '#95a5a6', '负面': '#e74c3c'}

            for sentiment in sentiments:
                if sentiment in heatmap_data.columns:
                    fig.add_trace(go.Bar(
                        x=heatmap_data['dominant_topic_name'],
                        y=heatmap_data[sentiment],
                        name=sentiment,
                        marker_color=colors.get(sentiment, 'gray'),
                        text=heatmap_data[sentiment].round(2),
                        texttemplate='%{text:.1f}%',
                        textposition='inside'
                    ))

            fig.update_layout(
                barmode='stack',
                title='各主题情感分布（百分比堆叠）',
                xaxis_title='主题名称',
                yaxis_title='占比 (%)',
                height=500
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)

            # 情感分布环形图
            st.markdown('<p class="sub-header">🍩 整体情感分布环形图</p>', unsafe_allow_html=True)

            sentiment_dist = merged_df['sentiment_label'].value_counts().reset_index()
            sentiment_dist.columns = ['情感标签', '数量']

            fig_donut = px.pie(
                sentiment_dist,
                values='数量',
                names='情感标签',
                title='整体情感分布',
                hole=0.5,
                color='情感标签',
                color_discrete_map={'正面': '#2ecc71', '中性': '#95a5a6', '负面': '#e74c3c'}
            )
            fig_donut.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_donut, use_container_width=True)

    elif page == "📈 关联分析":
        st.markdown('<p class="main-header">📈 主题 - 情感关联分析</p>', unsafe_allow_html=True)
        st.markdown("---")
        
        merged_df, topics_df, sentiment_pct_df = load_data()
        
        if merged_df is not None:
            # 热力图
            st.markdown('<p class="sub-header">🔥 主题 - 情感关联热力图</p>', unsafe_allow_html=True)

            heatmap_data = sentiment_pct_df[sentiment_pct_df['dominant_topic_name'] != '总计'].copy()
            heatmap_matrix = heatmap_data[['正面', '中性', '负面']].values
            topics_list = heatmap_data['dominant_topic_name'].tolist()
            sentiments = ['正面', '中性', '负面']

            fig_heatmap = go.Figure(data=go.Heatmap(
                z=heatmap_matrix,
                x=sentiments,
                y=topics_list,
                colorscale='RdYlGn_r',
                text=heatmap_matrix,
                texttemplate='%{text:.1f}%',
                textfont={"size": 12},
                colorbar=dict(title="占比 (%)")
            ))

            fig_heatmap.update_layout(
                title='主题 - 情感关联热力图',
                xaxis_title='情感类型',
                yaxis_title='主题名称',
                height=400
            )

            st.plotly_chart(fig_heatmap, use_container_width=True)

            # 关键发现
            st.markdown('<p class="sub-header">💡 关键发现</p>', unsafe_allow_html=True)

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**❌ 负面情感占比最高的主题**")
                negative_sorted = heatmap_data.nlargest(3, '负面')[['dominant_topic_name', '负面']]
                for idx, row in negative_sorted.iterrows():
                    st.write(f"- **{row['dominant_topic_name']}**: {row['负面']:.2f}%")

            with col2:
                st.markdown("**✅ 正面情感占比最高的主题**")
                positive_sorted = heatmap_data.nlargest(3, '正面')[['dominant_topic_name', '正面']]
                for idx, row in positive_sorted.iterrows():
                    st.write(f"- **{row['dominant_topic_name']}**: {row['正面']:.2f}%")

    elif page == "💬 评论详情":
        st.markdown('<p class="main-header">💬 评论数据详情</p>', unsafe_allow_html=True)
        st.markdown("---")
        
        merged_df, topics_df, sentiment_pct_df = load_data()
        
        if merged_df is not None:
            # 筛选器
            st.markdown('<p class="sub-header">🔍 数据筛选</p>', unsafe_allow_html=True)

            col1, col2 = st.columns(2)

            with col1:
                selected_topic = st.selectbox(
                    "选择主题",
                    options=['全部'] + sorted(merged_df['dominant_topic_name'].unique().tolist())
                )

            with col2:
                selected_sentiment = st.selectbox(
                    "选择情感",
                    options=['全部'] + sorted(merged_df['sentiment_label'].unique().tolist())
                )

            # 应用筛选
            filtered_df = merged_df.copy()
            if selected_topic != '全部':
                filtered_df = filtered_df[filtered_df['dominant_topic_name'] == selected_topic]
            if selected_sentiment != '全部':
                filtered_df = filtered_df[filtered_df['sentiment_label'] == selected_sentiment]

            st.write(f"筛选结果：**{len(filtered_df):,}** 条评论")

            # 显示数据
            st.dataframe(filtered_df, use_container_width=True, height=600)

            # 下载按钮
            csv = filtered_df.to_csv(index=False, encoding='utf-8-sig')
            st.download_button(
                label="📥 下载筛选结果 (CSV)",
                data=csv,
                file_name=f'filtered_comments_{selected_topic}_{selected_sentiment}.csv',
                mime='text/csv'
            )
    
    elif page == "🤖 模型预测":
        st.markdown('<p class="main-header">🤖 模型预测功能</p>', unsafe_allow_html=True)
        st.markdown("---")
        
        # 初始化预测器
        sentiment_pred, topic_pred = init_predictors()
        
        if sentiment_pred and topic_pred:
            # 选项卡
            tab1, tab2 = st.tabs(["❤️ 情感预测", "🎯 主题预测"])
            
            with tab1:
                st.subheader("输入文本进行情感预测")
                
                # 文本输入
                input_text = st.text_area(
                    "请输入耳机评论（可输入多行）",
                    height=150,
                    placeholder="例如：这款耳机的音质非常好，佩戴舒适，性价比很高！"
                )
                
                if st.button("🔮 预测情感", use_container_width=True):
                    if input_text.strip():
                        with st.spinner("正在分析..."):
                            # 预测
                            result = sentiment_pred.predict_with_proba([input_text])
                            sentiment_label, confidence = result[0]
                            
                            # 获取模型的真实类别标签
                            classes = sentiment_pred.model.classes_
                            
                            # 情感标签映射（根据训练代码中的定义）
                            # 在 4_sentiment_classification.py 第 210 行：label_map = {'正面': 2, '中性': 1, '负面': 0}
                            # 所以 SVM 的 classes_ [0, 1, 2] 对应的是 ['负面', '中性', '正面']
                            sentiment_map = {
                                0: {'label': '😞 负面', 'color': '#e74c3c', 'desc': '评论表达不满或批评'},
                                1: {'label': '😐 中性', 'color': '#95a5a6', 'desc': '评论较为客观或平淡'},
                                2: {'label': '😊 正面', 'color': '#2ecc71', 'desc': '评论表达满意或赞扬'}
                            }
                            
                            # 获取实际的中文标签
                            sentiment_info = sentiment_map.get(int(sentiment_label), sentiment_map[1])
                            
                            # 显示结果
                            st.markdown(f"""
                            <div style='background-color: {sentiment_info["color"]}15; padding: 20px; border-radius: 10px; margin: 20px 0;'>
                                <h2 style='color: {sentiment_info["color"]}; margin: 0;'>🎯 预测结果：{sentiment_info["label"]}</h2>
                                <p style='margin: 10px 0 0 0; color: #666;'>{sentiment_info["desc"]}</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.metric(label="💪 置信度", value=f"{confidence:.1%}")
                            
                            # 可视化
                            fig = go.Figure(go.Indicator(
                                mode="gauge+number+delta",
                                value=confidence,
                                domain={'x': [0, 1], 'y': [0, 1]},
                                title={'text': "💪 置信度", 'font': {'size': 24}},
                                delta={'reference': 0.8},
                                gauge={
                                    'axis': {'range': [None, 1]},
                                    'bar': {'color': sentiment_info["color"]},
                                    'steps': [
                                        {'range': [0, 0.5], 'color': "#ffebee"},
                                        {'range': [0.5, 0.75], 'color': "#fff3e0"},
                                        {'range': [0.75, 1], 'color': "#e8f5e9"}],
                                    'threshold': {
                                        'line': {'color': "red", 'width': 4},
                                        'thickness': 0.75,
                                        'value': 0.8}}))
                            
                            st.plotly_chart(fig, use_container_width=True)
                            
                            # 决策分数分布
                            st.markdown("**📊 各类别相对概率分布**")
                            processed = sentiment_pred.preprocess_text(input_text)
                            X = sentiment_pred.vectorizer.transform([processed])
                            decision_scores = sentiment_pred.model.decision_function(X)[0]
                            classes = sentiment_pred.model.classes_
                            
                            # 将决策分数转换为相对概率（softmax-like）
                            exp_scores = np.exp(decision_scores - np.max(decision_scores))
                            probas = exp_scores / np.sum(exp_scores)
                            
                            # 中文情感标签映射（根据训练代码中的定义）
                            # label_map = {'正面': 2, '中性': 1, '负面': 0}
                            # 所以 classes [0, 1, 2] 对应 ['负面', '中性', '正面']
                            sentiment_labels_map = {
                                0: '😞 负面',
                                1: '😐 中性',
                                2: '😊 正面'
                            }
                            
                            # 使用模型实际的类别标签（数字类型）
                            class_labels = []
                            for c in classes:
                                class_labels.append(sentiment_labels_map.get(int(c), f'类别{c}'))
                            
                            # 使用颜色格式化表格
                            def color_sentiment(val):
                                if '正面' in val:
                                    return 'background-color: #d4edda; color: #155724'
                                elif '负面' in val:
                                    return 'background-color: #f8d7da; color: #721c24'
                                else:
                                    return 'background-color: #e2e3e5; color: #383d41'
                            
                            proba_df = pd.DataFrame({
                                '情感类别': class_labels,
                                '相对概率': probas
                            }).sort_values('相对概率', ascending=False)
                            
                            # 先四舍五入，再应用样式
                            styled_probas = proba_df.round(4).style.applymap(color_sentiment, subset=['情感类别'])
                            st.dataframe(styled_probas, use_container_width=True, hide_index=True)
                    else:
                        st.warning("请输入要预测的文本")
            
            with tab2:
                st.subheader("输入文本进行主题预测")
                
                # 文本输入
                input_text_topic = st.text_area(
                    "请输入耳机评论（可输入多行）",
                    height=150,
                    placeholder="例如：耳机的做工很好，芯片是最新的，解码效果不错"
                )
                
                if st.button("🎯 预测主题", key="", use_container_width=True):
                    if input_text_topic.strip():
                        with st.spinner("正在分析..."):
                            # 分词
                            tokenized = sentiment_pred.preprocess_text(input_text_topic)
                            
                            # 预测主题分布
                            topic_dist = topic_pred.predict([tokenized])[0]
                            dominant = topic_pred.get_dominant_topic([tokenized])[0]
                            
                            # 显示主导主题
                            st.success(f"**主导主题**: 主题{dominant[0]} - {dominant[1]}")
                            
                            # 主题分布可视化
                            topic_names_map = {
                                0: '听感',
                                1: '触感',
                                2: '硬件',
                                3: '综合讨论',
                                4: '价格评价'
                            }
                            
                            dist_df = pd.DataFrame({
                                '主题名称': [topic_names_map.get(k, f'主题{k}') for k in topic_dist.keys()],
                                '概率': list(topic_dist.values())
                            }).sort_values('概率', ascending=False)
                            
                            fig = px.bar(
                                dist_df,
                                x='主题名称',
                                y='概率',
                                title='主题分布概率',
                                color='概率',
                                color_continuous_scale='Blues',
                                text_auto='.2%'
                            )
                            st.plotly_chart(fig, use_container_width=True)
                            
                            # 详细分布
                            st.markdown("**详细主题分布**")
                            st.dataframe(dist_df, use_container_width=True, hide_index=True)
                    else:
                        st.warning("请输入要预测的文本")
        
        else:
            st.error("预测器初始化失败，请检查模型文件是否存在")
    
    elif page == "📊 模型性能":
        st.markdown('<p class="main-header">📊 模型性能展示</p>', unsafe_allow_html=True)
        st.markdown("---")
        
        # 加载评估器
        @st.cache_resource
        def get_evaluator():
            return ModelPerformanceEvaluator()
        
        evaluator = get_evaluator()
        
        # 模型对比数据
        st.subheader("🏆 模型性能对比")
        
        model_metrics = evaluator.get_model_metrics()
        
        if model_metrics is not None:
            # 展示最佳模型
            best_model = model_metrics.iloc[0]
            st.success(f"**最佳模型**: {best_model['model']}")
            
            # 关键指标
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("测试准确率", f"{best_model['test_acc']:.2%}")
            with col2:
                st.metric("测试精确率", f"{best_model['test_pre']:.2%}")
            with col3:
                st.metric("测试召回率", f"{best_model['test_rec']:.2%}")
            with col4:
                st.metric("测试 F1 分数", f"{best_model['test_f1']:.2%}")
            
            st.markdown("---")
            
            # 图表展示
            col1, col2 = st.columns(2)
            
            with col1:
                fig_acc = evaluator.plot_accuracy_comparison()
                if fig_acc:
                    st.plotly_chart(fig_acc, use_container_width=True)
            
            with col2:
                fig_f1 = evaluator.plot_f1_comparison()
                if fig_f1:
                    st.plotly_chart(fig_f1, use_container_width=True)
            
            # 精确率和召回率对比
            fig_pr = evaluator.plot_precision_recall_comparison()
            if fig_pr:
                st.plotly_chart(fig_pr, use_container_width=True)
            
            # 雷达图
            fig_radar = evaluator.create_radar_chart()
            if fig_radar:
                st.plotly_chart(fig_radar, use_container_width=True)
            
            # 详细数据表
            st.markdown("### 📋 详细性能数据")
            st.dataframe(model_metrics, use_container_width=True, hide_index=True)
        
        # 测试集评估
        st.markdown("---")
        st.subheader("🎯 测试集性能评估")
        
        if st.button("🚀 运行测试集评估", use_container_width=True):
            with st.spinner("正在评估模型性能..."):
                metrics, conf_matrix, report = load_and_evaluate_model()
                
                if metrics:
                    # 显示指标
                    st.markdown(generate_performance_summary(metrics))
                    
                    # 混淆矩阵
                    st.plotly_chart(conf_matrix, use_container_width=True)
                    
                    # 分类报告
                    st.markdown("### 📊 分类报告")
                    report_df = pd.DataFrame(report).transpose()
                    report_df = report_df[report_df.index.isin(['负面', '中性', '正面'])]
                    report_df = report_df[['precision', 'recall', 'f1-score', 'support']]
                    report_df.columns = ['精确率', '召回率', 'F1 分数', '样本数']
                    st.dataframe(report_df.round(4), use_container_width=True)
                else:
                    st.error("评估失败，请检查模型文件")
    
    # ==================== 页脚 ====================
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style='text-align: center; color: #7f8c8d; font-size: 0.9rem;'>
    <p>毕业设计项目 | 2026</p>
    <p>基于 LDA 与情感分析的耳机评论挖掘</p>
    </div>
    """, unsafe_allow_html=True)


# ==================== 主程序入口 ====================
if __name__ == "__main__":
    # 检查登录状态
    if not st.session_state.logged_in:
        # 未登录，显示登录页面
        login_page()
    else:
        # 已登录，显示主应用
        main_app()
