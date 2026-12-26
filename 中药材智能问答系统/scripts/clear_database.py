"""
清空Neo4j数据库
删除所有节点和关系
"""
import sys
from pathlib import Path
from neo4j import GraphDatabase

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE


def clear_database():
    """清空数据库"""
    print("\n" + "="*70)
    print("⚠️  警告：即将清空Neo4j数据库")
    print("="*70)
    print("\n此操作将删除：")
    print("  • 所有节点（Herb, Symptom, Prescription, Category等）")
    print("  • 所有关系（TREATS, CONTAINS, SIMILAR_TO等）")
    print("  • 所有约束和索引")
    print("\n数据将无法恢复！")
    
    confirm = input("\n确认清空数据库？(输入 YES 继续): ")
    
    if confirm != "YES":
        print("\n❌ 操作已取消")
        return
    
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    try:
        with driver.session(database=NEO4J_DATABASE) as session:
            print("\n🗑️  正在删除所有节点和关系...")
            
            # 删除所有关系
            result = session.run("MATCH ()-[r]->() DELETE r")
            print(f"   ✓ 已删除所有关系")
            
            # 删除所有节点
            result = session.run("MATCH (n) DELETE n")
            print(f"   ✓ 已删除所有节点")
            
            # 删除所有约束
            try:
                constraints = session.run("SHOW CONSTRAINTS")
                for constraint in constraints:
                    constraint_name = constraint['name']
                    session.run(f"DROP CONSTRAINT {constraint_name}")
                    print(f"   ✓ 已删除约束: {constraint_name}")
            except Exception as e:
                print(f"   ⚠️  删除约束时出错: {e}")
            
            # 删除所有索引
            try:
                indexes = session.run("SHOW INDEXES")
                for index in indexes:
                    index_name = index['name']
                    if not index_name.startswith('index_'):  # 保留系统索引
                        session.run(f"DROP INDEX {index_name}")
                        print(f"   ✓ 已删除索引: {index_name}")
            except Exception as e:
                print(f"   ⚠️  删除索引时出错: {e}")
            
            print("\n✅ 数据库已清空！")
            
            # 验证
            result = session.run("MATCH (n) RETURN count(n) AS count")
            count = result.single()['count']
            print(f"\n📊 验证: 当前节点数 = {count}")
            
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        driver.close()


if __name__ == "__main__":
    clear_database()
