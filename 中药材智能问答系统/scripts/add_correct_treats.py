"""
手动添加正确的症状-药材治疗关系
基于中医常识和权威资料
"""
from neo4j import GraphDatabase

driver = GraphDatabase.driver('neo4j://localhost:7687', auth=('neo4j', '12345678'))
session = driver.session(database='neo4j')

# 定义正确的治疗关系（基于中医常识）
treats_relations = {
    '气虚': ['人参', '黄芪', '白术', '甘草', '党参', '山药'],
    '血虚': ['当归', '熟地', '白芍', '阿胶', '何首乌'],
    '阴虚': ['麦冬', '沙参', '玉竹', '石斛', '枸杞子'],
    '阳虚': ['附子', '肉桂', '干姜', '鹿茸', '巴戟天'],
    '咳嗽': ['杏仁', '贝母', '桔梗', '紫菀', '款冬花'],
    '失眠': ['酸枣仁', '远志', '夜交藤', '合欢皮', '龙骨'],
    '头痛': ['川芎', '白芷', '天麻', '羌活', '防风'],
    '发热': ['金银花', '连翘', '石膏', '知母', '黄芩'],
}

print("建立正确的治疗关系...\n")

total = 0
for symptom, herbs in treats_relations.items():
    # 确保症状节点存在
    session.run('MERGE (s:Symptom {name: $symptom})', symptom=symptom)
    
    count = 0
    for herb_name in herbs:
        # 检查药材是否存在
        result = session.run('MATCH (h:Herb {name: $name}) RETURN h', name=herb_name)
        if result.single():
            session.run('''
                MATCH (h:Herb {name: $herb}), (s:Symptom {name: $symptom})
                MERGE (h)-[:TREATS]->(s)
            ''', herb=herb_name, symptom=symptom)
            count += 1
            total += 1
    
    print(f"✓ {symptom}: {count}个药材")

print(f"\n总计建立 {total} 条TREATS关系")

# 验证气虚
r = session.run('MATCH (h:Herb)-[:TREATS]->(s:Symptom {name: "气虚"}) RETURN h.name ORDER BY h.name').values()
print(f"\n治疗气虚的药材 ({len(r)}个):")
for item in r:
    print(f"  - {item[0]}")

driver.close()
print("\n✅ 完成！")
