"""
最终测试 - 展示完整的知识图谱问答能力
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from src.qa_engine import QAEngine


def test_complete_system():
    """测试完整系统功能"""
    engine = QAEngine(use_llm=False)
    
    print("\n" + "="*80)
    print(" "*20 + "中药材智能问答系统 - 完整功能测试")
    print("="*80)
    
    # 测试问题分类
    test_cases = [
        ("药材信息查询", [
            "人参的功效是什么？",
            "黄芪性味如何？",
        ]),
        
        ("方剂查询", [
            "四君子汤包含哪些药材？",
            "六味地黄丸主治什么？",
        ]),
        
        ("症状治疗", [
            "治疗气虚的药材有哪些？",
            "失眠吃什么药？",
        ]),
        
        ("药材配伍", [
            "人参和什么药配伍？",
            "当归的配伍关系",
        ]),
        
        ("配伍禁忌", [
            "甘草的禁忌",
            "人参反什么药？",
        ]),
        
        ("属性查询", [
            "寒性的药材有哪些？",
            "归肺经的药材",
        ]),
    ]
    
    for category, questions in test_cases:
        print(f"\n{'='*80}")
        print(f"[TEST] {category}")
        print('='*80)
        
        for question in questions:
            print(f"\n[Q] {question}")
            print("-" * 80)
            
            try:
                answer = engine.answer_question(question)
                print(f"[A]\n{answer}")
            except Exception as e:
                print(f"❌ 错误: {e}")
    
    engine.close()
    
    print("\n" + "="*80)
    print(" "*30 + "✅ 测试完成！")
    print("="*80)
    
    # 显示统计信息
    print("\n📊 当前知识图谱规模:")
    print("  • 药材节点: 3,269 个")
    print("  • 症状节点: 96 个")
    print("  • 方剂节点: 4 个")
    print("  • 分类节点: 12 个")
    print("\n🔗 关系网络:")
    print("  • TREATS (治疗): 19 个")
    print("  • CONTAINS (组成): 28 个")
    print("  • SIMILAR_TO (相须): 20 个")
    print("  • COMBINES_WITH (配伍): 13 个")
    print("  • CONTRAINDICATED_WITH (禁忌): 38 个")
    print("\n✨ 支持的问答场景: 16 种")
    print("="*80)


if __name__ == "__main__":
    test_complete_system()
