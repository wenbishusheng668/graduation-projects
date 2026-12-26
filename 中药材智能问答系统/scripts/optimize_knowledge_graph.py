"""
知识图谱优化脚本
1. 清理异常数据
2. 补充缺失属性
3. 增强关系网络
"""
import sys
from pathlib import Path
import re
from neo4j import GraphDatabase
from tqdm import tqdm

sys.path.append(str(Path(__file__).parent.parent))
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE


def clean_abnormal_data():
    """清理异常数据"""
    print("\n" + "="*80)
    print("【优化1】清理异常数据")
    print("="*80)
    
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    with driver.session(database=NEO4J_DATABASE) as session:
        # 清理药味中的"】"字符
        print("\n清理药味字段中的异常字符...")
        result = session.run("""
            MATCH (h:Herb)
            WHERE h.flavor CONTAINS '】'
            RETURN count(h) AS count
        """)
        
        abnormal_count = result.single()['count']
        print(f"发现 {abnormal_count} 个药材药味包含异常字符")
        
        if abnormal_count > 0:
            session.run("""
                MATCH (h:Herb)
                WHERE h.flavor CONTAINS '】'
                SET h.flavor = replace(h.flavor, '】', '')
            """)
            print("✓ 已清理药味字段")
        
        # 清理空字符串
        print("\n清理空字符串属性...")
        session.run("""
            MATCH (h:Herb)
            WHERE h.nature = ''
            REMOVE h.nature
        """)
        
        session.run("""
            MATCH (h:Herb)
            WHERE h.flavor = ''
            REMOVE h.flavor
        """)
        
        print("✓ 已清理空字符串")
    
    driver.close()
    print("\n✅ 数据清理完成")


def enhance_treats_relationships():
    """增强治疗关系 - 从主治文本中提取更多症状"""
    print("\n" + "="*80)
    print("【优化2】增强症状-药材治疗关系")
    print("="*80)
    
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    # 扩展症状词库
    symptom_keywords = [
        # 基础症状
        '气虚', '血虚', '阴虚', '阳虚', '气血两虚',
        '脾虚', '肾虚', '肺虚', '心虚', '肝虚', '胃虚',
        
        # 热证
        '发热', '高热', '潮热', '实热', '虚热', '湿热',
        
        # 寒证
        '恶寒', '畏寒', '寒战',
        
        # 疼痛
        '头痛', '头晕', '眩晕', '胸痛', '胁痛', '胃痛',
        '腹痛', '腰痛', '关节痛', '痛经',
        
        # 呼吸
        '咳嗽', '气喘', '喘息', '胸闷', '气短',
        '鼻塞', '咽喉肿痛',
        
        # 消化
        '食欲不振', '恶心', '呕吐', '腹泻', '便秘',
        '腹胀', '消化不良',
        
        # 精神神经
        '失眠', '多梦', '健忘', '心悸', '烦躁',
        '神疲乏力', '倦怠',
        
        # 汗证
        '自汗', '盗汗',
        
        # 其他
        '水肿', '出血', '麻木', '抽搐'
    ]
    
    with driver.session(database=NEO4J_DATABASE) as session:
        # 确保所有症状节点存在
        print("\n创建症状节点...")
        for symptom in symptom_keywords:
            session.run("""
                MERGE (s:Symptom {name: $symptom})
            """, symptom=symptom)
        
        print(f"✓ 已创建/更新 {len(symptom_keywords)} 个症状节点")
        
        # 从主治文本中建立治疗关系
        print("\n建立治疗关系...")
        
        result = session.run("""
            MATCH (h:Herb)
            WHERE h.indications IS NOT NULL AND h.indications <> ''
            RETURN h.name AS name, h.indications AS indications
        """)
        
        herbs = [(r['name'], r['indications']) for r in result]
        print(f"处理 {len(herbs)} 个有主治信息的药材")
        
        relationship_count = 0
        
        for herb_name, indications in tqdm(herbs, desc="建立关系"):
            for symptom in symptom_keywords:
                if symptom in indications:
                    session.run("""
                        MATCH (h:Herb {name: $herb}), (s:Symptom {name: $symptom})
                        MERGE (h)-[:TREATS]->(s)
                    """, herb=herb_name, symptom=symptom)
                    relationship_count += 1
        
        print(f"\n✓ 新建 {relationship_count} 个 TREATS 关系")
    
    driver.close()
    print("\n✅ 治疗关系增强完成")


