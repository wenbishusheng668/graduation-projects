"""
重新建立正确的症状-药材治疗关系
使用更严格的匹配规则
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from neo4j import GraphDatabase
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE


def rebuild_treats_relations():
    """重建治疗关系"""
    print("\n" + "="*80)
    print("重建症状-药材治疗关系")
    print("="*80)
    
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    with driver.session(database=NEO4J_DATABASE) as session:
        # 1. 删除所有现有的TREATS关系
        print("\n【1】删除现有TREATS关系...")
        result = session.run("MATCH ()-[r:TREATS]->() DELETE r RETURN count(r) AS deleted")
        deleted = result.single()['deleted']
        print(f"  ✓ 已删除 {deleted} 条TREATS关系")
        
        # 2. 定义明确的症状关键词映射
        print("\n【2】建立症状关键词映射...")
        
        symptom_mapping = {
            '气虚': ['气虚', '气短', '乏力', '疲倦', '神疲'],
            '血虚': ['血虚', '面色萎黄', '唇白'],
            '阴虚': ['阴虚', '潮热', '盗汗', '五心烦热'],
            '阳虚': ['阳虚', '畏寒', '肢冷', '小便清长'],
            '脾虚': ['脾虚', '食少', '便溏', '腹胀'],
            '肾虚': ['肾虚', '腰膝酸软', '耳鸣', '遗精'],
            '咳嗽': ['咳嗽', '咳喘', '痰多'],
            '失眠': ['失眠', '不寐', '难以入睡', '多梦'],
            '头痛': ['头痛', '头风', '偏头痛'],
            '发热': ['发热', '高热', '壮热'],
        }
        
        # 3. 从药材的主治文本中建立关系（更严格的匹配）
        print("\n【3】重新建立治疗关系...")
        
        total_relations = 0
        
        for symptom_name, keywords in symptom_mapping.items():
            # 确保症状节点存在
            session.run("""
                MERGE (s:Symptom {name: $symptom})
            """, symptom=symptom_name)
            
            # 查找主治文本中包含关键词的药材
            for keyword in keywords:
                result = session.run("""
                    MATCH (h:Herb)
                    WHERE h.indications CONTAINS $keyword
                    AND size(h.name) > 1  // 排除单字节点
                    AND NOT h.name CONTAINS '第'  // 排除章节标题
                    AND NOT h.name CONTAINS '脉证'
                    AND (h.nature IS NOT NULL OR h.flavor IS NOT NULL)  // 至少有药性或药味
                    RETURN h.name AS name
                """, keyword=keyword)
                
                herbs = [r['name'] for r in result]
                
                for herb_name in herbs:
                    session.run("""
                        MATCH (h:Herb {name: $herb}), (s:Symptom {name: $symptom})
                        MERGE (h)-[:TREATS]->(s)
                    """, herb=herb_name, symptom=symptom_name)
                    total_relations += 1
            
            print(f"  ✓ {symptom_name}: 建立了关系")
        
        print(f"\n总计建立 {total_relations} 条TREATS关系")
        
        # 4. 验证：检查气虚的治疗药材
        print("\n【4】验证效果 - 治疗气虚的药材:")
        result = session.run("""
            MATCH (h:Herb)-[:TREATS]->(s:Symptom {name: "气虚"})
            RETURN h.name AS herb, h.nature AS nature, h.flavor AS flavor
            ORDER BY h.name
        """)
        
        herbs = list(result)
        for record in herbs:
            print(f"  - {record['herb']} (性:{record['nature']}, 味:{record['flavor']})")
        
        print(f"\n共 {len(herbs)} 个药材")
    
    driver.close()
    print("\n✅ 重建完成！")


if __name__ == "__main__":
    rebuild_treats_relations()
