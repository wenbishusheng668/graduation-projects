"""
中药材智能问答系统 - 增强版Web界面
功能：知识图谱可视化、数据统计、智能问答、配伍禁忌查询
"""
import sys
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import networkx as nx
from neo4j import GraphDatabase

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent))
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE
from src.qa_engine import QAEngine


# 页面配置
st.set_page_config(
    page_title="中药材智能问答系统 v2.0",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2E7D32;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .stat-number {
        font-size: 2.5rem;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    .stat-label {
        font-size: 1rem;
        opacity: 0.9;
    }
    .qa-box {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ==================== 数据加载函数 ====================

@st.cache_resource
def get_neo4j_driver():
    """获取Neo4j驱动（单例）"""
    return GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


@st.cache_data(ttl=3600)
def get_graph_statistics():
    """获取图谱统计信息"""
    driver = get_neo4j_driver()
    stats = {}
    
    try:
        with driver.session(database=NEO4J_DATABASE) as session:
            # 节点统计
            result = session.run("""
                MATCH (n)
                RETURN labels(n)[0] AS label, count(n) AS count
                ORDER BY count DESC
            """)
            
            for record in result:
                stats[record['label']] = record['count']
            
            # 关系统计
            result = session.run("""
                MATCH ()-[r]->()
                RETURN type(r) AS type, count(r) AS count
                ORDER BY count DESC
            """)
            
            stats['relations'] = {}
            for record in result:
                stats['relations'][record['type']] = record['count']
    
    except Exception as e:
        st.error(f"获取统计信息失败: {e}")
    
    return stats


@st.cache_data(ttl=3600)
def get_relations_dataframe():
    """获取关系统计数据框（缓存以避免重复刷新）"""
    stats = get_graph_statistics()
    if stats.get('relations'):
        rel_df = pd.DataFrame([
            {'关系类型': k, '数量': v} 
            for k, v in stats['relations'].items()
        ])
        return rel_df
    return pd.DataFrame()


@st.cache_data(ttl=3600)
def get_herb_distribution():
    """获取药材性味分布"""
    driver = get_neo4j_driver()
    
    try:
        with driver.session(database=NEO4J_DATABASE) as session:
            # 药性分布
            result = session.run("""
                MATCH (h:Herb)
                WHERE h.nature IS NOT NULL AND h.nature <> ''
                RETURN h.nature AS nature, count(h) AS count
                ORDER BY count DESC
            """)
            
            nature_dist = pd.DataFrame([(r['nature'], r['count']) for r in result], 
                                      columns=['药性', '数量'])
            
            # 药味分布
            result = session.run("""
                MATCH (h:Herb)
                WHERE h.flavor IS NOT NULL AND h.flavor <> ''
                UNWIND split(h.flavor, ',') AS single_flavor
                RETURN trim(single_flavor) AS flavor, count(*) AS count
                ORDER BY count DESC
                LIMIT 10
            """)
            
            flavor_dist = pd.DataFrame([(r['flavor'], r['count']) for r in result], 
                                      columns=['药味', '数量'])
            
            return nature_dist, flavor_dist
    
    except Exception as e:
        st.error(f"获取分布数据失败: {e}")
        return pd.DataFrame(), pd.DataFrame()


@st.cache_data(ttl=3600)
def get_knowledge_graph_sample(max_nodes=100):
    """获取知识图谱样本用于可视化"""
    driver = get_neo4j_driver()
    
    try:
        with driver.session(database=NEO4J_DATABASE) as session:
            # 获取药材和症状节点及关系
            result = session.run("""
                MATCH (h:Herb)-[r:TREATS|SIMILAR_TO|COMBINES_WITH|CONTRAINDICATED_WITH]-(other)
                WHERE other:Symptom OR other:Herb
                RETURN h.name AS source, type(r) AS rel_type, other.name AS target,
                       labels(other)[0] AS target_type
                LIMIT $limit
            """, limit=max_nodes * 2)
            
            nodes = set()
            edges = []
            node_types = {}
            
            for record in result:
                source = record['source']
                target = record['target']
                rel_type = record['rel_type']
                target_type = record['target_type']
                
                nodes.add(source)
                nodes.add(target)
                node_types[source] = 'Herb'
                node_types[target] = target_type
                
                edges.append({
                    'source': source,
                    'target': target,
                    'type': rel_type
                })
                
                if len(nodes) >= max_nodes:
                    break
            
            return list(nodes), edges, node_types
    
    except Exception as e:
        st.error(f"获取图谱数据失败: {e}")
        return [], [], {}


# ==================== 可视化函数 ====================

def create_nature_chart(nature_dist):
    """创建药性分布饼图"""
    if nature_dist.empty:
        return go.Figure()
    
    fig = go.Figure(data=[go.Pie(
        labels=nature_dist['药性'],
        values=nature_dist['数量'],
        hole=0.4,
        marker=dict(colors=['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8'])
    )])
    
    fig.update_layout(
        title="药材药性分布",
        height=400,
        showlegend=True
    )
    
    return fig


def create_flavor_chart(flavor_dist):
    """创建药味分布柱状图"""
    if flavor_dist.empty:
        return go.Figure()
    
    fig = go.Figure(data=[go.Bar(
        x=flavor_dist['药味'],
        y=flavor_dist['数量'],
        marker_color='#667eea',
        text=flavor_dist['数量'],
        textposition='auto'
    )])
    
    fig.update_layout(
        title="药材药味分布（Top 10）",
        xaxis_title="药味",
        yaxis_title="数量",
        height=400
    )
    
    return fig


def create_network_visualization(nodes, edges, node_types):
    """创建网络图可视化"""
    if not nodes:
        return go.Figure()
    
    # 创建NetworkX图
    G = nx.Graph()
    
    # 添加节点
    for node in nodes:
        node_type = node_types.get(node, 'Unknown')
        G.add_node(node, type=node_type)
    
    # 添加边
    for edge in edges:
        G.add_edge(edge['source'], edge['target'], type=edge['type'])
    
    # 使用spring布局
    pos = nx.spring_layout(G, k=0.5, iterations=50)
    
    # 准备Plotly数据
    edge_x = []
    edge_y = []
    edge_text = []
    
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        edge_text.append(f"{edge[0]} - {edge[1]}")
    
    node_x = []
    node_y = []
    node_text = []
    node_colors = []
    
    color_map = {'Herb': '#667eea', 'Symptom': '#FF6B6B', 'Prescription': '#4ECDC4'}
    
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(f"{node} ({G.nodes[node]['type']})")
        node_colors.append(color_map.get(G.nodes[node]['type'], '#999999'))
    
    # 创建图形
    fig = go.Figure()
    
    # 添加边
    fig.add_trace(go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=0.5, color='#888'),
        hoverinfo='none',
        mode='lines'
    ))
    
    # 添加节点
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        marker=dict(size=8, color=node_colors, line_width=2),
        text=[node[:10] for node in G.nodes()],
        textposition="top center",
        textfont=dict(size=8),
        hovertext=node_text,
        hoverinfo='text',
        name='节点'
    ))
    
    fig.update_layout(
        title="知识图谱网络可视化",
        showlegend=False,
        hovermode='closest',
        margin=dict(b=20,l=5,r=5,t=40),
        height=600,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
    )
    
    return fig


