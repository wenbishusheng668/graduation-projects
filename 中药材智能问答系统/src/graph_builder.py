"""
知识图谱构建器
将抽取的知识批量导入Neo4j
"""
import sys
from pathlib import Path
import pandas as pd
from neo4j import GraphDatabase
from tqdm import tqdm

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE, DATA_DIR


class GraphBuilder:
    """图谱构建器"""
    
    def __init__(self, uri, user, password, database="neo4j"):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.database = database
    
    def close(self):
        """关闭连接"""
        if self.driver:
            self.driver.close()
    
    def import_herbs_batch(self, herbs_df, batch_size=100):
        """批量导入药材
        
        Args:
            herbs_df: 药材DataFrame
            batch_size: 批次大小
        """
        print(f"\n开始导入药材数据（共{len(herbs_df)}条）...")
        
        success_count = 0
        error_count = 0
        
        # 分批导入
        for i in tqdm(range(0, len(herbs_df), batch_size), desc="导入进度"):
            batch = herbs_df.iloc[i:i+batch_size]
            
            # 构建批量插入Cypher
            cypher = """
            UNWIND $batch AS herb
            MERGE (h:Herb {name: herb.name})
            SET h.nature = herb.nature,
                h.flavor = herb.flavor,
                h.meridian = herb.meridian,
                h.efficacy = herb.efficacy,
                h.indications = herb.indications,
                h.toxicity = herb.toxicity,
                h.source_book = herb.source_book
            """
            
            try:
                # 准备数据
                batch_data = []
                for _, row in batch.iterrows():
                    herb_data = {
                        'name': str(row['name']),
                        'nature': str(row.get('nature', '')) if pd.notna(row.get('nature')) else None,
                        'flavor': str(row.get('flavor', '')) if pd.notna(row.get('flavor')) else None,
                        'meridian': str(row.get('meridian', '')) if pd.notna(row.get('meridian')) else None,
                        'efficacy': str(row.get('efficacy', '')) if pd.notna(row.get('efficacy')) else None,
                        'indications': str(row.get('indications', '')) if pd.notna(row.get('indications')) else None,
                        'toxicity': str(row.get('toxicity', '无毒')) if pd.notna(row.get('toxicity')) else '无毒',
                        'source_book': str(row.get('source_book', '')) if pd.notna(row.get('source_book')) else None
                    }
                    batch_data.append(herb_data)
                
                with self.driver.session(database=self.database) as session:
                    session.run(cypher, batch=batch_data)
                    success_count += len(batch_data)
                    
            except Exception as e:
                error_count += len(batch)
                print(f"\n✗ 批次 {i//batch_size + 1} 导入失败: {str(e)[:100]}")
        
        print(f"\n✅ 药材导入完成: 成功 {success_count}, 失败 {error_count}")
        return success_count, error_count
    
    def import_herbs_simple(self, herbs_df):
        """简化版批量导入药材（推荐）"""
        print(f"\n开始导入药材数据（共{len(herbs_df)}条）...")
        
        success_count = 0
        error_count = 0
        
        with self.driver.session(database=self.database) as session:
            for idx, row in tqdm(herbs_df.iterrows(), total=len(herbs_df), desc="导入进度"):
                try:
                    # 清理数据
                    name = str(row['name']).strip()
                    if not name or len(name) > 50:  # 跳过无效数据
                        continue
                    
                    cypher = """
                    MERGE (h:Herb {name: $name})
                    SET h.nature = $nature,
                        h.flavor = $flavor,
                        h.meridian = $meridian,
                        h.efficacy = $efficacy,
                        h.indications = $indications,
                        h.toxicity = $toxicity
                    """
                    
                    session.run(cypher,
                        name=name,
                        nature=str(row.get('nature', '')) if pd.notna(row.get('nature')) else None,
                        flavor=str(row.get('flavor', '')) if pd.notna(row.get('flavor')) else None,
                        meridian=str(row.get('meridian', '')) if pd.notna(row.get('meridian')) else None,
                        efficacy=str(row.get('efficacy', '')) if pd.notna(row.get('efficacy')) else None,
                        indications=str(row.get('indications', '')) if pd.notna(row.get('indications')) else None,
                        toxicity=str(row.get('toxicity', '无毒')) if pd.notna(row.get('toxicity')) else '无毒'
                    )
                    success_count += 1
                    
                except Exception as e:
                    error_count += 1
                    if error_count <= 5:  # 只显示前5个错误
                        print(f"\n✗ 导入失败 {name}: {str(e)[:100]}")
        
        print(f"\n✅ 药材导入完成: 成功 {success_count}, 失败 {error_count}")
        return success_count, error_count
    
    def verify_import(self):
        """验证导入结果"""
        print("\n验证导入结果:")
        print("="*60)
        
        with self.driver.session(database=self.database) as session:
            # 统计各节点数量
            result = session.run("""
                MATCH (n)
                RETURN labels(n)[0] AS label, count(n) AS count
                ORDER BY count DESC
            """)
            
            print("\n节点统计:")
            for record in result:
                print(f"  {record['label']}: {record['count']}")
            
            # 统计关系统计
            result = session.run("""
                MATCH ()-[r]->()
                RETURN type(r) AS rel_type, count(r) AS count
                ORDER BY count DESC
            """)
            
            print("\n关系统计:")
            for record in result:
                print(f"  {record['rel_type']}: {record['count']}")
            
            # 查询示例
            result = session.run("""
                MATCH (h:Herb)
                WHERE h.nature IS NOT NULL
                RETURN h.name, h.nature, h.flavor
                LIMIT 5
            """)
            
            print("\n示例药材:")
            for record in result:
                print(f"  {record['h.name']}: 性{record['h.nature']}, 味{record['h.flavor']}")
        
        print("="*60)
    
    def build_from_csv(self, csv_path):
        """从CSV文件构建图谱"""
        print(f"\n从CSV文件加载数据: {csv_path}")
        
        # 读取CSV
        df = pd.read_csv(csv_path, encoding='utf-8-sig')
        print(f"加载了 {len(df)} 条记录")
        
        # 导入药材
        success, error = self.import_herbs_simple(df)
        
        # 验证
        self.verify_import()
        
        return success, error


def main():
    """主函数"""
    builder = GraphBuilder(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE)
    
    try:
        # 从CSV导入药材
        csv_path = './data/extracted_herbs.csv'
        builder.build_from_csv(csv_path)
        
    except Exception as e:
        print(f"\n❌ 构建失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        builder.close()


if __name__ == "__main__":
    main()
