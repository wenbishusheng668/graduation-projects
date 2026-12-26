"""
智能问答引擎
整合实体识别、意图分类和Cypher查询，实现完整的问答功能
"""
import sys
from pathlib import Path
import re
from neo4j import GraphDatabase

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE
from src.entity_recognizer import EntityRecognizer
from src.intent_classifier import IntentClassifier
from src.cypher_templates import QUERY_TEMPLATES
from src.llm_integration import LLMIntegration


class QAEngine:
    """中药材智能问答引擎"""
    
    def __init__(self, use_llm: bool = False, llm_config: dict = None):
        # 初始化Neo4j连接
        self.driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        self.database = NEO4J_DATABASE
        
        # 初始化实体识别器和意图分类器
        self.entity_recognizer = EntityRecognizer()
        self.intent_classifier = IntentClassifier()
        
        # 初始化LLM（可选）
        self.use_llm = use_llm
        self.llm = None
        if use_llm and llm_config:
            try:
                self.llm = LLMIntegration(**llm_config)
                print("✅ LLM集成成功")
            except Exception as e:
                print(f"⚠️ LLM初始化失败: {e}，将使用知识图谱回答")
                self.use_llm = False
        
        # 加载词典
        self._load_dictionaries()
    
    def _load_dictionaries(self):
        """从Neo4j加载药材和症状词典"""
        try:
            with self.driver.session(database=self.database) as session:
                # 加载所有药材名称
                result = session.run("MATCH (h:Herb) RETURN h.name AS name")
                herb_names = [record['name'] for record in result]
                self.entity_recognizer.load_herb_names(herb_names)
                
                # 加载所有症状名称（排除药性词）
                result = session.run("MATCH (s:Symptom) RETURN s.name AS name")
                symptom_names = [record['name'] for record in result if record['name'] not in ['寒性', '温性', '热性', '凉性', '平性']]
                self.entity_recognizer.load_symptom_names(symptom_names)
                
                # 加载所有方剂名称
                result = session.run("MATCH (p:Prescription) RETURN p.name AS name")
                prescription_names = [record['name'] for record in result]
                self.entity_recognizer.load_prescription_names(prescription_names)
                
                print(f"[OK] 已加载 {len(herb_names)} 个药材名称，{len(symptom_names)} 个症状名称，{len(prescription_names)} 个方剂名称")
        except Exception as e:
            print(f"[WARN] 加载词典失败: {e}")
    
    def close(self):
        """关闭数据库连接"""
        if self.driver:
            self.driver.close()
    
    def execute_cypher(self, cypher: str, params: dict = None) -> list:
        """执行Cypher查询
        
        Args:
            cypher: Cypher查询语句
            params: 查询参数
            
        Returns:
            查询结果列表
        """
        try:
            with self.driver.session(database=self.database) as session:
                result = session.run(cypher, **(params or {}))
                records = []
                for record in result:
                    # 将Record转换为字典
                    row_dict = {}
                    for key in record.keys():
                        value = record[key]
                        # 处理None值
                        row_dict[key] = value if value is not None else '未知'
                    records.append(row_dict)
                return records
        except Exception as e:
            print(f"❌ 查询执行失败: {e}")
            return []
    
    def answer_question(self, question: str, use_llm: bool = None) -> str:
        """回答用户问题
        
        Args:
            question: 用户问题
            use_llm: 是否使用LLM增强回答（None则使用默认设置）
            
        Returns:
            回答文本
        """
        if not question.strip():
            return "请输入您的问题。"
        
        # 确定是否使用LLM
        use_llm_flag = use_llm if use_llm is not None else self.use_llm
        
        # 步骤1: 实体识别
        entities = self.entity_recognizer.recognize_entities(question)
        
        # 步骤2: 意图识别
        intent, params = self.intent_classifier.classify_intent(question, entities)
        
        # 步骤3: 获取查询模板
        if intent == 'unknown' or intent not in QUERY_TEMPLATES:
            if use_llm_flag and self.llm:
                return self.llm.chat_with_llm(question)
            return self._get_default_response(question, entities)
        
        template = QUERY_TEMPLATES[intent]
        
        # 步骤4: 填充参数并执行查询
        cypher = template['cypher']
        
        # 合并参数
        query_params = {**params}
        
        # 执行查询
        results = self.execute_cypher(cypher, query_params)
        
        # 步骤5: 生成回答
        if not results:
            if use_llm_flag and self.llm:
                return self.llm.generate_answer(question, [], intent)
            return self._get_no_result_response(intent, params)
        
        # 如果使用LLM，让LLM生成回答
        if use_llm_flag and self.llm:
            return self.llm.generate_answer(question, results, intent)
        
        # 否则使用模板回答
        return self._format_response(intent, results, question, params)
    
    def _format_response(self, intent: str, results: list, question: str, params: dict = None) -> str:
        """格式化查询结果为回答文本
        
        Args:
            intent: 意图类型
            results: 查询结果
            question: 原始问题
            
        Returns:
            回答文本
        """
        response_lines = []
        
        # 根据不同意图生成不同的回答
        if intent in ['herb_info', 'herb_efficacy', 'herb_nature_flavor', 'herb_meridian']:
            # 药材信息查询
            if results:
                result = results[0]
                response_lines.append(f"【{result.get('药材', '未知')}】")
                
                if result.get('性') and result.get('性') != '未知':
                    response_lines.append(f"性: {result['性']}")
                if result.get('味') and result.get('味') != '未知':
                    response_lines.append(f"味: {result['味']}")
                if result.get('归经') and result.get('归经') != '未知':
                    response_lines.append(f"归经: {result['归经']}")
                if result.get('功效') and result.get('功效') != '未知':
                    response_lines.append(f"功效: {result['功效']}")
                if result.get('主治') and result.get('主治') != '未知':
                    response_lines.append(f"主治: {result['主治']}")
                if result.get('毒性') and result.get('毒性') != '未知':
                    response_lines.append(f"毒性: {result['毒性']}")
        
        elif intent == 'symptom_herbs':
            # 症状查询
            symptom = '该症状'
            response_lines.append(f"治疗{symptom}的药材有:")
            for i, result in enumerate(results[:10], 1):
                herb = result.get('药材', '未知')
                efficacy = result.get('功效', '')
                response_lines.append(f"  {i}. {herb}" + (f" ({efficacy})" if efficacy else ""))
            if len(results) > 10:
                response_lines.append(f"  ... 还有{len(results)-10}种药材")
        
        elif intent in ['herbs_by_nature', 'herbs_by_flavor', 'herbs_by_meridian']:
            # 按性质/味/归经查询
            # 根据意图类型确定显示文本
            if intent == 'herbs_by_nature':
                nature = params.get('nature', '')
                if nature:
                    response_lines.append(f"{nature}性的药材有:")
            elif intent == 'herbs_by_flavor':
                flavor = params.get('flavor', '')
                if flavor:
                    response_lines.append(f"{flavor}味的药材有:")
            elif intent == 'herbs_by_meridian':
                meridian = params.get('meridian', '')
                if meridian:
                    response_lines.append(f"归{meridian}经的药材有:")
            
            for i, result in enumerate(results, 1):
                herb = result.get('药材', '未知')
                info_parts = []
                if result.get('性') and result.get('性') != '未知':
                    info_parts.append(result['性'])
                if result.get('味') and result.get('味') != '未知':
                    info_parts.append(result['味'])
                info = ', '.join(info_parts)
                response_lines.append(f"  {i}. {herb}" + (f" ({info})" if info else ""))
        
        elif intent == 'herb_search':
            # 搜索结果
            response_lines.append(f"搜索到的药材:")
            for i, result in enumerate(results, 1):
                herb = result.get('药材', '未知')
                response_lines.append(f"  {i}. {herb}")
        
        elif intent == 'herb_statistics':
            # 统计信息
            if results:
                count = results[0].get('药材总数', 0)
                response_lines.append(f"当前知识库共有 {count} 种药材")
        
        elif intent == 'herb_toxicity':
            # 毒性查询
            if results:
                result = results[0]
                response_lines.append(f"【{result.get('药材', '未知')}】")
                response_lines.append(f"毒性: {result.get('毒性', '未知')}")
        
        elif intent == 'all_symptoms':
            # 所有症状
            response_lines.append("知识库中的症状列表:")
            symptoms = [r.get('症状', '') for r in results]
            response_lines.append(f"  {', '.join(symptoms)}")
        
        elif intent == 'prescription_composition':
            # 方剂组成
            if results:
                presc_name = results[0].get('方剂', '未知')
                response_lines.append(f"【{presc_name}】的组成:")
                for i, result in enumerate(results, 1):
                    herb = result.get('药材', '未知')
                    info = []
                    if result.get('性') and result.get('性') != '未知':
                        info.append(result['性'])
                    if result.get('味') and result.get('味') != '未知':
                        info.append(result['味'])
                    response_lines.append(f"  {i}. {herb}" + (f" ({', '.join(info)})" if info else ""))
        
        elif intent == 'prescription_info':
            # 方剂信息
            if results:
                result = results[0]
                response_lines.append(f"【{result.get('方剂', '未知')}】")
                if result.get('主治') and result.get('主治') != '未知':
                    response_lines.append(f"主治: {result['主治']}")
                if result.get('来源') and result.get('来源') != '未知':
                    response_lines.append(f"来源: {result['来源']}")
        
        elif intent == 'herb_compatibility':
            # 药材配伍
            if results:
                herb_name = results[0].get('药材', '未知')
                response_lines.append(f"【{herb_name}】的配伍关系:")
                for i, result in enumerate(results, 1):
                    partner = result.get('配伍药材', '未知')
                    rel_type = result.get('关系类型', '')
                    reason = result.get('配伍功效', '')
                    response_lines.append(f"  {i}. 与 {partner} {rel_type} - {reason}")
        
        elif intent == 'herb_contraindication':
            # 药材禁忌
            if results:
                herb_name = results[0].get('药材', '未知')
                response_lines.append(f"⚠️ 【{herb_name}】的配伍禁忌:")
                
                # 按禁忌类型分组
                contraindications = {}
                for result in results:
                    contr_type = result.get('禁忌类型', '未知')
                    if contr_type not in contraindications:
                        contraindications[contr_type] = []
                    contraindications[contr_type].append(result)
                
                for contr_type, items in contraindications.items():
                    response_lines.append(f"\n  {contr_type}:")
                    for item in items:
                        partner = item.get('禁忌药材', '未知')
                        reason = item.get('关系', '')
                        response_lines.append(f"    • 反/畏 {partner} ({reason})")
                
                response_lines.append("\n  ⚠️ 注意：以上药材不宜同用！")
        
        return '\n'.join(response_lines)
    
    def _get_default_response(self, question: str, entities: dict) -> str:
        """默认回答"""
        response = "抱歉，我暂时无法理解您的问题。\n\n"
        response += "您可以尝试以下问题：\n"
        response += "  • 人参的功效是什么？\n"
        response += "  • 黄芪性味如何？\n"
        response += "  • 治疗气虚的药材有哪些？\n"
        response += "  • 寒性的药材有哪些？\n"
        response += "  • 归肺经的药材\n"
        response += "  • 有多少药材？\n"
        return response
    
    def _get_no_result_response(self, intent: str, params: dict) -> str:
        """无结果时的回答"""
        if intent in ['herb_info', 'herb_efficacy']:
            herb = params.get('herb', '')
            return f"抱歉，在知识库中未找到'{herb}'的相关信息。"
        elif intent == 'symptom_herbs':
            symptom = params.get('symptom', '')
            return f"抱歉，暂未找到治疗'{symptom}'的药材记录。"
        elif intent in ['herbs_by_nature', 'herbs_by_flavor', 'herbs_by_meridian']:
            return "抱歉，未找到符合条件的药材。"
        else:
            return "抱歉，未找到相关信息。"
    
    def interactive_mode(self):
        """交互式问答模式"""
        print("\n" + "="*70)
        print("中药材智能问答系统")
        print("="*70)
        print("\n支持的问答类型:")
        print("  1. 查询药材信息（功效、性味、归经等）")
        print("  2. 查询治疗某症状的药材")
        print("  3. 查询某性质/味道/归经的药材")
        print("  4. 药材搜索")
        print("  5. 统计信息")
        print("\n输入 '退出' 或 'quit' 结束对话")
        print("="*70 + "\n")
        
        while True:
            try:
                question = input("\n请输入您的问题: ").strip()
                
                if question.lower() in ['退出', 'quit', 'exit', 'q']:
                    print("\n感谢使用，再见！")
                    break
                
                if not question:
                    continue
                
                # 回答问题
                answer = self.answer_question(question)
                print(f"\n{answer}")
                
            except KeyboardInterrupt:
                print("\n\n感谢使用，再见！")
                break
            except Exception as e:
                print(f"\n❌ 发生错误: {e}")


def main():
    """主函数"""
    engine = QAEngine()
    
    try:
        # 交互式模式
        engine.interactive_mode()
    except Exception as e:
        print(f"\n❌ 系统错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        engine.close()


if __name__ == "__main__":
    main()
