"""
Cypher查询模板库
定义各种问答场景的Cypher查询模板
"""

# 查询模板字典
QUERY_TEMPLATES = {
    # 1. 查询药材基本信息
    'herb_info': {
        'description': '查询药材的性味、归经、功效等基本信息',
        'pattern': ['{herb}的功效', '{herb}的作用', '{herb}性味', '{herb}归经'],
        'cypher': """
        MATCH (h:Herb {name: $herb})
        RETURN h.name AS 药材, h.nature AS 性, h.flavor AS 味, 
               h.meridian AS 归经, h.efficacy AS 功效, 
               h.indications AS 主治, h.toxicity AS 毒性
        """,
        'required_params': ['herb']
    },
    
    # 2. 查询药材的功效
    'herb_efficacy': {
        'description': '查询特定药材的功效',
        'pattern': ['{herb}有什么功效', '{herb}能治什么', '{herb}主治'],
        'cypher': """
        MATCH (h:Herb {name: $herb})
        RETURN h.name AS 药材, h.efficacy AS 功效, h.indications AS 主治
        """,
        'required_params': ['herb']
    },
    
    # 3. 查询药材的性味
    'herb_nature_flavor': {
        'description': '查询药材的性味',
        'pattern': ['{herb}性味如何', '{herb}是什么性', '{herb}是什么味'],
        'cypher': """
        MATCH (h:Herb {name: $herb})
        RETURN h.name AS 药材, h.nature AS 性, h.flavor AS 味
        """,
        'required_params': ['herb']
    },
    
    # 4. 查询归经
    'herb_meridian': {
        'description': '查询药材归经',
        'pattern': ['{herb}归什么经', '{herb}归经'],
        'cypher': """
        MATCH (h:Herb {name: $herb})
        RETURN h.name AS 药材, h.meridian AS 归经
        """,
        'required_params': ['herb']
    },
    
    # 5. 查询治疗某症状的药材
    'symptom_herbs': {
        'description': '查询治疗某种症状的药材',
        'pattern': ['治疗{symptom}的药材', '{symptom}用什么药', '{symptom}吃什么药'],
        'cypher': """
        MATCH (h:Herb)-[:TREATS]->(s:Symptom {name: $symptom})
        RETURN h.name AS 药材, h.efficacy AS 功效
        """,
        'required_params': ['symptom']
    },
    
    # 6. 查询某性质的药材
    'herbs_by_nature': {
        'description': '查询某性质的药材',
        'pattern': ['{nature}性的药材有哪些', '有哪些{nature}性药'],
        'cypher': """
        MATCH (h:Herb {nature: $nature})
        RETURN h.name AS 药材, h.flavor AS 味, h.efficacy AS 功效
        LIMIT 20
        """,
        'required_params': ['nature']
    },
    
    # 7. 查询某味的药材
    'herbs_by_flavor': {
        'description': '查询某味的药材',
        'pattern': ['{flavor}味的药材有哪些', '有哪些{flavor}味药'],
        'cypher': """
        MATCH (h:Herb)
        WHERE h.flavor CONTAINS '{flavor}'
        RETURN h.name AS 药材, h.nature AS 性, h.efficacy AS 功效
        LIMIT 20
        """,
        'required_params': ['flavor']
    },
    
    # 8. 查询归某经的药材
    'herbs_by_meridian': {
        'description': '查询归某经的药材',
        'pattern': ['归{meridian}经的药材', '入{meridian}经的药'],
        'cypher': """
        MATCH (h:Herb)
        WHERE h.meridian CONTAINS '{meridian}'
        RETURN h.name AS 药材, h.nature AS 性, h.flavor AS 味
        LIMIT 20
        """,
        'required_params': ['meridian']
    },
    
    # 9. 模糊查询药材名称
    'herb_search': {
        'description': '根据关键词搜索药材',
        'pattern': ['包含{keyword}的药材', '查找{keyword}'],
        'cypher': """
        MATCH (h:Herb)
        WHERE h.name CONTAINS '{keyword}'
        RETURN h.name AS 药材, h.nature AS 性, h.flavor AS 味
        LIMIT 10
        """,
        'required_params': ['keyword']
    },
    
    # 10. 统计查询
    'herb_statistics': {
        'description': '统计信息',
        'pattern': ['有多少药材', '药材数量', '统计信息'],
        'cypher': """
        MATCH (h:Herb)
        RETURN count(h) AS 药材总数
        """,
        'required_params': []
    },
    
    # 11. 查询药材毒性
    'herb_toxicity': {
        'description': '查询药材毒性',
        'pattern': ['{herb}有毒吗', '{herb}的毒性'],
        'cypher': """
        MATCH (h:Herb {name: $herb})
        RETURN h.name AS 药材, h.toxicity AS 毒性
        """,
        'required_params': ['herb']
    },
    
    # 12. 查询所有症状
    'all_symptoms': {
        'description': '查询所有症状',
        'pattern': ['有哪些症状', '症状列表'],
        'cypher': """
        MATCH (s:Symptom)
        RETURN s.name AS 症状
        ORDER BY s.name
        """,
        'required_params': []
    },
    
    # 13. 查询方剂组成
    'prescription_composition': {
        'description': '查询方剂的药材组成',
        'pattern': ['{prescription}包含哪些药材', '{prescription}的组成'],
        'cypher': """
        MATCH (p:Prescription {name: $prescription})-[:CONTAINS]->(h:Herb)
        RETURN p.name AS 方剂, h.name AS 药材, h.nature AS 性, h.flavor AS 味
        ORDER BY h.name
        """,
        'required_params': ['prescription']
    },
    
    # 14. 查询方剂功效
    'prescription_info': {
        'description': '查询方剂的功效主治',
        'pattern': ['{prescription}的功效', '{prescription}主治什么'],
        'cypher': """
        MATCH (p:Prescription {name: $prescription})
        RETURN p.name AS 方剂, p.indications AS 主治, p.source AS 来源
        """,
        'required_params': ['prescription']
    },
    
    # 15. 查询药材配伍
    'herb_compatibility': {
        'description': '查询药材的配伍关系',
        'pattern': ['{herb}和什么药配伍', '{herb}的配伍'],
        'cypher': """
        MATCH (h1:Herb {name: $herb})-[r:SIMILAR_TO|COMBINES_WITH]-(h2:Herb)
        RETURN h1.name AS 药材, h2.name AS 配伍药材, type(r) AS 关系类型, r.reason AS 配伍功效
        """,
        'required_params': ['herb']
    },
    
    # 16. 查询药材禁忌
    'herb_contraindication': {
        'description': '查询药材的配伍禁忌（十八反十九畏）',
        'pattern': ['{herb}的禁忌', '{herb}反什么药', '{herb}畏什么药'],
        'cypher': """
        MATCH (h1:Herb {name: $herb})-[r:CONTRAINDICATED_WITH]-(h2:Herb)
        RETURN h1.name AS 药材, h2.name AS 禁忌药材, r.type AS 禁忌类型, r.reason AS 关系
        ORDER BY r.type
        """,
        'required_params': ['herb']
    }
}


def get_template_by_intent(intent: str) -> dict:
    """根据意图获取查询模板
    
    Args:
        intent: 意图类型
        
    Returns:
        查询模板字典
    """
    return QUERY_TEMPLATES.get(intent)


def get_all_intents() -> list:
    """获取所有支持的意图
    
    Returns:
        意图列表
    """
    return list(QUERY_TEMPLATES.keys())


def print_templates():
    """打印所有查询模板"""
    print("="*70)
    print("Cypher查询模板库")
    print("="*70)
    
    for intent, template in QUERY_TEMPLATES.items():
        print(f"\n【{intent}】")
        print(f"描述: {template['description']}")
        print(f"示例: {', '.join(template['pattern'][:3])}")
        print(f"参数: {template['required_params']}")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    print_templates()
