"""
测试实体识别和模板匹配
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from src.entity_recognizer import EntityRecognizer
from src.qa_engine import QAEngine

# 测试实体识别
print("="*80)
print("测试实体识别")
print("="*80)

recognizer = EntityRecognizer()
recognizer.load_herb_names(['人参', '黄芪', '龙胆', '栀子'])
recognizer.load_symptom_names(['气虚', '咳嗽'])

test_questions = [
    "寒性的药材有哪些？",
    "苦涩味的药材",
    "甘味的药材有哪些？",
    "治疗气虚的药材",
]

for question in test_questions:
    print(f"\n问题: {question}")
    entities = recognizer.recognize_entities(question)
    recognizer.print_entities(entities)

# 测试完整问答流程
print("\n\n" + "="*80)
print("测试完整问答流程")
print("="*80)

engine = QAEngine(use_llm=False)

test_q = ["寒性的药材有哪些？", "苦涩味的药材"]
for q in test_q:
    print(f"\n\n问题: {q}")
    print("-"*80)
    answer = engine.answer_question(q)
    print(f"回答:\n{answer}")