# ==================== 主界面 ====================

def main():
    """主函数"""
    
    # 标题
    st.markdown('<div class="main-header">🌿 中药材智能问答系统 v2.0</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">基于Neo4j知识图谱 · 支持配伍禁忌查询 · 智能问答</div>', unsafe_allow_html=True)
    
    # 侧边栏
    with st.sidebar:
        st.header("⚙️ 系统设置")
        
        # LLM开关
        use_llm = st.toggle("启用LLM增强回答", value=False, help="使用通义千问API增强回答质量")
        
        if use_llm:
            st.info("💡 LLM已启用，将提供更详细的回答")
        
        st.divider()
        
        st.header("📊 图谱统计")
        stats = get_graph_statistics()
        
        if stats:
            st.metric("药材节点", f"{stats.get('Herb', 0):,}")
            st.metric("症状节点", f"{stats.get('Symptom', 0):,}")
            st.metric("方剂节点", f"{stats.get('Prescription', 0):,}")
            
            st.divider()
            st.subheader("关系统计")
            for rel_type, count in stats.get('relations', {}).items():
                st.text(f"• {rel_type}: {count:,}")
        
        st.divider()
        st.caption("© 2024 中药材知识图谱系统")
    
    # 主标签页
    tab1, tab2, tab3, tab4 = st.tabs(["💬 智能问答", "🕸️ 知识图谱", "📈 数据统计", "⚠️ 配伍禁忌"])
    
    # ==================== Tab 1: 智能问答 ====================
    with tab1:
        st.header("💬 智能问答")
        
        # 初始化问答引擎
        llm_config = None
        if use_llm:
            llm_config = {
                'model_type': 'qwen',
                'api_key': '',
                'api_url': 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation'
            }
        
        engine = QAEngine(use_llm=use_llm, llm_config=llm_config)
        
        # 示例问题
        st.markdown("**试试这些问题：**")
        example_cols = st.columns(4)
        examples = [
            "人参的功效",  # 简化问题，更容易匹配
            "气虚吃什么药",  # 更自然的问法
            "甘草的禁忌",
            "寒性的药材"
        ]
        
        for i, col in enumerate(example_cols):
            if col.button(examples[i], key=f"ex_{i}"):
                st.session_state.example_question = examples[i]
        
        # 输入框
        question = st.text_input(
            "请输入您的问题：",
            value=st.session_state.get('example_question', ''),
            placeholder="例如：黄芪性味如何？"
        )
        
        # 问答按钮
        if st.button("🔍 查询", type="primary", use_container_width=True):
            if question:
                with st.spinner("正在查询知识图谱..."):
                    answer = engine.answer_question(question)
                    
                    st.markdown("### 回答")
                    st.markdown(f'<div class="qa-box">{answer}</div>', unsafe_allow_html=True)
                    
                    # 保存到历史
                    if 'history' not in st.session_state:
                        st.session_state.history = []
                    st.session_state.history.append((question, answer))
            else:
                st.warning("请输入问题")
        
        # 查询历史
        if 'history' in st.session_state and st.session_state.history:
            st.divider()
            st.subheader("📜 查询历史")
            for i, (q, a) in enumerate(reversed(st.session_state.history[-5:]), 1):
                with st.expander(f"Q{i}: {q}"):
                    st.markdown(a)
    
    # ==================== Tab 2: 知识图谱可视化 ====================
    with tab2:
        st.header("🕸️ 知识图谱可视化")
        
        # 参数设置
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown("展示药材与症状、配伍、禁忌等关系网络")
        with col2:
            max_nodes = st.slider("节点数量", 30, 150, 80, step=10)
        
        # 获取图谱数据
        with st.spinner("加载图谱数据..."):
            nodes, edges, node_types = get_knowledge_graph_sample(max_nodes)
        
        if nodes:
            # 显示网络图
            fig = create_network_visualization(nodes, edges, node_types)
            st.plotly_chart(fig, use_container_width=True)
            
            # 图例说明
            st.markdown("""
            **图例说明：**
            - 🔵 蓝色节点：药材
            - 🔴 红色节点：症状
            - 🟢 绿色节点：方剂
            - 连线表示关系（治疗、配伍、禁忌等）
            """)
        else:
            st.warning("暂无图谱数据")
    
    # ==================== Tab 3: 数据统计 ====================
    with tab3:
        st.header("📈 数据统计分析")
        
        # 统计卡片
        stats = get_graph_statistics()
        if stats:
            cols = st.columns(4)
            
            with cols[0]:
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 1.5rem; border-radius: 10px; color: white; text-align: center;">
                    <div style="font-size: 2.5rem; font-weight: bold;">{stats.get('Herb', 0):,}</div>
                    <div style="font-size: 1rem; opacity: 0.9;">药材总数</div>
                </div>
                """, unsafe_allow_html=True)
            
            with cols[1]:
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                            padding: 1.5rem; border-radius: 10px; color: white; text-align: center;">
                    <div style="font-size: 2.5rem; font-weight: bold;">{stats.get('Symptom', 0):,}</div>
                    <div style="font-size: 1rem; opacity: 0.9;">症状数量</div>
                </div>
                """, unsafe_allow_html=True)
            
            with cols[2]:
                total_relations = sum(stats.get('relations', {}).values())
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
                            padding: 1.5rem; border-radius: 10px; color: white; text-align: center;">
                    <div style="font-size: 2.5rem; font-weight: bold;">{total_relations:,}</div>
                    <div style="font-size: 1rem; opacity: 0.9;">关系总数</div>
                </div>
                """, unsafe_allow_html=True)
            
            with cols[3]:
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); 
                            padding: 1.5rem; border-radius: 10px; color: white; text-align: center;">
                    <div style="font-size: 2.5rem; font-weight: bold;">{stats.get('Prescription', 0):,}</div>
                    <div style="font-size: 1rem; opacity: 0.9;">方剂数量</div>
                </div>
                """, unsafe_allow_html=True)
        
        st.divider()
        
        # 分布图表（使用缓存避免重复刷新）
        nature_dist, flavor_dist = get_herb_distribution()
        
        col1, col2 = st.columns(2)
        
        with col1:
            if not nature_dist.empty:
                fig_nature = create_nature_chart(nature_dist)
                st.plotly_chart(fig_nature, use_container_width=True, key="")
        
        with col2:
            if not flavor_dist.empty:
                fig_flavor = create_flavor_chart(flavor_dist)
                st.plotly_chart(fig_flavor, use_container_width=True, key="")
        
        # 详细数据表格（使用缓存避免重复刷新）
        st.subheader("📋 详细统计数据")
        
        rel_df = get_relations_dataframe()
        if not rel_df.empty:
            st.dataframe(rel_df, use_container_width=True, hide_index=True)
    
    # ==================== Tab 4: 配伍禁忌查询 ====================
    with tab4:
        st.header("⚠️ 配伍禁忌查询")
        
        st.markdown("""
        ### 十八反十九畏
        
        **十八反**：某些药物同用会产生剧烈的毒副作用或降低疗效
        
        **十九畏**：某些药物同用会相互抑制，降低药效
        """)
        
        # 药材选择
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # 获取所有有禁忌的药材
            driver = get_neo4j_driver()
            try:
                with driver.session(database=NEO4J_DATABASE) as session:
                    result = session.run("""
                        MATCH (h:Herb)-[:CONTRAINDICATED_WITH]-()
                        RETURN DISTINCT h.name AS name
                        ORDER BY h.name
                    """)
                    contraindicated_herbs = [r['name'] for r in result]
            except:
                contraindicated_herbs = []
            
            selected_herb = st.selectbox(
                "选择药材查看禁忌：",
                options=contraindicated_herbs if contraindicated_herbs else ["暂无数据"],
                index=0
            )
        
        with col2:
            if st.button("🔍 查询禁忌", type="primary", use_container_width=True):
                if selected_herb and selected_herb != "暂无数据":
                    st.session_state.query_contraindication = selected_herb
        
        # 显示禁忌信息（去重）
        if st.session_state.get('query_contraindication'):
            herb = st.session_state.query_contraindication
            
            # 直接查询Neo4j获取禁忌药材（去重）
            driver = get_neo4j_driver()
            try:
                with driver.session(database=NEO4J_DATABASE) as session:
                    result = session.run("""
                        MATCH (h1:Herb {name: $herb})-[:CONTRAINDICATED_WITH]-(h2:Herb)
                        RETURN DISTINCT h2.name AS contraindicated_herb
                        ORDER BY h2.name
                    """, herb=herb)
                    
                    contraindicated_list = [r['contraindicated_herb'] for r in result]
                    
                    if contraindicated_list:
                        st.markdown(f"### {herb} 的配伍禁忌")
                        st.markdown(f"""
                        <div class="qa-box" style="background-color: #fff3cd; border-left: 4px solid #ffc107;">
                            <strong>⚠️ {herb} 反/畏以下药材：</strong><br><br>
                            {'、'.join(contraindicated_list)}<br><br>
                            <strong>⚠️ 注意：以上药材不宜同用，请遵医嘱！</strong>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.info(f"{herb} 暂无配伍禁忌记录")
            except Exception as e:
                st.error(f"查询失败: {e}")
        
        # 显示完整的十八反十九畏列表
        st.divider()
        st.subheader("📖 十八反十九畏完整列表")
        
        eighteen_antagonisms = {
            "甘草": ["甘遂", "大戟", "海藻", "芫花"],
            "乌头": ["贝母", "瓜蒌", "半夏", "白及", "白蔹"],
            "藜芦": ["人参", "沙参", "丹参", "玄参", "细辛", "芍药"]
        }
        
        nineteen_fears = {
            "硫黄": ["朴硝"],
            "水银": ["砒霜"],
            "丁香": ["郁金"],
            "人参": ["五灵脂"]
        }
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**十八反**")
            for herb, antagonisms in eighteen_antagonisms.items():
                st.markdown(f"- **{herb}** 反 {', '.join(antagonisms)}")
        
        with col2:
            st.markdown("**十九畏（部分）**")
            for herb, fears in nineteen_fears.items():
                st.markdown(f"- **{herb}** 畏 {', '.join(fears)}")


if __name__ == "__main__":
    main()
