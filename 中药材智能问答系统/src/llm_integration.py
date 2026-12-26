"""
大语言模型集成模块
使用LLM增强问答能力，结合知识图谱查询结果生成自然语言回答
"""
import os
import json
from typing import Dict, List, Optional


class LLMIntegration:
    """大语言模型集成器"""
    
    def __init__(self, model_type: str = "chatglm", api_key: str = None, api_url: str = None):
        """初始化LLM
        
        Args:
            model_type: 模型类型 ('chatglm', 'qwen', 'baichuan', 'local')
            api_key: API密钥（如果需要）
            api_url: API地址（本地部署模型时使用）
        """
        self.model_type = model_type
        self.api_key = api_key or os.getenv("LLM_API_KEY", "")
        self.api_url = api_url or os.getenv("LLM_API_URL", "http://localhost:8000/v1/chat/completions")
        
        # 系统提示词
        self.system_prompt = """你是一个专业的中医药智能助手，具备丰富的中医知识。
你的任务是根据用户问题和知识图谱查询结果，给出准确、专业的回答。

回答要求：
1. 基于提供的知识图谱数据回答，不要编造信息
2. 如果知识图谱中没有相关信息，明确告知用户
3. 使用专业但易懂的语言
4. 保持回答简洁明了
5. 可以适当补充相关中医理论知识"""
    
    def query_local_model(self, messages: List[Dict]) -> str:
        """查询本地部署的LLM（如ChatGLM、Qwen等）
        
        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            
        Returns:
            LLM回答
        """
        try:
            import requests
            
            payload = {
                "model": "default",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 1024
            }
            
            headers = {
                "Content-Type": "application/json"
            }
            
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            response = requests.post(
                self.api_url,
                json=payload,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                return f"❌ LLM调用失败: HTTP {response.status_code}"
                
        except Exception as e:
            return f"❌ LLM调用异常: {str(e)}"
    
    def query_api_model(self, messages: List[Dict]) -> str:
        """查询API服务（如OpenAI、通义千问等）
        
        Args:
            messages: 消息列表
            
        Returns:
            LLM回答
        """
        if self.model_type == 'qwen':
            return self._query_qwen_api(messages)
        else:
            # 默认使用OpenAI兼容的API
            return self.query_local_model(messages)
    
    def _query_qwen_api(self, messages: List[Dict]) -> str:
        """调用通义千问API（使用DashScope SDK）
        
        Args:
            messages: 消息列表
            
        Returns:
            LLM回答
        """
        try:
            import dashscope
            from dashscope import Generation
            
            # 设置API密钥
            dashscope.api_key = self.api_key
            
            # 调用API
            response = Generation.call(
                model='qwen-turbo',
                messages=messages,
                result_format='message',
                temperature=0.7,
                max_tokens=1024,
                top_p=0.95
            )
            
            # 检查响应
            if response.status_code == 200:
                # 通义千问的响应格式
                if hasattr(response, 'output') and hasattr(response.output, 'choices'):
                    return response.output.choices[0].message.content
                else:
                    return f"❌ API响应格式异常"
            else:
                error_msg = f"❌ API调用失败: {response.code} - {response.message}"
                print(error_msg)
                return error_msg
                
        except Exception as e:
            error_msg = f"❌ API调用异常: {str(e)}"
            print(error_msg)
            import traceback
            traceback.print_exc()
            return error_msg
    
    def generate_answer(self, 
                       question: str, 
                       kg_results: List[Dict], 
                       intent: str) -> str:
        """生成增强回答
        
        Args:
            question: 用户问题
            kg_results: 知识图谱查询结果
            intent: 问题意图
            
        Returns:
            LLM生成的回答
        """
        # 构建上下文
        context = self._build_context(kg_results, intent)
        
        # 构建用户消息
        user_message = f"""用户问题：{question}

知识图谱查询结果：
{context}

请根据以上信息，用自然流畅的语言回答用户的问题。如果查询结果为空，请告诉用户知识库中暂无相关信息。"""
        
        # 调用LLM
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        if self.model_type == "local":
            return self.query_local_model(messages)
        else:
            # qwen, openai等API服务
            return self.query_api_model(messages)
    
    def _build_context(self, kg_results: List[Dict], intent: str) -> str:
        """构建LLM上下文
        
        Args:
            kg_results: 知识图谱查询结果
            intent: 意图类型
            
        Returns:
            格式化的上下文字符串
        """
        if not kg_results:
            return "（无查询结果）"
        
        context_lines = []
        
        # 根据不同意图格式化结果
        if intent in ['herb_info', 'herb_efficacy', 'herb_nature_flavor']:
            if kg_results:
                result = kg_results[0]
                context_lines.append(f"药材名称：{result.get('药材', '未知')}")
                if result.get('性') and result.get('性') != '未知':
                    context_lines.append(f"药性：{result['性']}")
                if result.get('味') and result.get('味') != '未知':
                    context_lines.append(f"药味：{result['味']}")
                if result.get('归经') and result.get('归经') != '未知':
                    context_lines.append(f"归经：{result['归经']}")
                if result.get('功效') and result.get('功效') != '未知':
                    context_lines.append(f"功效：{result['功效']}")
                if result.get('主治') and result.get('主治') != '未知':
                    context_lines.append(f"主治：{result['主治']}")
                if result.get('毒性') and result.get('毒性') != '未知':
                    context_lines.append(f"毒性：{result['毒性']}")
        
        elif intent == 'symptom_herbs':
            context_lines.append(f"共找到 {len(kg_results)} 种药材：")
            for i, result in enumerate(kg_results[:10], 1):
                herb = result.get('药材', '未知')
                efficacy = result.get('功效', '')
                context_lines.append(f"  {i}. {herb}" + (f" - {efficacy}" if efficacy else ""))
            if len(kg_results) > 10:
                context_lines.append(f"  ... 还有 {len(kg_results)-10} 种")
        
        elif intent in ['herbs_by_nature', 'herbs_by_flavor', 'herbs_by_meridian']:
            context_lines.append(f"共找到 {len(kg_results)} 种药材：")
            for i, result in enumerate(kg_results[:20], 1):
                herb = result.get('药材', '未知')
                info = []
                if result.get('性') and result.get('性') != '未知':
                    info.append(result['性'])
                if result.get('味') and result.get('味') != '未知':
                    info.append(result['味'])
                context_lines.append(f"  {i}. {herb}" + (f" ({', '.join(info)})" if info else ""))
        
        else:
            # 通用格式
            for i, result in enumerate(kg_results[:10], 1):
                context_lines.append(f"结果 {i}: {json.dumps(result, ensure_ascii=False, indent=2)}")
        
        return "\n".join(context_lines)
    
    def chat_with_llm(self, question: str) -> str:
        """纯LLM对话（不使用知识图谱）
        
        Args:
            question: 用户问题
            
        Returns:
            LLM回答
        """
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": question}
        ]
        
        if self.model_type == "local":
            return self.query_local_model(messages)
        else:
            # qwen, openai等API服务
            return self.query_api_model(messages)


# 测试
if __name__ == "__main__":
    # 示例：使用本地部署的ChatGLM
    llm = LLMIntegration(
        model_type="local",
        api_url="http://localhost:8000/v1/chat/completions"
    )
    
    # 测试生成回答
    kg_results = [
        {
            '药材': '人参',
            '性': '微温',
            '味': '甘、微苦',
            '归经': '脾、肺、心',
            '功效': '大补元气，复脉固脱，补脾益肺，生津养血，安神益智',
            '主治': '体虚欲脱，肢冷脉微，脾虚食少，肺虚喘咳',
            '毒性': '无毒'
        }
    ]
    
    answer = llm.generate_answer(
        question="人参的功效是什么？",
        kg_results=kg_results,
        intent="herb_info"
    )
    
    print("LLM回答：")
    print(answer)
