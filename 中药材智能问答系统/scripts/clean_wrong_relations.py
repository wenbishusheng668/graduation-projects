"""
清理错误的TREATS关系
删除那些不是真正药材的节点建立的关系
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from neo4j import GraphDatabase
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE


def clean_wrong_treats_relations():
    """清理错误的治疗关系"""
    print("\n" + "="*80)
    print("清理错误的治疗关系")
    print("="*80)
    
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    with driver.session(database=NEO4J_DATABASE) as session:
        # 1. 找出异常的药材节点（名称异常或没有基本属性）
        print("\n【1】查找异常的药材节点...")
        
        result = session.run("""
            MATCH (h:Herb)-[:TREATS]->()
            WHERE 
                size(h.name) <= 1 OR  // 名称太短
                h.name CONTAINS '第' OR  // 包含章节号
                h.name CONTAINS '章' OR
                h.name CONTAINS '卷' OR
                h.name CONTAINS '篇' OR
                h.nature IS NULL AND h.flavor IS NULL  // 没有任何药性药味
            RETURN h.name AS name, count(*) AS rel_count
            ORDER BY rel_count DESC
        """)
        
        wrong_herbs = []
        for record in result:
            wrong_herbs.append(record['name'])
            print(f"  - {record['name']} ({record['rel_count']}个关系)")
        
        print(f"\n发现 {len(wrong_herbs)} 个异常节点")
        
        # 2. 删除这些节点的所有TREATS关系
        if wrong_herbs:
            print("\n【2】删除错误的治疗关系...")
            
            for herb_name in wrong_herbs:
                session.run("""
                    MATCH (h:Herb {name: $name})-[r:TREATS]->()
                    DELETE r
                """, name=herb_name)
                
                print(f"  ✓ 已删除 {herb_name} 的所有TREATS关系")
            
            # 3. 删除这些异常节点本身
            print("\n【3】删除异常药材节点...")
            
            for herb_name in wrong_herbs:
                session.run("""
                    MATCH (h:Herb {name: $name})
                    OPTIONAL MATCH (h)-[r]-()
                    DELETE h, r
                """, name=herb_name)
                
                print(f"  ✓ 已删除节点: {herb_name}")
        
        # 4. 验证清理效果
        print("\n【4】验证清理效果...")
        
        result = session.run("""
            MATCH (h:Herb)-[:TREATS]->(s:Symptom {name: "气虚"})
            RETURN h.name AS herb, h.nature AS nature, h.flavor AS flavor
            ORDER BY h.name
        """)
        
        herbs = list(result)
        print(f"\n治疗气虚的药材（清理后）:")
        for record in herbs:
            print(f"  - {record['herb']} (性:{record['nature']}, 味:{record['flavor']})")
        
        print(f"\n总计: {len(herbs)} 个药材")
    
    driver.close()
    print("\n✅ 清理完成！")


if __name__ == "__main__":
    clean_wrong_treats_relations()
