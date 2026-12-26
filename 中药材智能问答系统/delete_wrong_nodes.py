from neo4j import GraphDatabase

driver = GraphDatabase.driver('neo4j://localhost:7687', auth=('neo4j', '12345678'))
session = driver.session(database='neo4j')

# 删除错误的节点
wrong_names = ['痘疮', '乌根', '金鹊花']
for name in wrong_names:
    session.run('MATCH (h:Herb {name: $name}) DETACH DELETE h', name=name)
    print(f'已删除: {name}')

# 验证
r = session.run('MATCH (h:Herb)-[:TREATS]->(s:Symptom {name: "气虚"}) RETURN h.name').values()
print(f'\n治疗气虚的药材数: {len(r)}')
if r:
    for item in r:
        print(f'  - {item[0]}')

driver.close()

