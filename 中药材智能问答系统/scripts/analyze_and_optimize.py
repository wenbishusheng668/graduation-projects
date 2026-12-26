"""
知识图谱数据质量分析与优化
"""
from neo4j import GraphDatabase
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE


def analyze_graph_quality():
    """分析图谱数据质量"""
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    print("\n" + "="*80)
    print(" "*25 + "知识图谱数据质量分析")
    print("="*80)
    
    with driver.session(database=NEO4J_DATABASE) as session:
        # 1. 节点属性完整性
        print("\n【1】节点属性完整性检查")
        print("-"*80)
        
        result = session.run("""
            MATCH (h:Herb)
            RETURN 
                count(h) AS total,
                count(h.nature) AS has_nature,
                count(h.flavor) AS has_flavor,
                count(h.meridian) AS has_meridian,
                count(h.efficacy) AS has_efficacy,
                count(h.indications) AS has_indications,
                count(h.toxicity) AS has_toxicity
        """)
        
        r = result.single()
        total = r['total']
        
        print(f"药材节点总数: {total:,}")
        print(f"\n属性完整率:")
        print(f"  • 药性 (nature):     {r['has_nature']:,} ({r['has_nature']/total*100:.1f}%)")
        print(f"  • 药味 (flavor):     {r['has_flavor']:,} ({r['has_flavor']/total*100:.1f}%)")
        print(f"  • 归经 (meridian):   {r['has_meridian']:,} ({r['has_meridian']/total*100:.1f}%)")
        print(f"  • 功效 (efficacy):   {r['has_efficacy']:,} ({r['has_efficacy']/total*100:.1f}%)")
        print(f"  • 主治 (indications): {r['has_indications']:,} ({r['has_indications']/total*100:.1f}%)")
        print(f"  • 毒性 (toxicity):   {r['has_toxicity']:,} ({r['has_toxicity']/total*100:.1f}%)")
        
        # 2. 关系密度分析
        print("\n【2】关系密度分析")
        print("-"*80)
        
        result = session.run("""
            MATCH (h:Herb)
            OPTIONAL MATCH (h)-[r]->()
            RETURN 
                count(h) AS total_herbs,
                count(r) AS total_relations,
                avg(size([(h)--() | 1])) AS avg_degree
        """)
        
        r = result.single()
        print(f"药材节点数: {r['total_herbs']:,}")
        print(f"总关系数: {r['total_relations']:,}")
        print(f"平均度数: {r['avg_degree']:.2f}")
        print(f"\n关系类型分布:")
        
        result = session.run("""
            MATCH ()-[r]->()
            RETURN type(r) AS type, count(r) AS count
            ORDER BY count DESC
        """)
        
        for record in result:
            percentage = record['count'] / r['total_relations'] * 100 if r['total_relations'] > 0 else 0
            print(f"  • {record['type']}: {record['count']:,} ({percentage:.1f}%)")
        
        # 3. 孤立节点检测
        print("\n【3】孤立节点检测")
        print("-"*80)
        
        result = session.run("""
            MATCH (h:Herb)
            WHERE NOT (h)--()
            RETURN count(h) AS isolated_count
        """)
        
        isolated = result.single()['isolated_count']
        print(f"孤立药材节点: {isolated:,} ({isolated/total*100:.1f}%)")
        
        # 4. 症状覆盖度
        print("\n【4】症状-药材覆盖度")
        print("-"*80)
        
        result = session.run("""
            MATCH (s:Symptom)
            OPTIONAL MATCH (s)<-[:TREATS]-(h:Herb)
            RETURN 
                count(s) AS total_symptoms,
                count(h) AS covered_symptoms
        """)
        
        r = result.single()
        print(f"症状总数: {r['total_symptoms']}")
        print(f"有治疗药材的症状: {r['covered_symptoms']}")
        print(f"覆盖率: {r['covered_symptoms']/r['total_symptoms']*100:.1f}%")
        
        # 5. 常见药性和药味分布
        print("\n【5】药性分布")
        print("-"*80)
        
        result = session.run("""
            MATCH (h:Herb)
            WHERE h.nature IS NOT NULL AND h.nature <> ''
            RETURN h.nature AS nature, count(h) AS count
            ORDER BY count DESC
        """)
        
        for record in result:
            bar = '█' * int(record['count'] / total * 100)
            print(f"  {record['nature']:4s}: {record['count']:4d} {bar}")
        
        print("\n【6】Top 10 药味分布")
        print("-"*80)
        
        result = session.run("""
            MATCH (h:Herb)
            WHERE h.flavor IS NOT NULL AND h.flavor <> ''
            UNWIND split(h.flavor, ',') AS single_flavor
            RETURN trim(single_flavor) AS flavor, count(*) AS count
            ORDER BY count DESC
            LIMIT 10
        """)
        
        for record in result:
            bar = '█' * int(record['count'] / total * 100)
            print(f"  {record['flavor']:6s}: {record['count']:4d} {bar}")
        
        # 7. 数据质量问题
        print("\n【7】数据质量问题")
        print("-"*80)
        
        # 空值检查
        result = session.run("""
            MATCH (h:Herb)
            WHERE h.nature IS NULL OR h.flavor IS NULL OR h.meridian IS NULL
            RETURN count(h) AS incomplete_count
        """)
        
        incomplete = result.single()['incomplete_count']
        print(f"属性不完整的药材: {incomplete:,} ({incomplete/total*100:.1f}%)")
        
        # 短名称检查（可能是抽取错误）
        result = session.run("""
            MATCH (h:Herb)
            WHERE length(h.name) <= 1
            RETURN count(h) AS short_name_count
        """)
        
        short_names = result.single()['short_name_count']
        print(f"名称过短的药材（<=1字符）: {short_names:,}")
        
        # 8. 优化建议
        print("\n【8】优化建议")
        print("-"*80)
        
        if incomplete > total * 0.3:
            print("  ⚠️  超过30%的药材属性不完整，建议补充数据")
        
        if isolated > total * 0.5:
            print("  ⚠️  超过50%的药材是孤立节点，建议增加关系")
        
        if r['avg_degree'] < 0.1:
            print("  ⚠️  关系密度较低，建议增强关系网络")
        
        if short_names > 100:
            print(f"  ⚠️  发现{short_names}个名称异常的节点，建议清理")
        
        print("  ✓ 建议添加更多方剂数据")
        print("  ✓ 建议扩展症状-药材治疗关系")
        print("  ✓ 建议增加药材配伍关系")
    
    driver.close()
    
    print("\n" + "="*80)


if __name__ == "__main__":
    analyze_graph_quality()
