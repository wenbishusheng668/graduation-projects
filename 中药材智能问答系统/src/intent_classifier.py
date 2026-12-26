"""
意图识别模块
根据用户问题识别问答意图
"""
import re
from typing import Tuple, Optional


class IntentClassifier:
    """意图分类器"""
    
    def __init__(self):
        # 定义意图规则
        self.intent_rules = {
            'herb_info': [
                r'{herb}的功效',
                r'{herb}的作用',
                r'{herb}性味',
                r'{herb}归经',
                r'{herb}的.*信息'
            ],
            'herb_efficacy': [
                r'{herb}.*功效',
                r'{herb}.*能治',
                r'{herb}.*主治',
                r'{herb}.*作用'
            ],
            'herb_nature_flavor': [
                r'{herb}.*性味',
                r'{herb}.*什么性',
                r'{herb}.*什么味',
                r'{herb}.*性质'
            ],
            'herb_meridian': [
                r'{herb}.*归.*经',
                r'{herb}.*入.*经',
                r'{herb}.*归经'
            ],
            'symptom_herbs': [
                r'治疗.*{symptom}',
                r'{symptom}.*用什么药',
                r'{symptom}.*吃什么药',
                r'{symptom}.*药材'
            ],
            'herbs_by_nature': [
                r'{nature}性.*药材',
                r'{nature}性.*药'
            ],
            'herbs_by_flavor': [
                r'{flavor}味.*药材',
                r'{flavor}味.*药'
            ],
            'herbs_by_meridian': [
                r'归.*{meridian}.*经.*药材',
                r'入.*{meridian}.*经.*药'
            ],
            'herb_search': [
                r'包含.*{keyword}',
                r'查找.*{keyword}',
                r'搜索.*{keyword}'
            ],
            'herb_statistics': [
                r'多少.*药材',
                r'药材.*数量',
                r'统计.*信息',
                r'总共.*药材'
            ],
            'herb_toxicity': [
                r'{herb}.*有毒',
                r'{herb}.*毒性',
                r'{herb}.*安全'
            ],
            'all_symptoms': [
                r'有哪些.*症状',
                r'症状.*列表',
                r'什么.*症状'
            ]
        }
    
    def classify_intent(self, question: str, entities: dict) -> Tuple[str, dict]:
        """识别问题意图
        
        Args:
            question: 用户问题
            entities: 已识别的实体
            
        Returns:
            (意图类型, 参数)
        """
        question_lower = question.lower()
        
        # 统计各意图匹配度
        intent_scores = {}
        
        for intent, patterns in self.intent_rules.items():
            score = 0
            for pattern in patterns:
                # 替换占位符为实际实体
                test_pattern = pattern
                if '{herb}' in pattern and entities.get('herbs'):
                    test_pattern = pattern.replace('{herb}', entities['herbs'][0])
                if '{symptom}' in pattern and entities.get('symptoms'):
                    test_pattern = pattern.replace('{symptom}', entities['symptoms'][0])
                if '{nature}' in pattern and entities.get('natures'):
                    test_pattern = pattern.replace('{nature}', entities['natures'][0])
                if '{flavor}' in pattern and entities.get('flavors'):
                    test_pattern = pattern.replace('{flavor}', entities['flavors'][0])
                if '{meridian}' in pattern and entities.get('meridians'):
                    test_pattern = pattern.replace('{meridian}', entities['meridians'][0])
                if '{keyword}' in pattern and entities.get('keywords'):
                    test_pattern = pattern.replace('{keyword}', entities['keywords'][0])
                
                # 如果模式中没有占位符，直接匹配
                if re.search(test_pattern, question_lower):
                    score += 1
            
            if score > 0:
                intent_scores[intent] = score
        
        # 返回得分最高的意图
        if intent_scores:
            best_intent = max(intent_scores, key=intent_scores.get)
            
            # 构建参数
            params = {}
            if '{herb}' in str(self.intent_rules.get(best_intent, [])):
                params['herb'] = entities.get('herbs', [''])[0]
            if '{symptom}' in str(self.intent_rules.get(best_intent, [])):
                params['symptom'] = entities.get('symptoms', [''])[0]
            if '{nature}' in str(self.intent_rules.get(best_intent, [])):
                params['nature'] = entities.get('natures', [''])[0]
            if '{flavor}' in str(self.intent_rules.get(best_intent, [])):
                params['flavor'] = entities.get('flavors', [''])[0]
            if '{meridian}' in str(self.intent_rules.get(best_intent, [])):
                params['meridian'] = entities.get('meridians', [''])[0]
            
            return best_intent, params
        else:
            # 默认意图：根据实体类型推断
            if entities.get('herbs'):
                return 'herb_info', {'herb': entities['herbs'][0]}
            elif entities.get('symptoms'):
                return 'symptom_herbs', {'symptom': entities['symptoms'][0]}
            elif entities.get('natures'):
                return 'herbs_by_nature', {'nature': entities['natures'][0]}
            elif entities.get('flavors'):
                return 'herbs_by_flavor', {'flavor': entities['flavors'][0]}
            else:
                return 'unknown', {}
    
    def get_supported_intents(self) -> list:
        """获取支持的意图列表"""
        return list(self.intent_rules.keys())


# 测试
if __name__ == "__main__":
    classifier = IntentClassifier()
    
    test_questions = [
        ("人参的功效是什么？", {'herbs': ['人参'], 'symptoms': [], 'natures': [], 'flavors': [], 'meridians': []}),
        ("治疗气虚的药材有哪些？", {'herbs': [], 'symptoms': ['气虚'], 'natures': [], 'flavors': [], 'meridians': []}),
        ("寒性的药材有哪些？", {'herbs': [], 'symptoms': [], 'natures': ['寒'], 'flavors': [], 'meridians': []}),
        ("黄芪性味如何？", {'herbs': ['黄芪'], 'symptoms': [], 'natures': [], 'flavors': [], 'meridians': []}),
    ]
    
    for question, entities in test_questions:
        intent, params = classifier.classify_intent(question, entities)
        print(f"问题: {question}")
        print(f"意图: {intent}")
        print(f"参数: {params}\n")
