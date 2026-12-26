"""
完整重建知识图谱
包括：
1. 清空数据库
2. 重新初始化Schema
3. 优化药材抽取
4. 导入数据
5. 建立关系
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))

from scripts.clear_database import clear_database
from scripts.init_neo4j import init_neo4j_schema
from src.knowledge_extractor import KnowledgeExtractor
from src.graph_builder import GraphBuilder
from scripts.build_relationships import RelationshipBuilder
from scripts.enhance_knowledge_graph import KnowledgeGraphEnhancer


def rebuild_complete_graph():
    """完整重建知识图谱"""
    
    print("\n" + "="*80)
    print(" "*25 + "开始重建知识图谱")
    print("="*80)
    
    # 步骤1: 清空数据库
    print("\n【步骤 1/6】清空现有数据库")
    print("-"*80)
    clear_database()
    
    # 步骤2: 初始化Schema
    print("\n【步骤 2/6】初始化数据库Schema")
    print("-"*80)
    init_neo4j_schema()
    
    # 步骤3: 抽取药材知识
    print("\n【步骤 3/6】从古籍中抽取药材知识")
    print("-"*80)
    extractor = KnowledgeExtractor()
    herbs_df = extractor.extract_all_herbs(limit_files=100)  # 先测试100个文件
    
    if herbs_df.empty:
        print("❌ 未抽取到药材数据，中止重建")
        return
    
    print(f"\n✅ 成功抽取 {len(herbs_df)} 条药材记录")
    
    # 步骤4: 导入Neo4j
    print("\n【步骤 4/6】导入数据到Neo4j")
    print("-"*80)
    builder = GraphBuilder()
    builder.import_herbs_simple(herbs_df)
    builder.close()
    
    # 步骤5: 建立基础关系
    print("\n【步骤 5/6】建立症状-药材治疗关系")
    print("-"*80)
    rel_builder = RelationshipBuilder()
    rel_builder.build_treats_relationships()
    rel_builder.add_prescription_examples()
    rel_builder.close()
    
    # 步骤6: 增强知识图谱
    print("\n【步骤 6/6】增强知识图谱（症状库、配伍、禁忌）")
    print("-"*80)
    enhancer = KnowledgeGraphEnhancer()
    enhancer.expand_symptom_library()
    enhancer.add_more_compatibility_relations()
    enhancer.add_contraindication_relations()
    enhancer.verify_enhanced_graph()
    enhancer.close()
    
    print("\n" + "="*80)
    print(" "*25 + "✅ 知识图谱重建完成！")
    print("="*80)


if __name__ == "__main__":
    try:
        rebuild_complete_graph()
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断操作")
    except Exception as e:
        print(f"\n\n❌ 重建失败: {e}")
        import traceback
        traceback.print_exc()
