"""
中药材智能问答系统 - Streamlit Web界面
"""
import sys
from pathlib import Path
import streamlit as st
import pandas as pd
from pyecharts import options as opts
from pyecharts.charts import Graph, Page
from pyecharts.globals import ThemeType

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent))
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE
from src.qa_engine import QAEngine
from src.cypher_templates import QUERY_TEMPLATES


# 页面配置
st.set_page_config(
    page_title="中药材智能问答系统",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 会话状态初始化
if "use_llm" not in st.session_state:
    st.session_state.use_llm = False
if "qa_engine" not in st.session_state:
    st.session_state.qa_engine = None


@st.cache_resource
def init_qa_engine(use_llm=False, llm_config=None):
    """初始化问答引擎（缓存）"""
    return QAEngine(use_llm=use_llm, llm_config=llm_config)


@st.cache_data(ttl=3600)
def get_graph_data(limit=50):
    """获取图谱数据用于可视化
    
    Args:
        limit: 节点数量限制
        
    Returns:
        (nodes, edges) 元组
    """
    engine = init_qa_engine()
    nodes = []
    edges = []
    
    try:
        with engine.driver.session(database=NEO4J_DATABASE) as session:
            # 获取药材节点
            result = session.run("""
                MATCH (h:Herb)
                WHERE h.nature IS NOT NULL
                RETURN h.name AS name, h.nature AS nature, h.flavor AS flavor
                LIMIT $limit
            """, limit=limit)
            
            node_set = set()
            for record in result:
                name = record['name']
                nature = record['nature'] or '未知'
                flavor = record['flavor'] or '未知'
                
                nodes.append({
                    "name": name,
                    "symbolSize": 20,
                    "category": nature,
                    "value": f"性{nature}, 味{flavor}"
                })
                node_set.add(name)
            
            # 获取部分关系（治疗关系）
            result = session.run("""
                MATCH (h1:Herb)-[r:TREATS]->(s:Symptom)
                RETURN h1.name AS source, s.name AS target, type(r) AS relation
                LIMIT 20
            """)
            
            for record in result:
                if record['source'] in node_set:
                    edges.append({
                        "source": record['source'],
                        "target": record['target'],
                        "value": record['relation']
                    })
                    # 添加症状节点
                    if record['target'] not in node_set:
                        nodes.append({
                            "name": record['target'],
                            "symbolSize": 15,
                            "category": "症状",
                            "value": "症状"
                        })
                        node_set.add(record['target'])
    
    except Exception as e:
        st.error(f"获取图谱数据失败: {e}")
    
    return nodes, edges


def create_graph_visualization(nodes, edges):
    """创建知识图谱可视化
    
    Args:
        nodes: 节点列表
        edges: 边列表
        
    Returns:
        Graph对象
    """
    # 分类
    categories = [
        {"name": "寒"},
        {"name": "热"},
        {"name": "温"},
        {"name": "凉"},
        {"name": "平"},
        {"name": "症状"}
    ]
    
    # 创建图谱
    graph = Graph(init_opts=opts.InitOpts(width="100%", height="600px", theme=ThemeType.LIGHT))
    graph.add(
        "",
        nodes,
        edges,
        categories=categories,
        layout="force",
        repulsion=200,
        edge_length=100,
        linestyle_opts=opts.LineStyleOpts(curve=0.2),
        label_opts=opts.LabelOpts(is_show=True, font_size=10),
    )
    
    graph.set_global_opts(
        title_opts=opts.TitleOpts(title="中药材知识图谱"),
        legend_opts=opts.LegendOpts(is_show=True),
        tooltip_opts=opts.TooltipOpts(is_show=True),
    )
    
    return graph


def render_query_history():
    """渲染查询历史"""
    if "history" not in st.session_state:
        st.session_state.history = []
    
    if st.session_state.history:
        with st.expander("📜 查询历史", expanded=False):
            for i, (q, a) in enumerate(reversed(st.session_state.history[-10:]), 1):
                st.markdown(f"**Q{i}:** {q}")
                st.markdown(f"**A{i}:** {a}")
                st.divider()


def main():
    """主函数"""
    # 标题
    st.title("🌿 中药材智能问答系统")
    st.markdown("> 基于Neo4j知识图谱的智能问答系统")
    
    # 初始化问答引擎
    llm_config = None
    if st.session_state.use_llm:
        # 使用阿里云百炼通义千问API
        llm_config = {
            'model_type': 'qwen',
            'api_key': '',
            'api_url': 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation'
        }
    
    with st.spinner("正在加载知识图谱..."):
        engine = init_qa_engine(use_llm=st.session_state.use_llm, llm_config=llm_config)
    
    # 侧边栏
    with st.sidebar:
        st.header("💡 功能说明")
        st.markdown("""
        本系统支持以下问答类型：
        
        **1. 药材信息查询**
        - 人参的功效是什么？
        - 黄芪性味如何？
        - 当归归什么经？
        
        **2. 症状治疗查询**
        - 治疗气虚的药材有哪些？
        - 失眠吃什么药？
        
        **3. 属性查询**
        - 寒性的药材有哪些？
        - 归肺经的药材
        
        **4. 搜索与统计**
        - 包含'参'的药材
        - 有多少药材？
        """)
        
        st.divider()
        
        # LLM开关
        st.subheader("🤖 大语言模型")
        st.toggle(
            "启用LLM增强回答",
            value=st.session_state.use_llm,
            help="启用后，系统将使用大语言模型生成更自然、专业的回答",
            key=""
        )
        
        if st.session_state.use_llm_toggle != st.session_state.use_llm:
            st.session_state.use_llm = st.session_state.use_llm_toggle
            st.rerun()
        
        if st.session_state.use_llm:
            st.success("✅ LLM已启用")
            st.info("💡 提示：需要本地部署LLM服务")
        else:
            st.info("💡 当前仅使用知识图谱回答")
        
        st.divider()
        
        # 知识图谱可视化
        if st.button("🔍 查看知识图谱", type="primary"):
            st.session_state.show_graph = True
        
        if st.button("🗑️ 清空历史"):
            st.session_state.history = []
            st.rerun()
    
    # 显示知识图谱
    if st.session_state.get("show_graph", False):
        with st.spinner("正在加载图谱数据..."):
            nodes, edges = get_graph_data(limit=50)
            
            if nodes:
                st.subheader("️ 知识图谱可视化")
                graph = create_graph_visualization(nodes, edges)
                st.components.v1.html(graph.render_embed(), height=650)
                
                if st.button("关闭图谱"):
                    st.session_state.show_graph = False
                    st.rerun()
            else:
                st.warning("暂无图谱数据")
    
    # 查询历史
    render_query_history()
    
    # 主交互区
    st.divider()
    st.subheader("💬 智能问答")
    
    # 输入框
    question = st.text_input(
        "请输入您的问题：",
        placeholder="例如：人参的功效是什么？",
        label_visibility="collapsed"
    )
    
    # 快捷问题按钮
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("人参的功效？"):
            question = "人参的功效是什么？"
    with col2:
        if st.button("黄芪性味如何？"):
            question = "黄芪性味如何？"
    with col3:
        if st.button("寒性药材有哪些？"):
            question = "寒性的药材有哪些？"
    with col4:
        if st.button("有多少药材？"):
            question = "有多少药材？"
    
    # 处理查询
    if question:
        with st.spinner("正在查询..."):
            try:
                answer = engine.answer_question(question)
                
                # 显示答案
                st.success("✅ 查询成功")
                st.markdown(f"**问题：** {question}")
                st.markdown(f"**回答：**\n\n{answer}")
                
                # 保存到历史
                st.session_state.history.append((question, answer))
                
            except Exception as e:
                st.error(f"❌ 查询失败：{str(e)}")
    
    # 底部信息
    st.divider()
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("药材总数", "3269")
    with col2:
        st.metric("症状数量", "7")
    with col3:
        st.metric("问答场景", "12种")


if __name__ == "__main__":
    main()
