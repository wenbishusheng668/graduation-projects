"""
Neo4j数据库连接测试
"""
from neo4j import GraphDatabase
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE


class Neo4jConnection:
    """Neo4j数据库连接管理器"""
    
    def __init__(self, uri, user, password, database="neo4j"):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.database = database
    
    def close(self):
        """关闭数据库连接"""
        if self.driver:
            self.driver.close()
    
    def test_connection(self):
        """测试数据库连接"""
        try:
            with self.driver.session(database=self.database) as session:
                result = session.run("RETURN 1 AS test")
                record = result.single()
                if record and record["test"] == 1:
                    print("✅ Neo4j连接成功！")
                    
                    # 获取数据库版本信息
                    version_result = session.run("CALL dbms.components() YIELD name, versions RETURN name, versions LIMIT 1")
                    version_record = version_result.single()
                    if version_record:
                        print(f"📊 数据库: {version_record['name']}")
                        print(f"📊 版本: {version_record['versions'][0]}")
                    
                    # 获取当前节点和关系统计
                    stats = session.run("""
                        OPTIONAL MATCH (n)
                        WITH count(n) AS nodes
                        OPTIONAL MATCH ()-[r]->()
                        RETURN coalesce(nodes, 0) AS nodes, coalesce(count(r), 0) AS relationships
                    """)
                    stats_record = stats.single()
                    if stats_record:
                        print(f"📊 当前节点数: {stats_record['nodes']}")
                        print(f"📊 当前关系数: {stats_record['relationships']}")
                    
                    return True
                else:
                    print("❌ 连接测试失败")
                    return False
        except Exception as e:
            print(f"❌ 连接失败: {str(e)}")
            return False
    
    def clear_database(self):
        """清空数据库（谨慎使用）"""
        try:
            with self.driver.session(database=self.database) as session:
                session.run("MATCH (n) DETACH DELETE n")
                print("✅ 数据库已清空")
                return True
        except Exception as e:
            print(f"❌ 清空失败: {str(e)}")
            return False


def main():
    """主函数"""
    print("="*50)
    print("Neo4j数据库连接测试")
    print("="*50)
    print(f"连接URI: {NEO4J_URI}")
    print(f"数据库: {NEO4J_DATABASE}")
    print("-"*50)
    
    # 创建连接
    conn = Neo4jConnection(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE)
    
    # 测试连接
    success = conn.test_connection()
    
    # 关闭连接
    conn.close()
    
    print("="*50)
    if success:
        print("🎉 环境配置完成！可以开始构建知识图谱了！")
    else:
        print("⚠️ 请检查Neo4j是否启动以及配置是否正确")
    print("="*50)


if __name__ == "__main__":
    main()
