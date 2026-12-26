from neo4j import GraphDatabase

driver = GraphDatabase.driver('neo4j://localhost:7687', auth=('neo4j', '12345678'))
session = driver.session(database='neo4j')

# 检查气虚的治疗关系
r = session.run('MATCH (h:Herb)-[:TREATS]->(s:Symptom {name: "气虚"}) RETURN count(h) AS cnt').single()
print(f'治疗气虚的药材数: {r["cnt"]}')

# 检查甘草的禁忌
r = session.run('MATCH (h1:Herb {name: "甘草"})-[:CONTRAINDICATED_WITH]-(h2:Herb) RETURN h2.name').values()
print(f'甘草的禁忌药材: {[x[0] for x in r]}')

driver.close()
