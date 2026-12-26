from neo4j import GraphDatabase

driver = GraphDatabase.driver('neo4j://localhost:7687', auth=('neo4j', '12345678'))
session = driver.session(database='neo4j')

# 查找并删除"寒性"症状
r = session.run('MATCH (s:Symptom) WHERE s.name IN ["寒性", "温性", "热性", "凉性", "平性"] RETURN s.name').values()
print('需要删除的症状:', [x[0] for x in r])

for name in ['寒性', '温性', '热性', '凉性', '平性']:
    session.run('MATCH (s:Symptom {name: $name}) DELETE s', name=name)
    print(f'已删除: {name}')

driver.close()
print('\n✅ 完成')

