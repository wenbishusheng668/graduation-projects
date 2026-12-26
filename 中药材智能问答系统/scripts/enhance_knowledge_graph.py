"""
完善知识图谱关系
1. 扩展症状词汇库
2. 增加更多配伍关系
3. 添加十八反十九畏禁忌关系
"""
import sys
from pathlib import Path
from neo4j import GraphDatabase
from tqdm import tqdm

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE


class KnowledgeGraphEnhancer:
    """知识图谱增强器"""
    
    def __init__(self):
        self.driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        self.database = NEO4J_DATABASE
    
    def close(self):
        """关闭数据库连接"""
        if self.driver:
            self.driver.close()
    
    def expand_symptom_library(self):
        """扩展症状词汇库
        
        从中医常见症状中添加更多症状节点
        """
        print("\n" + "="*70)
        print("扩展症状词汇库")
        print("="*70)
        
        # 中医常见症状列表
        symptoms = [
            # 虚证类
            '气虚', '血虚', '阴虚', '阳虚', '气血两虚', '阴阳两虚',
            '脾虚', '肾虚', '肺虚', '心虚', '肝虚', '胃虚',
            
            # 热证类
            '发热', '高热', '低热', '潮热', '骨蒸潮热', '五心烦热',
            '实热', '虚热', '湿热', '痰热', '郁热',
            
            # 寒证类
            '恶寒', '畏寒', '寒战', '四肢厥冷', '腹痛喜温',
            
            # 疼痛类
            '头痛', '头晕', '眩晕', '胸痛', '胁痛', '胃痛',
            '腹痛', '腰痛', '关节痛', '肌肉酸痛', '痛经',
            
            # 呼吸系统
            '咳嗽', '咳痰', '气喘', '喘息', '胸闷', '气短',
            '鼻塞', '流涕', '咽喉肿痛',
            
            # 消化系统
            '食欲不振', '纳呆', '恶心', '呕吐', '腹泻', '泄泻',
            '便秘', '腹胀', '消化不良', '嗳气', '反酸',
            
            # 精神神经系统
            '失眠', '多梦', '健忘', '心悸', '怔忡', '烦躁',
            '焦虑', '抑郁', '神疲乏力', '倦怠',
            
            # 汗证类
            '自汗', '盗汗', '大汗', '冷汗', '头汗',
            
            # 泌尿生殖系统
            '尿频', '尿急', '尿痛', '遗精', '早泄', '阳痿',
            '月经不调', '闭经', '崩漏', '带下',
            
            # 其他
            '水肿', '浮肿', '出血', '咯血', '吐血', '便血',
            '尿血', '皮下出血', '麻木', '抽搐', '痉挛'
        ]
        
        with self.driver.session(database=self.database) as session:
            count = 0
            for symptom in tqdm(symptoms, desc="添加症状"):
                session.run("""
                    MERGE (s:Symptom {name: $symptom})
                """, symptom=symptom)
                count += 1
            
            print(f"\n✅ 共添加/更新 {count} 个症状节点")
            
            # 统计症状总数
            result = session.run("MATCH (s:Symptom) RETURN count(s) AS total")
            total = result.single()['total']
            print(f"📊 当前症状总数: {total}")
    
    def add_more_compatibility_relations(self):
        """添加更多药材配伍关系
        
        基于《本草纲目》、《神农本草经》等权威文献
        """
        print("\n" + "="*70)
        print("添加更多药材配伍关系")
        print("="*70)
        
        # 经典配伍关系（相须、相使）
        compatibility_pairs = [
            # 补气类配伍
            ('人参', '党参', '相须', '补中益气'),
            ('黄芪', '党参', '相须', '益气固表'),
            ('白术', '山药', '相须', '健脾益气'),
            
            # 补血类配伍
            ('当归', '熟地', '相须', '补血滋阴'),
            ('白芍', '当归', '相须', '养血柔肝'),
            ('阿胶', '当归', '相须', '补血止血'),
            
            # 清热类配伍
            ('黄连', '黄芩', '相须', '清热燥湿'),
            ('黄芩', '栀子', '相须', '泻火解毒'),
            ('金银花', '蒲公英', '相须', '清热解毒'),
            ('板蓝根', '大青叶', '相须', '清热解毒凉血'),
            
            # 解表类配伍
            ('荆芥', '防风', '相须', '祛风解表'),
            ('羌活', '独活', '相须', '祛风除湿'),
            
            # 化痰类配伍
            ('半夏', '陈皮', '相使', '燥湿化痰'),
            ('贝母', '瓜蒌', '相须', '清热化痰'),
            ('桔梗', '甘草', '相使', '宣肺利咽'),
            
            # 活血类配伍
            ('桃仁', '红花', '相须', '活血化瘀'),
            ('丹参', '川芎', '相须', '活血行气'),
            ('乳香', '没药', '相须', '活血止痛'),
            
            # 理气类配伍
            ('陈皮', '木香', '相须', '理气健脾'),
            ('香附', '柴胡', '相使', '疏肝理气'),
            
            # 滋阴类配伍
            ('麦冬', '天冬', '相须', '养阴润燥'),
            ('沙参', '麦冬', '相须', '养阴生津'),
            ('石斛', '玉竹', '相须', '滋阴养胃'),
            
            # 温里类配伍
            ('附子', '干姜', '相须', '回阳救逆'),
            ('肉桂', '附子', '相须', '温补肾阳'),
            
            # 安神类配伍
            ('酸枣仁', '柏子仁', '相须', '养心安神'),
            ('远志', '石菖蒲', '相使', '开窍安神'),
            
            # 利水类配伍
            ('茯苓', '猪苓', '相须', '利水渗湿'),
            ('泽泻', '茯苓', '相使', '利水消肿'),
            
            # 止血类配伍
            ('三七', '白及', '相须', '收敛止血'),
            ('仙鹤草', '白茅根', '相须', '凉血止血'),
        ]
        
        with self.driver.session(database=self.database) as session:
            count = 0
            skipped = 0
            
            for herb1, herb2, rel_type, reason in tqdm(compatibility_pairs, desc="添加配伍"):
                # 检查两个药材是否都存在
                check_result = session.run("""
                    MATCH (h1:Herb {name: $herb1}), (h2:Herb {name: $herb2})
                    RETURN h1.name AS h1, h2.name AS h2
                """, herb1=herb1, herb2=herb2)
                
                if check_result.single():
                    if rel_type == '相须':
                        session.run("""
                            MATCH (h1:Herb {name: $herb1}), (h2:Herb {name: $herb2})
                            MERGE (h1)-[r:SIMILAR_TO {type: $type, reason: $reason}]->(h2)
                        """, herb1=herb1, herb2=herb2, type=rel_type, reason=reason)
                    else:
                        session.run("""
                            MATCH (h1:Herb {name: $herb1}), (h2:Herb {name: $herb2})
                            MERGE (h1)-[r:COMBINES_WITH {type: $type, reason: $reason}]->(h2)
                        """, herb1=herb1, herb2=herb2, type=rel_type, reason=reason)
                    
                    count += 1
                else:
                    skipped += 1
            
            print(f"\n✅ 成功添加 {count} 个配伍关系")
            if skipped > 0:
                print(f"⚠️ 跳过 {skipped} 个（药材不存在）")
    
    def add_contraindication_relations(self):
        """添加十八反十九畏禁忌关系
        
        十八反：
        - 甘草反甘遂、大戟、海藻、芫花
        - 乌头反贝母、瓜蒌、半夏、白及、白蔹
        - 藜芦反人参、沙参、丹参、玄参、细辛、芍药
        
        十九畏：
        - 硫黄畏朴硝，水银畏砒霜
        - 狼毒畏密陀僧，巴豆畏牵牛
        - 丁香畏郁金，川乌草乌畏犀角
        - 牙硝畏三棱，官桂畏石脂
        - 人参畏五灵脂，硼砂畏绿豆
        """
        print("\n" + "="*70)
        print("添加十八反十九畏禁忌关系")
        print("="*70)
        
        # 十八反
        eighteen_antagonisms = [
            ('甘草', '甘遂', '十八反', '相反'),
            ('甘草', '大戟', '十八反', '相反'),
            ('甘草', '海藻', '十八反', '相反'),
            ('甘草', '芫花', '十八反', '相反'),
            
            ('乌头', '贝母', '十八反', '相反'),
            ('乌头', '瓜蒌', '十八反', '相反'),
            ('乌头', '半夏', '十八反', '相反'),
            ('乌头', '白及', '十八反', '相反'),
            ('乌头', '白蔹', '十八反', '相反'),
            
            ('藜芦', '人参', '十八反', '相反'),
            ('藜芦', '沙参', '十八反', '相反'),
            ('藜芦', '丹参', '十八反', '相反'),
            ('藜芦', '玄参', '十八反', '相反'),
            ('藜芦', '细辛', '十八反', '相反'),
            ('藜芦', '芍药', '十八反', '相反'),
        ]
        
        # 十九畏
        nineteen_fears = [
            ('硫黄', '朴硝', '十九畏', '相畏'),
            ('水银', '砒霜', '十九畏', '相畏'),
            ('狼毒', '密陀僧', '十九畏', '相畏'),
            ('巴豆', '牵牛', '十九畏', '相畏'),
            ('丁香', '郁金', '十九畏', '相畏'),
            ('川乌', '犀角', '十九畏', '相畏'),
            ('草乌', '犀角', '十九畏', '相畏'),
            ('牙硝', '三棱', '十九畏', '相畏'),
            ('官桂', '石脂', '十九畏', '相畏'),
            ('人参', '五灵脂', '十九畏', '相畏'),
            ('硼砂', '绿豆', '十九畏', '相畏'),
        ]
        
        all_contraindications = eighteen_antagonisms + nineteen_fears
        
        with self.driver.session(database=self.database) as session:
            count = 0
            skipped = 0
            
            for herb1, herb2, contr_type, relation in tqdm(all_contraindications, desc="添加禁忌"):
                # 检查两个药材是否都存在
                check_result = session.run("""
                    MATCH (h1:Herb {name: $herb1}), (h2:Herb {name: $herb2})
                    RETURN h1.name AS h1, h2.name AS h2
                """, herb1=herb1, herb2=herb2)
                
                if check_result.single():
                    # 创建CONTRAINDICATED_WITH关系（双向）
                    session.run("""
                        MATCH (h1:Herb {name: $herb1}), (h2:Herb {name: $herb2})
                        MERGE (h1)-[r:CONTRAINDICATED_WITH {type: $contr_type, reason: $reason}]->(h2)
                        MERGE (h2)-[r2:CONTRAINDICATED_WITH {type: $contr_type, reason: $reason}]->(h1)
                    """, herb1=herb1, herb2=herb2, contr_type=contr_type, reason=relation)
                    
                    count += 1
                else:
                    skipped += 1
                    print(f"  ⚠️ 跳过: {herb1} - {herb2} (药材不存在)")
            
            print(f"\n✅ 成功添加 {count} 组禁忌关系（共{count*2}条边）")
            if skipped > 0:
                print(f"⚠️ 跳过 {skipped} 组（药材不存在）")
    
    def verify_enhanced_graph(self):
        """验证增强后的图谱"""
        print("\n" + "="*70)
        print("增强后图谱统计")
        print("="*70)
        
        with self.driver.session(database=self.database) as session:
            # 节点统计
            print("\n📊 节点统计:")
            node_stats = session.run("""
                MATCH (n)
                RETURN labels(n)[0] AS label, count(*) AS count
                ORDER BY count DESC
            """)
            
            for record in node_stats:
                print(f"  • {record['label']}: {record['count']:,} 个")
            
            # 关系统计
            print("\n🔗 关系统计:")
            rel_stats = session.run("""
                MATCH ()-[r]->()
                RETURN type(r) AS type, count(*) AS count
                ORDER BY count DESC
            """)
            
            for record in rel_stats:
                print(f"  • {record['type']}: {record['count']:,} 个")
            
            # 特别统计
            print("\n✨ 特别统计:")
            
            # 症状数量
            result = session.run("MATCH (s:Symptom) RETURN count(s) AS total")
            print(f"  • 症状词汇: {result.single()['total']} 个")
            
            # 配伍关系
            result = session.run("""
                MATCH ()-[r:SIMILAR_TO|COMBINES_WITH]->()
                RETURN count(r) AS total
            """)
            print(f"  • 配伍关系: {result.single()['total']} 个")
            
            # 禁忌关系
            result = session.run("""
                MATCH ()-[r:CONTRAINDICATED_WITH]->()
                RETURN count(r) AS total
            """)
            print(f"  • 禁忌关系: {result.single()['total']} 个")


def main():
    """主函数"""
    enhancer = KnowledgeGraphEnhancer()
    
    try:
        # 1. 扩展症状库
        enhancer.expand_symptom_library()
        
        # 2. 添加更多配伍关系
        enhancer.add_more_compatibility_relations()
        
        # 3. 添加禁忌关系
        enhancer.add_contraindication_relations()
        
        # 4. 验证图谱
        enhancer.verify_enhanced_graph()
        
        print("\n✅ 知识图谱增强完成！")
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        enhancer.close()


if __name__ == "__main__":
    main()
