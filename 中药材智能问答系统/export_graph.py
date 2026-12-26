from neo4j import GraphDatabase
import os

# 配置数据库连接
URI = "bolt://localhost:7687"
USERNAME = ""
PASSWORD = ""  # 请修改为你的密码

def export_graph_to_cypher():
    driver = GraphDatabase.driver(URI, auth=(USERNAME, PASSWORD))
    
    output_file = "knowledge_graph_export.cypher"
    
    with driver.session() as session:
        with open(output_file, 'w', encoding='utf-8') as f:
            # 1. 导出 Herb 节点
            print("正在导出 Herb 节点...")
            result = session.run("MATCH (h:Herb) RETURN h")
            for record in result:
                herb = record['h']
                name = str(herb['name']).replace("'", "\\'")
                nature = str(herb.get('nature', '')).replace("'", "\\'")
                flavor = str(herb.get('flavor', '')).replace("'", "\\'")
                meridian = str(herb.get('meridian', '')).replace("'", "\\'")
                efficacy = str(herb.get('efficacy', '')).replace("'", "\\'")
                indications = str(herb.get('indications', '')).replace("'", "\\'")
                
                cypher_line = (
                    f"CREATE (h:Herb {{name: '{name}', nature: '{nature}', "
                    f"flavor: '{flavor}', meridian: '{meridian}', "
                    f"efficacy: '{efficacy}', indications: '{indications}'}});\n"
                )
                f.write(cypher_line)
            
            # 2. 导出 Symptom 节点
            print("正在导出 Symptom 节点...")
            result = session.run("MATCH (s:Symptom) RETURN s")
            for record in result:
                symptom = record['s']
                name = str(symptom['name']).replace("'", "\\'")
                f.write(f"CREATE (s:Symptom {{name: '{name}'}});\n")
            
            # 3. 导出 Prescription 节点
            print("正在导出 Prescription 节点...")
            result = session.run("MATCH (p:Prescription) RETURN p")
            for record in result:
                pres = record['p']
                name = str(pres['name']).replace("'", "\\'")
                indications = str(pres.get('indications', '')).replace("'", "\\'")
                f.write(f"CREATE (p:Prescription {{name: '{name}', indications: '{indications}'}});\n")
            
            # 4. 导出关系 (TREATS, CONTAINS, CONTRAINDICATED_WITH 等)
            print("正在导出关系...")
            result = session.run("""
                MATCH (a)-[r]->(b) 
                RETURN labels(a)[0] AS startLabel, a.name AS startName, 
                       type(r) AS relType, 
                       labels(b)[0] AS endLabel, b.name AS endName
            """)
            for record in result:
                start_label = record['startLabel']
                start_name = str(record['startName']).replace("'", "\\'")
                rel_type = record['relType']
                end_label = record['endLabel']
                end_name = str(record['endName']).replace("'", "\\'")
                
                f.write(
                    f"MATCH (a:{start_label} {{name: '{start_name}'}}), "
                    f"(b:{end_label} {{name: '{end_name}'}}) "
                    f"CREATE (a)-[:{rel_type}]->(b);\n"
                )
    
    driver.close()
    print(f"导出完成！文件已保存为: {os.path.abspath(output_file)}")

if __name__ == "__main__":
    export_graph_to_cypher()
