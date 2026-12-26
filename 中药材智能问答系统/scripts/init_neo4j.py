"""
Neo4j图谱初始化脚本
执行Schema创建和示例数据导入
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))

from neo4j import GraphDatabase
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE


class GraphInitializer:
    """图谱初始化器"""
    
    def __init__(self, uri, user, password, database="neo4j"):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.database = database
    
    def close(self):
        """关闭连接"""
        if self.driver:
            self.driver.close()
    
    def execute_cypher_file(self, file_path):
        """执行Cypher文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            cypher_content = f.read()
        
        # 分割多个Cypher语句
        statements = [stmt.strip() for stmt in cypher_content.split(';') if stmt.strip() and not stmt.strip().startswith('//')]
        
        success_count = 0
        error_count = 0
        
        with self.driver.session(database=self.database) as session:
            for i, statement in enumerate(statements, 1):
                try:
                    # 跳过注释行
                    if statement.startswith('//'):
                        continue
                    
                    result = session.run(statement)
                    summary = result.consume()
                    success_count += 1
                    print(f"✓ 执行成功 ({success_count}): {statement[:60]}...")
                except Exception as e:
                    error_count += 1
                    print(f"✗ 执行失败: {statement[:60]}...")
                    print(f"  错误: {str(e)[:100]}")
        
        print(f"\n执行完成: 成功 {success_count}, 失败 {error_count}")
        return success_count, error_count
    
    def create_constraints_and_indexes(self):
        """创建约束和索引"""
        print("\n" + "="*60)
        print("创建约束和索引")
        print("="*60)
        
        constraints = [
            "CREATE CONSTRAINT herb_name_unique IF NOT EXISTS FOR (h:Herb) REQUIRE h.name IS UNIQUE",
            "CREATE CONSTRAINT prescription_name_unique IF NOT EXISTS FOR (p:Prescription) REQUIRE p.name IS UNIQUE",
            "CREATE CONSTRAINT book_title_unique IF NOT EXISTS FOR (b:Book) REQUIRE b.title IS UNIQUE",
            "CREATE CONSTRAINT author_name_unique IF NOT EXISTS FOR (a:Author) REQUIRE a.name IS UNIQUE",
            "CREATE CONSTRAINT symptom_name_unique IF NOT EXISTS FOR (s:Symptom) REQUIRE s.name IS UNIQUE",
            "CREATE CONSTRAINT category_name_unique IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE"
        ]
        
        indexes = [
            "CREATE INDEX herb_nature_index IF NOT EXISTS FOR (h:Herb) ON (h.nature)",
            "CREATE INDEX herb_flavor_index IF NOT EXISTS FOR (h:Herb) ON (h.flavor)",
            "CREATE INDEX herb_meridian_index IF NOT EXISTS FOR (h:Herb) ON (h.meridian)",
            "CREATE INDEX prescription_category_index IF NOT EXISTS FOR (p:Prescription) ON (p.category)",
            "CREATE INDEX book_category_index IF NOT EXISTS FOR (b:Book) ON (b.category)"
        ]
        
        all_statements = constraints + indexes
        
        success = 0
        with self.driver.session(database=self.database) as session:
            for stmt in all_statements:
                try:
                    session.run(stmt)
                    success += 1
                    print(f"✓ {stmt.split('(')[1].split(':')[0]}")
                except Exception as e:
                    print(f"✗ {str(e)[:80]}")
        
        print(f"\n约束和索引创建完成: {success}/{len(all_statements)}")
    
    def create_categories(self):
        """创建分类节点"""
        print("\n" + "="*60)
        print("创建分类节点")
        print("="*60)
        
        categories = [
            ('医经类', 1),
            ('基础理论', 1),
            ('伤寒金匮', 1),
            ('诊法类', 1),
            ('针灸推拿', 1),
            ('本草', 1),
            ('方书', 1),
            ('临证各科', 1),
            ('养生', 1),
            ('医案医话医论', 1),
            ('医史', 1),
            ('综合性著作', 1)
        ]
        
        success = 0
        with self.driver.session(database=self.database) as session:
            for cat_name, level in categories:
                try:
                    session.run(
                        "CREATE (c:Category {name: $name, level: $level})",
                        name=cat_name,
                        level=level
                    )
                    success += 1
                    print(f"✓ {cat_name}")
                except Exception as e:
                    print(f"✗ {cat_name}: {str(e)[:50]}")
        
        print(f"\n分类节点创建完成: {success}/{len(categories)}")
    
    def create_sample_data(self):
        """创建示例数据"""
        print("\n" + "="*60)
        print("创建示例数据")
        print("="*60)
        
        with self.driver.session(database=self.database) as session:
            # 创建示例药材
            herbs = [
                {
                    'name': '人参', 'nature': '微温', 'flavor': '甘、微苦',
                    'meridian': '脾、肺、心',
                    'efficacy': '大补元气，复脉固脱，补脾益肺，生津养血，安神益智',
                    'indications': '体虚欲脱，肢冷脉微，脾虚食少，肺虚喘咳',
                    'toxicity': '无毒'
                },
                {
                    'name': '黄芪', 'nature': '微温', 'flavor': '甘',
                    'meridian': '肺、脾',
                    'efficacy': '补气升阳，固表止汗，利水消肿，生津养血',
                    'indications': '气虚乏力，食少便溏，中气下陷，久泻脱肛',
                    'toxicity': '无毒'
                },
                {
                    'name': '当归', 'nature': '温', 'flavor': '甘、辛',
                    'meridian': '肝、心、脾',
                    'efficacy': '补血活血，调经止痛，润肠通便',
                    'indications': '血虚萎黄，眩晕心悸，月经不调，经闭痛经',
                    'toxicity': '无毒'
                }
            ]
            
            for herb in herbs:
                try:
                    session.run(
                        """
                        MERGE (h:Herb {name: $name})
                        SET h += $props
                        """,
                        name=herb['name'],
                        props=herb
                    )
                    print(f"✓ 药材: {herb['name']}")
                except Exception as e:
                    print(f"✗ {herb['name']}: {str(e)[:50]}")
            
            # 创建示例症状
            symptoms = ['气虚', '脾虚', '血虚', '肾虚', '失眠', '头晕', '腰痛']
            for symptom in symptoms:
                try:
                    session.run(
                        "MERGE (s:Symptom {name: $name})",
                        name=symptom
                    )
                    print(f"✓ 症状: {symptom}")
                except Exception as e:
                    print(f"✗ {symptom}: {str(e)[:50]}")
            
            # 创建治疗关系
            try:
                session.run(
                    """
                    MATCH (h:Herb {name: '人参'}), (s:Symptom {name: '气虚'})
                    MERGE (h)-[:TREATS {efficacy: '大补元气'}]->(s)
                    """
                )
                print("✓ 关系: 人参 TREATS 气虚")
                
                session.run(
                    """
                    MATCH (h:Herb {name: '当归'}), (s:Symptom {name: '血虚'})
                    MERGE (h)-[:TREATS {efficacy: '补血活血'}]->(s)
                    """
                )
                print("✓ 关系: 当归 TREATS 血虚")
            except Exception as e:
                print(f"✗ 创建关系失败: {str(e)[:50]}")
    
    def verify_data(self):
        """验证数据"""
        print("\n" + "="*60)
        print("验证数据")
        print("="*60)
        
        with self.driver.session(database=self.database) as session:
            # 统计节点
            result = session.run("""
                MATCH (n)
                RETURN labels(n)[0] AS label, count(n) AS count
                ORDER BY count DESC
            """)
            
            print("\n节点统计:")
            for record in result:
                print(f"  {record['label']}: {record['count']}")
            
            # 统计关系
            result = session.run("""
                MATCH ()-[r]->()
                RETURN type(r) AS rel_type, count(r) AS count
                ORDER BY count DESC
            """)
            
            print("\n关系统计:")
            for record in result:
                print(f"  {record['rel_type']}: {record['count']}")
    
    def initialize(self):
        """完整初始化流程"""
        print("="*60)
        print("中药材知识图谱初始化")
        print("="*60)
        
        self.create_constraints_and_indexes()
        self.create_categories()
        self.create_sample_data()
        self.verify_data()
        
        print("\n" + "="*60)
        print("✅ 初始化完成！")
        print("="*60)


def main():
    """主函数"""
    initializer = GraphInitializer(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE)
    
    try:
        initializer.initialize()
    except Exception as e:
        print(f"\n❌ 初始化失败: {e}")
    finally:
        initializer.close()


if __name__ == "__main__":
    main()
