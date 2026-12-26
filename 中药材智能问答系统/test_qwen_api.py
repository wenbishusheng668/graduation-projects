"""
测试通义千问API集成
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent))

from src.llm_integration import LLMIntegration


def test_qwen_api():
    """测试通义千问API"""
    print("\n" + "="*70)
    print("测试通义千问API")
    print("="*70)
    
    # 初始化LLM
    llm = LLMIntegration(
        model_type='qwen',
        api_key='',
        api_url='https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation'
    )
    
    # 测试问题
    test_questions = [
        "人参的功效是什么？",
        "黄芪性味如何？",
        "中医养生的基本原则有哪些？"
    ]
    
    for question in test_questions:
        print(f"\n问题: {question}")
        print("-" * 70)
        
        answer = llm.chat_with_llm(question)
        print(f"回答:\n{answer}")
        print()


def test_kg_plus_llm():
    """测试知识图谱+LLM混合模式"""
    print("\n" + "="*70)
    print("测试知识图谱 + LLM混合问答")
    print("="*70)
    
    from src.qa_engine import QAEngine
    
    # 配置LLM
    llm_config = {
        'model_type': 'qwen',
        'api_key': '',
        'api_url': 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation'
    }
    
    # 创建问答引擎（启用LLM）
    engine = QAEngine(use_llm=True, llm_config=llm_config)
    
    # 测试问题
    questions = [
        "人参的功效是什么？",
        "治疗气虚应该用什么药材？",
        "有多少种药材？"
    ]
    
    for question in questions:
        print(f"\n问题: {question}")
        print("-" * 70)
        
        answer = engine.answer_question(question, use_llm=True)
        print(f"回答:\n{answer}")
        print()
    
    engine.close()


if __name__ == "__main__":
    print("\n🧪 通义千问API测试套件")
    
    # 测试1: 纯LLM对话
    try:
        test_qwen_api()
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试2: KG + LLM混合
    try:
        test_kg_plus_llm()
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n✅ 测试完成！")
