"""
测试LLM集成功能
演示知识图谱+LLM的混合问答模式
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent))

from src.qa_engine import QAEngine


def test_kg_only():
    """测试仅使用知识图谱的回答"""
    print("\n" + "="*70)
    print("【测试1】仅使用知识图谱（当前模式）")
    print("="*70)
    
    engine = QAEngine(use_llm=False)
    
    questions = [
        "人参的功效是什么？",
        "黄芪性味如何？",
        "有多少药材？"
    ]
    
    for question in questions:
        print(f"\n问题: {question}")
        answer = engine.answer_question(question, use_llm=False)
        print(f"回答:\n{answer}")
        print("-" * 70)
    
    engine.close()


def test_with_llm():
    """测试启用LLM的回答（需要本地部署LLM服务）"""
    print("\n" + "="*70)
    print("【测试2】启用LLM增强回答")
    print("="*70)
    
    # 配置LLM（假设已本地部署）
    llm_config = {
        'model_type': 'local',
        'api_url': 'http://localhost:8000/v1/chat/completions'
    }
    
    try:
        engine = QAEngine(use_llm=True, llm_config=llm_config)
        
        questions = [
            "人参的功效是什么？",
            "治疗气虚应该用什么药材？",
            "寒性的药材有哪些特点？"
        ]
        
        for question in questions:
            print(f"\n问题: {question}")
            answer = engine.answer_question(question, use_llm=True)
            print(f"回答:\n{answer}")
            print("-" * 70)
        
        engine.close()
        
    except Exception as e:
        print(f"\n⚠️ LLM服务未启动或连接失败: {e}")
        print("\n提示：请先部署本地LLM服务，参考 LLM_SETUP_GUIDE.py")


def compare_modes():
    """对比两种模式的回答差异"""
    print("\n" + "="*70)
    print("【测试3】对比知识图谱 vs 知识图谱+LLM")
    print("="*70)
    
    question = "人参的功效是什么？"
    print(f"\n问题: {question}\n")
    
    # 模式1：仅知识图谱
    print("【模式1】仅使用知识图谱")
    print("-" * 70)
    engine_kg = QAEngine(use_llm=False)
    answer_kg = engine_kg.answer_question(question, use_llm=False)
    print(answer_kg)
    engine_kg.close()
    
    # 模式2：知识图谱+LLM
    print("\n\n【模式2】知识图谱 + LLM")
    print("-" * 70)
    llm_config = {
        'model_type': 'local',
        'api_url': 'http://localhost:8000/v1/chat/completions'
    }
    
    try:
        engine_llm = QAEngine(use_llm=True, llm_config=llm_config)
        answer_llm = engine_llm.answer_question(question, use_llm=True)
        print(answer_llm)
        engine_llm.close()
    except Exception as e:
        print(f"⚠️ LLM未连接，显示示例回答：\n")
        print("根据知识图谱查询结果，人参的功效如下：\n")
        print("人参是一味珍贵的中药材，具有以下主要功效：")
        print("1. 大补元气 - 能够补充人体的根本之气")
        print("2. 复脉固脱 - 用于急救虚脱症状")
        print("3. 补脾益肺 - 增强脾胃和肺的功能")
        print("4. 生津养血 - 促进津液生成和血液充盈")
        print("5. 安神益智 - 安定心神，增强智力")
        print("\n人参性微温，味甘微苦，归脾、肺、心经，毒性为无毒。")
    
    print("\n" + "="*70)
    print("对比分析：")
    print("  • 知识图谱模式：结构化数据，准确但生硬")
    print("  • LLM增强模式：自然语言，流畅且专业")
    print("="*70)


if __name__ == "__main__":
    print("\n🧪 LLM集成测试套件")
    print("="*70)
    
    # 运行测试
    test_kg_only()
    # test_with_llm()  # 需要LLM服务运行
    compare_modes()
    
    print("\n✅ 测试完成！")
    print("\n💡 提示：")
    print("  1. 要启用LLM功能，需要先部署本地LLM服务")
    print("  2. 运行 'python LLM_SETUP_GUIDE.py' 查看详细部署指南")
    print("  3. 推荐方案：ChatGLM3-6B + vLLM")
