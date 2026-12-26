"""
实体识别模块
从自然语言问题中识别药材名、症状名、性味等实体
"""
import re
from typing import List, Dict, Tuple
import jieba


class EntityRecognizer:
    """实体识别器"""
    
    def __init__(self):
        # 药性词典
        self.nature_words = ['寒', '热', '温', '凉', '平', '微温', '微寒', '大热', '大寒']
        # 药味词典
        self.flavor_words = ['甘', '苦', '辛', '酸', '咸', '涩', '淡']
        # 归经词典
        self.meridian_words = ['心', '肝', '脾', '肺', '肾', '胃', '胆', '大肠', '小肠', '膀胱', '三焦']
        # 症状关键词
        self.symptom_keywords = ['虚', '痛', '热', '寒', '咳', '喘', '泻', '便秘', '失眠', '头晕', '腰痛']
        
        # 加载药材名称词典（从Neo4j或文件加载）
        self.herb_names = set()
        self.symptom_names = set()
        self.prescription_names = set()
    
    def load_herb_names(self, herb_names: List[str]):
        """加载药材名称词典
        
        Args:
            herb_names: 药材名称列表
        """
        self.herb_names = set(herb_names)
        # 添加到jieba词典
        for name in herb_names:
            jieba.add_word(name, freq=10000, tag='n_herb')
    
    def load_prescription_names(self, prescription_names: List[str]):
        """加载方剂名称词典
        
        Args:
            prescription_names: 方剂名称列表
        """
        self.prescription_names = set(prescription_names)
        for name in prescription_names:
            jieba.add_word(name, freq=10000, tag='n_prescription')
    
    def load_symptom_names(self, symptom_names: List[str]):
        """加载症状名称词典
        
        Args:
            symptom_names: 症状名称列表
        """
        # 排除药性词，避免误识别
        nature_words = ['寒性', '温性', '热性', '凉性', '平性']
        filtered_names = [name for name in symptom_names if name not in nature_words]
        
        self.symptom_names = set(filtered_names)
        for name in filtered_names:
            jieba.add_word(name, freq=10000, tag='n_symptom')
    
    def recognize_entities(self, question: str) -> Dict[str, List[str]]:
        """识别问题中的实体
        
        Args:
            question: 用户问题
            
        Returns:
            实体字典 {'herbs': [], 'symptoms': [], 'natures': [], 'flavors': [], 'meridians': []}
        """
        entities = {
            'herbs': [],
            'symptoms': [],
            'natures': [],
            'flavors': [],
            'meridians': [],
            'keywords': []
        }
        
        # 1. 识别药性
        for nature in self.nature_words:
            if nature in question:
                entities['natures'].append(nature)
        
        # 2. 识别药味
        for flavor in self.flavor_words:
            # 匹配"味甘"、"味苦"等模式
            if re.search(rf'味{flavor}', question) or re.search(rf'{flavor}味', question):
                entities['flavors'].append(flavor)
        
        # 3. 识别归经
        for meridian in self.meridian_words:
            if re.search(rf'归{meridian}经', question) or re.search(rf'入{meridian}经', question):
                entities['meridians'].append(meridian)
        
        # 4. 识别药材名称（精确匹配）
        for herb in self.herb_names:
            if herb in question:
                entities['herbs'].append(herb)
        
        # 5. 识别症状名称（排除药性词）
        for symptom in self.symptom_names:
            # 避免将“寒性”、“温性”等药性词误识别为症状
            if symptom in question and symptom not in self.nature_words:
                entities['symptoms'].append(symptom)
        
        # 6. 如果没有识别到药材，尝试使用分词
        if not entities['herbs']:
            words = jieba.lcut(question)
            # 查找可能的药材名（较长的名词）
            for word in words:
                if len(word) >= 2 and word not in ['什么', '哪些', '怎么', '如何', '治疗', '功效']:
                    if word in self.herb_names:
                        entities['herbs'].append(word)
                    elif any(sym in word for sym in self.symptom_keywords):
                        entities['symptoms'].append(word)
        
        return entities
    
    def print_entities(self, entities: Dict[str, List[str]]):
        """打印识别的实体"""
        print("\n识别的实体:")
        if entities['herbs']:
            print(f"  药材: {', '.join(entities['herbs'])}")
        if entities['symptoms']:
            print(f"  症状: {', '.join(entities['symptoms'])}")
        if entities['natures']:
            print(f"  药性: {', '.join(entities['natures'])}")
        if entities['flavors']:
            print(f"  药味: {', '.join(entities['flavors'])}")
        if entities['meridians']:
            print(f"  归经: {', '.join(entities['meridians'])}")


# 测试
if __name__ == "__main__":
    recognizer = EntityRecognizer()
    
    # 添加一些测试药材
    recognizer.load_herb_names(['人参', '黄芪', '当归', '甘草', '白术', '黄连', '黄芩'])
    recognizer.load_symptom_names(['气虚', '血虚', '脾虚', '肾虚', '失眠', '头晕'])
    
    # 测试问题
    test_questions = [
        "人参的功效是什么？",
        "治疗气虚的药材有哪些？",
        "寒性的药材有哪些？",
        "归肺经的药材",
        "黄芪性味如何？"
    ]
    
    for question in test_questions:
        print(f"\n问题: {question}")
        entities = recognizer.recognize_entities(question)
        recognizer.print_entities(entities)