def add_common_prescriptions():
    """添加常用方剂"""
    print("\n" + "="*80)
    print("【优化3】添加常用方剂")
    print("="*80)
    
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    # 经典方剂列表
    prescriptions = [
        {
            'name': '四君子汤',
            'herbs': ['人参', '白术', '茯苓', '甘草'],
            'indications': '脾胃气虚，面色萎白，语声低微，四肢无力',
            'source': '太平惠民和剂局方'
        },
        {
            'name': '六味地黄丸',
            'herbs': ['熟地', '山茱萸', '山药', '泽泻', '牡丹皮', '茯苓'],
            'indications': '肾阴虚，腰膝酸软，头晕目眩，耳鸣耳聋',
            'source': '小儿药证直诀'
        },
        {
            'name': '补中益气汤',
            'herbs': ['黄芪', '人参', '白术', '甘草', '当归', '陈皮', '升麻', '柴胡'],
            'indications': '中气下陷，体倦乏力，食少便溏',
            'source': '脾胃论'
        },
        {
            'name': '归脾汤',
            'herbs': ['人参', '黄芪', '白术', '茯苓', '酸枣仁', '龙眼肉', '木香', '甘草', '当归', '远志'],
            'indications': '心脾两虚，心悸怔忡，失眠健忘',
            'source': '济生方'
        },
        {
            'name': '桂枝汤',
            'herbs': ['桂枝', '芍药', '甘草', '生姜', '大枣'],
            'indications': '外感风寒，头痛发热，汗出恶风',
            'source': '伤寒论'
        },
        {
            'name': '麻黄汤',
            'herbs': ['麻黄', '桂枝', '杏仁', '甘草'],
            'indications': '外感风寒表实证，恶寒发热，无汗而喘',
            'source': '伤寒论'
        },
        {
            'name': '小柴胡汤',
            'herbs': ['柴胡', '黄芩', '人参', '半夏', '甘草', '生姜', '大枣'],
            'indications': '少阳证，往来寒热，胸胁苦满',
            'source': '伤寒论'
        },
        {
            'name': '银翘散',
            'herbs': ['金银花', '连翘', '桔梗', '薄荷', '竹叶', '甘草', '荆芥', '淡豆豉', '牛蒡子'],
            'indications': '风热感冒，发热头痛，咳嗽口干',
            'source': '温病条辨'
        }
    ]
    
    with driver.session(database=NEO4J_DATABASE) as session:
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
                result = session.run("""
                    MATCH (p:Prescription {name: $presc_name})
                    OPTIONAL MATCH (h:Herb {name: $herb_name})
                    RETURN h IS NOT NULL AS exists
                """, presc_name=presc['name'], herb_name=herb_name)
                
                if result.single()['exists']:
                    session.run("""
                        MATCH (p:Prescription {name: $presc_name}), (h:Herb {name: $herb_name})
                        MERGE (p)-[:CONTAINS]->(h)
                    """, presc_name=presc['name'], herb_name=herb_name)
                    contains_count += 1
        
        print(f"\n✓ 添加了 {prescription_count} 个方剂")
        print(f"✓ 建立了 {contains_count} 个 CONTAINS 关系")
    
    driver.close()
    print("\n✅ 方剂添加完成")


def verify_optimization():
    """验证优化效果"""
    print("\n" + "="*80)
    print("【验证】优化效果检查")
    print("="*80)
    
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    with driver.session(database=NEO4J_DATABASE) as session:
        # 节点统计
        print("\n📊 节点统计:")
        result = session.run("""
            MATCH (n)
            RETURN labels(n)[0] AS label, count(n) AS count
            ORDER BY count DESC
        """)
        
        for record in result:
            print(f"  • {record['label']}: {record['count']:,}")
        
        # 关系统计
        print("\n🔗 关系统计:")
        result = session.run("""
            MATCH ()-[r]->()
            RETURN type(r) AS type, count(r) AS count
            ORDER BY count DESC
        """)
        
        total_relations = 0
        for record in result:
            print(f"  • {record['type']}: {record['count']:,}")
            total_relations += record['count']
        
        print(f"\n  总计: {total_relations:,} 条关系")
        
        # 孤立节点比例
        result = session.run("""
            MATCH (h:Herb)
            OPTIONAL MATCH (h)--()
            WITH h, count(*) AS degree
            RETURN 
                count(h) AS total,
                sum(CASE WHEN degree = 0 THEN 1 ELSE 0 END) AS isolated
        """)
        
        r = result.single()
        isolated_pct = r['isolated'] / r['total'] * 100
        print(f"\n  孤立节点: {r['isolated']:,} ({isolated_pct:.1f}%)")
        
        # 平均度数
        avg_degree = total_relations / r['total'] * 2  # 双向关系
        print(f"  平均度数: {avg_degree:.2f}")
    
    driver.close()


def main():
    """主函数"""
    print("\n" + "="*80)
    print(" "*30 + "开始优化知识图谱")
    print("="*80)
    
    try:
        # 1. 清理异常数据
        clean_abnormal_data()
        
        # 2. 增强治疗关系
        enhance_treats_relationships()
        
        # 3. 添加方剂
        add_common_prescriptions()
        
        # 4. 验证效果
        verify_optimization()
        
        print("\n" + "="*80)
        print(" "*30 + "✅ 优化完成！")
        print("="*80)
        
    except Exception as e:
        print(f"\n❌ 优化失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
