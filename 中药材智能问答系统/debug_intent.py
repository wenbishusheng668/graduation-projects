"""
调试意图分类问题
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from src.entity_recognizer import EntityRecognizer
from src.intent_classifier import IntentClassifier

recognizer = EntityRecognizer()
classifier = IntentClassifier()

# 模拟加载数据
recognizer.load_herb_names(['人参', '黄芪', '龙胆'])
recognizer.load_symptom_names(['气虚', '咳嗽', '寒性'])  # 故意包含"寒性"

question = "寒性的药材有哪些？"
print(f"问题: {question}\n")

# 实体识别
entities = recognizer.recognize_entities(question)
print("实体识别结果:")
for key, values in entities.items():
    if values:
        print(f"  {key}: {values}")

# 意图分类
intent, params = classifier.classify_intent(question, entities)
print(f"\n意图分类结果:")
print(f"  intent: {intent}")
print(f"  params: {params}")

# 检查所有意图的得分
print("\n各意图匹配详情:")
question_lower = question.lower()
for intent_name, patterns in classifier.intent_rules.items():
    score = 0
    for pattern in patterns:
        test_pattern = pattern
        if '{nature}' in pattern and entities.get('natures'):
            test_pattern = pattern.replace('{nature}', entities['natures'][0])
        if '{flavor}' in pattern and entities.get('flavors'):
            test_pattern = pattern.replace('{flavor}', entities['flavors'][0])
        
        import re
        if re.search(test_pattern, question_lower):
            score += 1
            print(f"  ✓ {intent_name}: 匹配模式 '{test_pattern}'")
    
    if score > 0:
        print(f"    => {intent_name} 得分: {score}")
