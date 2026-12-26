"""
测试增强后的知识图谱关系
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from src.qa_engine import QAEngine


def test_new_features():
    """测试新增的问答功能"""
    engine = QAEngine(use_llm=False)
    
    print("\n" + "="*70)
    print("测试增强后的知识图谱问答")
    print("="*70)
    
    # 测试问题列表
    test_questions = [
        ("四君子汤包含哪些药材？", "方剂组成查询"),
        ("四君子汤的功效是什么？", "方剂功效查询"),
        ("人参和什么药配伍？", "药材配伍查询"),
        ("治疗气虚的药材有哪些？", "症状治疗查询"),
        ("黄芪的功效是什么？", "药材信息查询"),
    ]
    
    for question, description in test_questions:
        print(f"\n【{description}】")
        print(f"问题: {question}")
        print("-" * 70)
        
        answer = engine.answer_question(question)
        print(f"回答:\n{answer}")
    
    engine.close()
    
    print("\n" + "="*70)
    print("✅ 测试完成！")
    print("="*70)


if __name__ == "__main__":
    test_new_features()
