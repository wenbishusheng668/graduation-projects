"""
增强知识图谱关系构建
1. 从本草书中提取症状-药材TREATS关系
2. 添加示例配伍关系
"""
import sys
from pathlib import Path
from neo4j import GraphDatabase
from tqdm import tqdm
import re

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE


class RelationshipBuilder:
    """关系构建器"""
    
    def __init__(self):
        self.driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        self.database = NEO4J_DATABASE
        
        # 常见症状关键词
        self.symptom_keywords = [
            '气虚', '血虚', '脾虚', '肾虚', '肺虚', '心虚', '肝虚',
            '失眠', '头晕', '头痛', '咳嗽', '气喘', '腹泻', '便秘',
            '发热', '恶寒', '疼痛', '肿胀', '出血', '呕吐',
            '食欲不振', '乏力', '盗汗', '自汗', '遗精', '月经不调'
        ]
    
    def close(self):
        """关闭数据库连接"""
        if self.driver:
            self.driver.close()
    
    def extract_symptoms_from_herb_text(self, herb_name: str, text: str) -> list:
        """从药材文本中提取症状
        
        Args:
            herb_name: 药材名称
            text: 药材描述文本
            
        Returns:
            症状列表
        """
        symptoms = []
        
        # 查找"主"字后面的内容（主治）
        main_match = re.search(r'主([^。；]{5,100})', text)
        if main_match:
            indications = main_match.group(1)
            
            # 匹配已知症状
            for symptom in self.symptom_keywords:
                if symptom in indications:
                    symptoms.append(symptom)
        
        return symptoms
    
    def build_treats_relationships(self):
        """建立症状-药材治疗关系
        
        从已导入的药材节点中，根据其indications属性建立TREATS关系
        """
        print("\n" + "="*70)
        print("建立症状-药材 TREATS 关系")
        print("="*70)
        
        with self.driver.session(database=self.database) as session:
            # 获取所有有主治信息的药材
            result = session.run("""
                MATCH (h:Herb)
                WHERE h.indications IS NOT NULL AND h.indications <> ''
                RETURN h.name AS name, h.indications AS indications
            """)
            
            herbs = [(record['name'], record['indications']) for record in result]
            print(f"📊 找到 {len(herbs)} 个有主治信息的药材")
            
            relationship_count = 0
            
            # 为每个药材建立与症状的关系
            for herb_name, indications in tqdm(herbs, desc="建立治疗关系"):
                # 提取症状
                symptoms = self.extract_symptoms_from_herb_text(herb_name, indications)
                
                for symptom in symptoms:
                    # 创建或更新症状节点
                    session.run("""
                        MERGE (s:Symptom {name: $symptom})
                    """, symptom=symptom)
                    
                    # 建立TREATS关系
                    session.run("""
                        MATCH (h:Herb {name: $herb}), (s:Symptom {name: $symptom})
                        MERGE (h)-[:TREATS]->(s)
                    """, herb=herb_name, symptom=symptom)
                    
                    relationship_count += 1
            
            print(f"\n✅ 共建立 {relationship_count} 个 TREATS 关系")
    
    def add_herb_compatibility_examples(self):
        """添加药材配伍示例关系
        
        基于中医经典配伍添加：
        - SIMILAR_TO (相须、相使)
        - COMBINES_WITH (常用组合)
        """
        print("\n" + "="*70)
        print("添加药材配伍关系")
        print("="*70)
        
        # 经典配伍示例
        compatibility_pairs = [
            # 相须（协同增效）
            ('人参', '黄芪', '相须', '补气'),
            ('当归', '川芎', '相须', '活血补血'),
            ('石膏', '知母', '相须', '清热泻火'),
            ('麻黄', '桂枝', '相须', '发汗解表'),
            
            # 相使（辅助增强）
            ('黄芪', '茯苓', '相使', '益气利水'),
            ('黄连', '木香', '相使', '清热理气'),
            ('大黄', '芒硝', '相使', '泻下攻积'),
            
            # 常用配伍
            ('人参', '白术', '配伍', '健脾益气'),
            ('人参', '茯苓', '配伍', '益气安神'),
            ('当归', '白芍', '配伍', '养血调经'),
            ('熟地', '山茱萸', '配伍', '滋阴补肾'),
            ('枸杞', '菊花', '配伍', '明目'),
            ('金银花', '连翘', '配伍', '清热解毒'),
        ]
        
        with self.driver.session(database=self.database) as session:
            count = 0
            for herb1, herb2, relation_type, description in tqdm(compatibility_pairs, desc="添加配伍关系"):
                # 检查两个药材是否都存在
                check_result = session.run("""
                    MATCH (h1:Herb {name: $herb1}), (h2:Herb {name: $herb2})
                    RETURN h1.name AS h1, h2.name AS h2
                """, herb1=herb1, herb2=herb2)
                
                if check_result.single():
                    # 根据关系类型创建不同的关系
                    if relation_type == '相须':
                        session.run("""
                            MATCH (h1:Herb {name: $herb1}), (h2:Herb {name: $herb2})
                            MERGE (h1)-[r:SIMILAR_TO {type: $type, reason: $reason}]->(h2)
                        """, herb1=herb1, herb2=herb2, type=relation_type, reason=description)
                    else:
                        session.run("""
                            MATCH (h1:Herb {name: $herb1}), (h2:Herb {name: $herb2})
                            MERGE (h1)-[r:COMBINES_WITH {type: $type, reason: $reason}]->(h2)
                        """, herb1=herb1, herb2=herb2, type=relation_type, reason=description)
                    
                    count += 1
            
            print(f"\n✅ 共添加 {count} 个配伍关系")
    
    def add_prescription_examples(self):
        """添加示例方剂节点和CONTAINS关系"""
        print("\n" + "="*70)
        print("添加示例方剂")
        print("="*70)
        
        # 经典方剂
        prescriptions = [
            {
                'name': '四君子汤',
                'herbs': ['人参', '白术', '茯苓', '甘草'],
                'indications': '脾胃气虚',
                'source': '太平惠民和剂局方'
            },
            {
                'name': '六味地黄丸',
                'herbs': ['熟地', '山茱萸', '山药', '泽泻', '牡丹皮', '茯苓'],
                'indications': '肾阴虚',
                'source': '小儿药证直诀'
            },
            {
                'name': '补中益气汤',
                'herbs': ['黄芪', '人参', '白术', '甘草', '当归', '陈皮', '升麻', '柴胡'],
                'indications': '中气下陷',
                'source': '脾胃论'
            },
            {
                'name': '归脾汤',
                'herbs': ['人参', '黄芪', '白术', '茯苓', '酸枣仁', '龙眼肉', '木香', '甘草', '当归', '远志'],
                'indications': '心脾两虚',
                'source': '济生方'
            }
        ]
        
        with self.driver.session(database=self.database) as session:
            prescription_count = 0
            contains_count = 0
            
            for presc in tqdm(prescriptions, desc="添加方剂"):
                # 创建方剂节点
                session.run("""
                    MERGE (p:Prescription {name: $name})
                    SET p.indications = $indications,
                        p.source = $source
                """, name=presc['name'], indications=presc['indications'], source=presc['source'])
                
                prescription_count += 1
                
                # 建立CONTAINS关系
                for herb_name in presc['herbs']:
                    session.run("""
                        MATCH (p:Prescription {name: $presc_name}), (h:Herb {name: $herb_name})
                        MERGE (p)-[:CONTAINS]->(h)
                    """, presc_name=presc['name'], herb_name=herb_name)
                    
                    contains_count += 1
            
            print(f"\n✅ 添加了 {prescription_count} 个方剂，{contains_count} 个 CONTAINS 关系")
    
    def verify_graph(self):
        """验证图谱统计信息"""
        print("\n" + "="*70)
        print("图谱统计信息")
        print("="*70)
        
        with self.driver.session(database=self.database) as session:
            # 节点统计
            node_stats = session.run("""
                MATCH (n)
                RETURN labels(n)[0] AS label, count(*) AS count
                ORDER BY count DESC
            """)
            
            print("\n节点统计:")
            for record in node_stats:
                print(f"  • {record['label']}: {record['count']:,} 个")
            
            # 关系统计
            rel_stats = session.run("""
                MATCH ()-[r]->()
                RETURN type(r) AS type, count(*) AS count
                ORDER BY count DESC
            """)
            
            print("\n关系统计:")
            for record in rel_stats:
                print(f"  • {record['type']}: {record['count']:,} 个")


def main():
    """主函数"""
    builder = RelationshipBuilder()
    
    try:
        # 1. 建立TREATS关系
        builder.build_treats_relationships()
        
        # 2. 添加配伍关系
        builder.add_herb_compatibility_examples()
        
        # 3. 添加示例方剂
        builder.add_prescription_examples()
        
        # 4. 验证图谱
        builder.verify_graph()
        
        print("\n✅ 关系构建完成！")
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        builder.close()


if __name__ == "__main__":
    main()
