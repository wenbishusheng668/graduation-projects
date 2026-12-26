"""
知识图谱Schema设计模块
定义节点类型、关系类型和属性
"""

# ============================================
# 节点类型定义 (Node Labels)
# ============================================
NODE_TYPES = {
    'Herb': {
        'label': 'Herb',
        'description': '中药材',
        'properties': {
            'name': {'type': 'str', 'required': True, 'unique': True, 'desc': '药材名称'},
            'nature': {'type': 'str', 'required': False, 'desc': '药性（寒、热、温、凉、平）'},
            'flavor': {'type': 'str', 'required': False, 'desc': '药味（酸、苦、甘、辛、咸）'},
            'meridian': {'type': 'str', 'required': False, 'desc': '归经'},
            'efficacy': {'type': 'str', 'required': False, 'desc': '功效'},
            'indications': {'type': 'str', 'required': False, 'desc': '主治'},
            'toxicity': {'type': 'str', 'required': False, 'desc': '毒性'},
            'contraindications': {'type': 'str', 'required': False, 'desc': '禁忌'},
            'source': {'type': 'str', 'required': False, 'desc': '来源（植物/动物/矿物）'},
            'dosage': {'type': 'str', 'required': False, 'desc': '用法用量'},
            'processing': {'type': 'str', 'required': False, 'desc': '炮制方法'}
        }
    },
    
    'Prescription': {
        'label': 'Prescription',
        'description': '中药方剂',
        'properties': {
            'name': {'type': 'str', 'required': True, 'unique': True, 'desc': '方剂名称'},
            'composition': {'type': 'str', 'required': False, 'desc': '组成药材'},
            'efficacy': {'type': 'str', 'required': False, 'desc': '功效'},
            'indications': {'type': 'str', 'required': False, 'desc': '主治'},
            'usage': {'type': 'str', 'required': False, 'desc': '用法'},
            'dosage': {'type': 'str', 'required': False, 'desc': '用量'},
            'category': {'type': 'str', 'required': False, 'desc': '方剂分类'},
            'source': {'type': 'str', 'required': False, 'desc': '出处'}
        }
    },
    
    'Symptom': {
        'label': 'Symptom',
        'description': '症状/病症',
        'properties': {
            'name': {'type': 'str', 'required': True, 'unique': True, 'desc': '症状名称'},
            'category': {'type': 'str', 'required': False, 'desc': '症状分类'},
            'description': {'type': 'str', 'required': False, 'desc': '症状描述'}
        }
    },
    
    'Book': {
        'label': 'Book',
        'description': '中医古籍',
        'properties': {
            'title': {'type': 'str', 'required': True, 'unique': True, 'desc': '书名'},
            'author': {'type': 'str', 'required': False, 'desc': '作者'},
            'era': {'type': 'str', 'required': False, 'desc': '朝代'},
            'category': {'type': 'str', 'required': False, 'desc': '分类'},
            'volume': {'type': 'str', 'required': False, 'desc': '卷数'},
            'description': {'type': 'str', 'required': False, 'desc': '简介'},
            'date': {'type': 'str', 'required': False, 'desc': '年代'}
        }
    },
    
    'Author': {
        'label': 'Author',
        'description': '作者',
        'properties': {
            'name': {'type': 'str', 'required': True, 'unique': True, 'desc': '作者姓名'},
            'era': {'type': 'str', 'required': False, 'desc': '朝代'},
            'bio': {'type': 'str', 'required': False, 'desc': '简介'}
        }
    },
    
    'Category': {
        'label': 'Category',
        'description': '书籍分类',
        'properties': {
            'name': {'type': 'str', 'required': True, 'unique': True, 'desc': '分类名称'},
            'level': {'type': 'int', 'required': False, 'desc': '分类层级'},
            'parent': {'type': 'str', 'required': False, 'desc': '父分类'}
        }
    }
}

# ============================================
# 关系类型定义 (Relationship Types)
# ============================================
RELATIONSHIP_TYPES = {
    'CONTAINS': {
        'type': 'CONTAINS',
        'description': '方剂包含药材',
        'start_node': 'Prescription',
        'end_node': 'Herb',
        'properties': {
            'dosage': {'type': 'str', 'desc': '剂量'},
            'role': {'type': 'str', 'desc': '在方剂中的作用（君、臣、佐、使）'}
        }
    },
    
    'TREATS': {
        'type': 'TREATS',
        'description': '治疗',
        'start_node': ['Herb', 'Prescription'],
        'end_node': 'Symptom',
        'properties': {
            'efficacy': {'type': 'str', 'desc': '治疗效果'}
        }
    },
    
    'RECORDED_IN': {
        'type': 'RECORDED_IN',
        'description': '记载于',
        'start_node': ['Herb', 'Prescription'],
        'end_node': 'Book',
        'properties': {
            'book': {'type': 'str', 'desc': '书籍名称'},
            'chapter': {'type': 'str', 'desc': '章节'}
        }
    },
    
    'WRITTEN_BY': {
        'type': 'WRITTEN_BY',
        'description': '由...撰写',
        'start_node': 'Book',
        'end_node': 'Author',
        'properties': {}
    },
    
    'BELONGS_TO': {
        'type': 'BELONGS_TO',
        'description': '属于分类',
        'start_node': 'Book',
        'end_node': 'Category',
        'properties': {}
    },
    
    'SIMILAR_TO': {
        'type': 'SIMILAR_TO',
        'description': '相似于（药材之间）',
        'start_node': 'Herb',
        'end_node': 'Herb',
        'properties': {
            'similarity_type': {'type': 'str', 'desc': '相似类型（功效、性味等）'}
        }
    },
    
    'COMBINES_WITH': {
        'type': 'COMBINES_WITH',
        'description': '配伍（药材常一起使用）',
        'start_node': 'Herb',
        'end_node': 'Herb',
        'properties': {
            'purpose': {'type': 'str', 'desc': '配伍目的'}
        }
    }
}

# ============================================
# 索引定义
# ============================================
INDEXES = [
    ('Herb', 'name'),
    ('Herb', 'nature'),
    ('Herb', 'flavor'),
    ('Herb', 'meridian'),
    ('Prescription', 'name'),
    ('Prescription', 'category'),
    ('Symptom', 'name'),
    ('Book', 'title'),
    ('Book', 'category'),
    ('Author', 'name'),
    ('Category', 'name')
]

# ============================================
# 约束定义
# ============================================
CONSTRAINTS = [
    ('Herb', 'name', 'UNIQUE'),
    ('Prescription', 'name', 'UNIQUE'),
    ('Symptom', 'name', 'UNIQUE'),
    ('Book', 'title', 'UNIQUE'),
    ('Author', 'name', 'UNIQUE'),
    ('Category', 'name', 'UNIQUE')
]


def print_schema_summary():
    """打印Schema概要"""
    print("="*70)
    print("中药材知识图谱 Schema 设计")
    print("="*70)
    
    print("\n📦 节点类型 (6种):")
    for label, info in NODE_TYPES.items():
        prop_count = len(info['properties'])
        print(f"  • {label}: {info['description']} ({prop_count}个属性)")
    
    print("\n🔗 关系类型 (7种):")
    for rel_type, info in RELATIONSHIP_TYPES.items():
        start = info['start_node']
        if isinstance(start, list):
            start_str = '/'.join(start)
        else:
            start_str = start
        print(f"  • {rel_type}: ({start_str})-{info['description']}->({info['end_node']})")
    
    print(f"\n📊 索引数量: {len(INDEXES)}")
    print(f"🔒 约束数量: {len(CONSTRAINTS)}")
    print("="*70)


def generate_cypher_constraints():
    """生成创建约束的Cypher语句"""
    cypher_statements = []
    
    for label, property_name, constraint_type in CONSTRAINTS:
        if constraint_type == 'UNIQUE':
            constraint_name = f"{label.lower()}_{property_name.lower()}_unique"
            cypher = f"CREATE CONSTRAINT {constraint_name} IF NOT EXISTS FOR (n:{label}) REQUIRE n.{property_name} IS UNIQUE;"
            cypher_statements.append(cypher)
    
    return '\n'.join(cypher_statements)


def generate_cypher_indexes():
    """生成创建索引的Cypher语句"""
    cypher_statements = []
    
    for label, property_name in INDEXES:
        index_name = f"{label.lower()}_{property_name.lower()}_index"
        cypher = f"CREATE INDEX {index_name} IF NOT EXISTS FOR (n:{label}) ON (n.{property_name});"
        cypher_statements.append(cypher)
    
    return '\n'.join(cypher_statements)


if __name__ == "__main__":
    print_schema_summary()
    
    print("\n\n约束定义:")
    print(generate_cypher_constraints())
    
    print("\n\n索引定义:")
    print(generate_cypher_indexes())
