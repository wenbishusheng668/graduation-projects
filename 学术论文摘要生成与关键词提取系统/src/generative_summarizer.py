"""
基于预训练模型的生成式摘要模块
支持 BART、T5、Pegasus 等模型
"""

from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import torch
from typing import List, Tuple
import warnings

warnings.filterwarnings('ignore')


class BertSummarizer:
    """基于 BERT 类模型的生成式摘要器"""
    
    def __init__(self, model_name: str = None, language: str = 'auto'):
        """
        初始化 BERT 类摘要器
        :param model_name: 模型名称或路径
        :param language: 语言类型 ('auto', 'zh', 'en') - 'auto' 会根据输入文本自动检测
        """
        self.language = language
        self.model_name = model_name or self._get_default_model(language)
        self.tokenizer = None
        self.summarizer_pipeline = None
        self.device = self._get_device()
        
        print(f"正在加载模型：{self.model_name} ...")
        self._load_model()
        print("✓ 模型加载完成")
    
    def _get_device(self):
        """获取可用设备（GPU/CPU）"""
        if torch.cuda.is_available():
            return torch.device('cuda')
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            return torch.device('mps')
        else:
            return torch.device('cpu')
    
    def _get_default_model(self, language: str) -> str:
        """
        根据语言获取默认模型
        :param language: 语言代码
        :return: 模型名称
        """
        if language == 'zh':
            # 中文模型：使用 PEGASUS 中文预训练模型
            return "google/pegasus-xsum"  # 通用摘要模型，支持多语言
            # 备选中文模型："uer/t5-base-chinese-cluecorpussmall"
        else:
            # 英文模型
            return "facebook/bart-large-cnn"
            # 备选："t5-base", "google/pegasus-cnn_dailymail"
    
    def _load_model(self):
        """加载模型和分词器"""
        try:
            print(f"正在加载分词器...")
            # 加载分词器
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                use_fast=True  # 使用快速版本
            )
            
            print(f"正在加载模型...")
            print("💡 提示：首次使用会自动下载模型（约 500MB），请耐心等待...\n")
            
            # 加载模型
            model = AutoModelForSeq2SeqLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float32  # 使用 float32 减少内存
            )
            model.to(self.device)
            model.eval()
            
            print(f"正在创建 pipeline...")
            # 创建 pipeline
            self.summarizer_pipeline = pipeline(
                "summarization",
                model=model,
                tokenizer=self.tokenizer,
                device=0 if self.device.type == 'cuda' else -1
            )
            
            print("✓ 模型加载成功")
            
        except Exception as e:
            error_msg = str(e)
            print(f"⚠ 警告：模型加载失败 {error_msg}")
            
            # 提供具体的解决建议
            if 'protobuf' in error_msg.lower():
                print("\n💡 解决方案:")
                print("   缺少 protobuf 库，请运行以下命令安装:")
                print("   pip install protobuf")
                print("   然后重启程序或 IDE\n")
            elif 'memory' in error_msg.lower() or 'CUDA' in error_msg.lower():
                print("\n💡 解决方案:")
                print("   显存/内存不足，建议:")
                print("   1. 关闭其他占用显存的程序")
                print("   2. 使用较小的模型 (如 t5-small)")
                print("   3. 使用 CPU 模式 (速度较慢)\n")
            
            print("将自动切换回抽取式摘要方法\n")
            self.summarizer_pipeline = None
    
    def _is_copy_rather_than_summary(self, summary: str, original: str) -> bool:
        """
        检测生成的摘要是否只是复制了原文开头，而非真正的摘要
        :param summary: 生成的摘要
        :param original: 原文片段
        :return: 是否为简单复制
        """
        if not summary or not original:
            return False
        
        # 去除空格和标点进行比较
        summary_clean = ''.join(summary.split()).strip()
        original_start = ''.join(original[:len(summary_clean) + 50].split()).strip()
        
        # 如果摘要的 90% 以上都出现在原文开头，则认为是复制
        if len(summary_clean) > 20:  # 至少 20 个字符才有意义
            similarity_ratio = self._calculate_similarity(summary_clean, original_start)
            if similarity_ratio > 0.9:
                return True
        
        return False
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """
        计算两个文本的相似度（简单版本）
        :param text1: 文本 1
        :param text2: 文本 2
        :return: 相似度 (0-1)
        """
        if not text1 or not text2:
            return 0.0
        
        # 使用最长公共子串长度来计算相似度
        m, n = len(text1), len(text2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        max_len = 0
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if text1[i-1] == text2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                    max_len = max(max_len, dp[i][j])
        
        # 返回最长公共子串占较短文本的比例
        return max_len / min(len(text1), len(text2)) if min(len(text1), len(text2)) > 0 else 0.0
    
    def _is_gibberish_or_mixed_language(self, text: str) -> bool:
        """
        检测文本是否为乱码或混合语言
        :param text: 生成的文本
        :return: 是否为乱码/混合文本
        """
        if not text or len(text.strip()) < 10:
            return True
        
        clean_text = text.strip()
        
        # 统计各类字符数量
        chinese_chars = sum(1 for c in clean_text if '\u4e00' <= c <= '\u9fff')
        english_chars = sum(1 for c in clean_text if c.isascii() and c.isalpha())
        japanese_chars = sum(1 for c in clean_text if '\u3040' <= c <= '\u30ff')  # 日文假名
        punctuation = sum(1 for c in clean_text if c in '，。、；：？！,.!? ')  # 标点
        spaces = sum(1 for c in clean_text if c == ' ')  # 空格
        
        total = len(clean_text)
        
        # 如果包含日文，肯定是乱码
        if japanese_chars > 0:
            return True
        
        # 判断是中文还是英文文本
        is_chinese_text = chinese_chars > english_chars
        
        if is_chinese_text:
            # 对于中文文本：检查中文比例
            if total >= 20:
                chinese_ratio = chinese_chars / total
                # 如果中文比例低于 60%，且英文比例很高，可能是翻译
                if chinese_ratio < 0.6 and english_chars / total > 0.3:
                    return True
        else:
            # 对于英文文本：检查是否缺少空格（BART 常见问题）
            if total >= 20:
                space_ratio = spaces / total
                # 如果英文很多但空格很少，说明单词连在一起了（格式错误）
                if english_chars / total > 0.7 and space_ratio < 0.05:
                    print(f"⚠ 检测到英文单词之间缺少空格（空格比例：{space_ratio:.2%}）")
                    print("💡 这是 BART 模型的已知问题，建议查看原始输出\n")
                    # 这种情况虽然格式不好，但不算乱码，返回 False
                    return False
        
        return False
    
    def _count_sentences(self, text: str) -> List[str]:
        """
        分割文本为句子列表
        :param text: 输入文本
        :return: 句子列表
        """
        import re
        # 匹配中英文句子结束符
        sentences = re.split(r'[.!?。！？]', text)
        # 过滤空字符串
        return [s.strip() for s in sentences if s.strip()]
    
    def _adjust_sentence_count(self, summary: str, target_num: int) -> str:
        """
        调整摘要的句子数量
        :param summary: 原始摘要
        :param target_num: 目标句子数
        :return: 调整后的摘要
        """
        sentences = self._count_sentences(summary)
        current_num = len(sentences)
        
        # 如果句子数正好，直接返回
        if current_num == target_num:
            return summary
        
        # 如果句子太多，删除最后几个
        elif current_num > target_num:
            adjusted = sentences[:target_num]
            # 重新组合成段落
            result = '. '.join(adjusted)
            if not result.endswith('.'):
                result += '.'
            print(f"⚠ 句子数过多 ({current_num} > {target_num}), 已截断")
            return result
        
        # 如果句子太少，保持原样（总比强行拆分好）
        else:
            print(f"ℹ️ 句子数不足 ({current_num} < {target_num}), 保持原样")
            return summary
    
    def _detect_language(self, text: str) -> str:
        """
        根据输入文本检测语言
        :param text: 输入文本
        :return: 语言代码 ('zh' 或 'en')
        """
        # 统计中文字符数量
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        
        # 如果中文比例超过 50%，判定为中文
        if len(text) > 0 and chinese_chars / len(text) > 0.5:
            return 'zh'
        else:
            return 'en'

    def _get_prompt(self, text: str, language: str = 'zh', num_sentences: int = 3) -> str:
        """
        根据语言和模型类型获取最优提示词
        :param text: 输入文本
        :param language: 语言代码 ('zh' 或 'en')
        :param num_sentences: 目标句子数
        :return: 带提示词的文本
        """
        # 中文学术论文提示词优化
        if language == 'zh':
            prompts = [
                # 方案 1：简洁指令型（适合 T5）
                f"总结以下学术论文内容，提取核心观点和研究方法，用{num_sentences}句精炼的中文输出摘要：\n{text}",
                
                # 方案 2：结构化要求型（适合 BART/PEGASUS）
                f"请为以下学术论文生成摘要。\n要求：\n1. 概括研究背景和目的\n2. 说明主要研究方法\n3. 总结核心发现或结论\n4. 保持学术性和准确性\n5. 使用中文输出\n6. 生成{num_sentences}个句子\n\n论文内容：\n{text}",
                
                # 方案 3：直接总结型（通用）
                f"以下是学术论文的部分内容，请用{num_sentences}句中文摘要概括其主要内容，包括研究目的、方法和结论：\n{text}"
            ]
            # 根据模型选择最佳提示词
            if 't5' in self.model_name.lower() or 'chinese' in self.model_name.lower():
                return prompts[0]  # T5 用简洁型
            elif 'bart' in self.model_name.lower() or 'pegasus' in self.model_name.lower():
                return prompts[1]  # BART/PEGASUS 用结构型
            else:
                return prompts[2]  # 其他用通用型
        
        # 英文学术论文提示词优化
        elif language == 'en':
            prompts = [
                # 方案 1：标准学术型（强化句子数要求）
                f"Generate a concise academic abstract in exactly {num_sentences} sentences. Each sentence must be clear and complete. Include: research objective, methodology, key findings, and conclusions. Output ONLY the abstract with no extra text:\n\n{text}",
                
                # 方案 2：结构化型（强调简洁性）
                f"Write a {num_sentences}-sentence summary of this paper. Be concise but comprehensive. Cover:\n1. Background/motivation (1 sentence)\n2. Method/approach (1 sentence)\n3. Main results (1 sentence)\n4. Implications/conclusions ({num_sentences-3 if num_sentences > 3 else 1} sentence(s))\n\nPaper content:\n{text}",
                
                # 方案 3：简洁型（最强控制）
                f"Summarize the following text in EXACTLY {num_sentences} sentences. No more, no less. Focus on main contributions and findings:\n{text}"
            ]
            # 根据模型选择最佳提示词
            if 'bart' in self.model_name.lower() and 'cnn' in self.model_name.lower():
                return prompts[0]  # BART CNN 用强化版
            elif 't5' in self.model_name.lower():
                return prompts[2]  # T5 用最强控制
            else:
                return prompts[1]  # 其他用结构型
        
        else:
            # 默认提示词
            return f"Summarize: {text}"
    
    def summarize(self, text: str, 
                  max_length: int = 150,
                  min_length: int = 30,
                  num_sentences: int = 3) -> Tuple[str, float]:
        """
        生成摘要（生成式）
        :param text: 输入文本
        :param max_length: 最大长度
        :param min_length: 最小长度
        :param num_sentences: 目标句子数
        :return: (摘要文本，置信度)
        """
        if not self.summarizer_pipeline:
            # 如果模型加载失败，返回提示
            return "[错误] 生成式模型未加载成功，请使用抽取式方法", 0.0
        
        # 如果是 auto 模式，根据输入文本检测语言并重新加载模型
        if self.language == 'auto':
            detected_lang = self._detect_language(text)
            if detected_lang != self.language:
                print(f"检测到输入文本为 {detected_lang} 文")
                if detected_lang == 'en' and 'mbart' in self.model_name.lower():
                    # 当前是 mBART，但输入是英文，建议切换到 BART
                    print("💡 提示：英文论文建议使用 BART-large-cnn 模型")
                    print("💡 当前使用 mBART-50 可能会将英文翻译成其他语言\n")
        
        try:
            # 截断过长的文本（mBART 限制）
            max_input_length = 1024
            
            # 使用优化的提示词，传入句子数参数
            detected_lang = 'zh' if self.language == 'auto' else self.language
            if detected_lang == 'auto':
                detected_lang = self._detect_language(text)
            
            prompt_text = self._get_prompt(text, detected_lang, num_sentences)
            print(f"💡 使用提示词类型：{'中文' if detected_lang == 'zh' else '英文'} - {self.model_name.split('/')[-1]} (目标句子数：{num_sentences})")
            
            tokens = self.tokenizer.encode(prompt_text, truncation=True, max_length=max_input_length, add_special_tokens=True)
            
            # 检查是否成功编码
            if not tokens or len(tokens) == 0:
                return "[错误] 文本编码失败", 0.0
            
            truncated_text = self.tokenizer.decode(tokens[:max_input_length], skip_special_tokens=True)
            
            # 确保长度参数合理
            actual_max_length = min(max_length, len(tokens) - 1)
            actual_min_length = min(min_length, actual_max_length)
            
            if actual_max_length <= 0 or actual_min_length < 0:
                return "[错误] 文本太短，无法生成摘要", 0.0
            
            # 生成摘要
            summary_ids = self.summarizer_pipeline(
                truncated_text,
                max_length=actual_max_length,
                min_length=actual_min_length,
                do_sample=False,
                early_stopping=True,
                num_beams=4,  # 使用束搜索提高质量
                length_penalty=2.0
            )
            
            # 安全解码
            if not summary_ids or len(summary_ids) == 0:
                return "[错误] 摘要生成失败", 0.0
            
            summary = summary_ids[0].get('summary_text', '') if isinstance(summary_ids[0], dict) else ''
            
            if not summary:
                # 尝试直接解码 token IDs
                try:
                    summary = self.tokenizer.decode(summary_ids[0]['generated_token_ids'], skip_special_tokens=True)
                except:
                    return "[错误] 摘要解码失败", 0.0
            
            # 检测是否只是复制了原文开头（mBART 常见问题）
            if self._is_copy_rather_than_summary(summary, truncated_text):
                print("⚠ 检测到模型只是复制了原文内容，而非生成摘要")
                print("💡 建议：使用 T5 模型或抽取式方法获得更好的摘要效果\n")
                return "[警告] 模型未能正确生成摘要（仅复制原文）", 0.3
            
            # 检测是否生成了乱码/翻译混合文本
            if self._is_gibberish_or_mixed_language(summary):
                print("⚠ 检测到模型生成了乱码或混合语言文本")
                print(f"💡 当前模型 ({self.model_name}) 可能对中文支持有限")
                print("💡 强烈建议：使用 TextRank 等抽取式方法获得正确的中文摘要\n")
                return "[警告] 模型生成了不可读的混合文本", 0.1
            
            # 检查并调整句子数量
            original_summary = summary
            summary = self._adjust_sentence_count(summary, num_sentences)
            if summary != original_summary:
                print(f"✓ 已调整句子数：{len(self._count_sentences(original_summary))} → {len(self._count_sentences(summary))}")
            
            # 估算置信度（基于生成长度和输入长度，以及摘要质量）
            generated_length = len(summary)
            expected_length = max_length * 0.6  # 期望达到目标长度的 60%
            length_score = min(1.0, generated_length / expected_length)
            confidence = length_score
            
            return summary, confidence
            
        except IndexError as e:
            # 专门处理 index out of range 错误
            error_msg = str(e)
            if 'index' in error_msg.lower() and 'range' in error_msg.lower():
                print(f"⚠ 警告：文本编码时遇到索引错误，可能是模型词汇表不包含某些字符")
                print("💡 建议：尝试使用 T5 模型或抽取式方法\n")
            return f"[错误] 生成失败：{error_msg}", 0.0
            
        except Exception as e:
            return f"[错误] 生成失败：{e}", 0.0
    
    def summarize_batch(self, texts: List[str], 
                       max_length: int = 150,
                       min_length: int = 30) -> List[Tuple[str, float]]:
        """
        批量生成摘要
        :param texts: 文本列表
        :param max_length: 最大长度
        :param min_length: 最小长度
        :return: 摘要列表
        """
        results = []
        for i, text in enumerate(texts, 1):
            print(f"处理第 {i}/{len(texts)} 篇文档...")
            summary, confidence = self.summarize(text, max_length, min_length)
            results.append((summary, confidence))
        return results


class T5Summarizer:
    """基于 T5 的生成式摘要器"""
    
    def __init__(self, model_name: str = None, language: str = 'auto'):
        """
        初始化 T5 摘要器
        :param model_name: T5 模型名称（可选）
        :param language: 语言类型 ('auto', 'zh', 'en')
        """
        self.language = language
        
        # 如果未指定模型名称，根据语言自动选择
        if model_name is None:
            self.model_name = self._get_default_model(language)
        else:
            self.model_name = model_name
        
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # 只有当语言不是 'auto' 时才尝试加载模型
        # 对于 'auto'，会在 summarize 方法中根据实际输入语言加载
        if language != 'auto':
            print(f"正在加载 T5 模型：{self.model_name} ...")
            
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
                self.model.to(self.device)
                self.model.eval()
                print("✓ T5 模型加载完成")
            except Exception as e:
                print(f"警告：T5 模型加载失败：{e}")
                self.model = None
        else:
            # 对于 auto 模式，延迟加载模型
            print("T5 模型将在首次使用时根据输入语言自动加载")
            self.tokenizer = None
            self.model = None
    
    def _get_default_model(self, language: str) -> str:
        """
        根据语言获取默认 T5 模型
        :param language: 语言代码
        :return: 模型名称
        """
        if language == 'zh':
            # 中文 T5 模型
            return "uer/t5-base-chinese-cluecorpussmall"
        elif language == 'en':
            # 英文 T5 模型
            return "t5-base"
        else:
            # 自动检测 - 默认使用英文
            return "t5-base"
    
    def _get_t5_prompt(self, text: str, language: str = 'zh', num_sentences: int = 3) -> str:
        """
        获取 T5 模型的优化提示词
        :param text: 输入文本
        :param language: 语言代码
        :param num_sentences: 目标句子数
        :return: 带提示词的文本
        """
        if language == 'zh':
            # 中文 T5 提示词优化版本
            prompts = [
                # 版本 1：学术论文专用（推荐）
                f"总结以下文本的核心内容，包括研究目的、方法和主要发现，用{num_sentences}句中文输出：\n{text}",
                
                # 版本 2：简洁直接型
                f"请概括以下内容，生成{num_sentences}句摘要：\n{text}",
                
                # 版本 3：详细要求型
                f"阅读以下学术论文片段，生成{num_sentences}句摘要，突出研究贡献：\n{text}"
            ]
            # 根据模型名称选择
            if 'cluecorpussmall' in self.model_name.lower():
                return prompts[0]  # 使用详细型
            else:
                return prompts[1]  # 使用简洁型
        else:
            # 英文 T5 提示词
            return f"summarize in {num_sentences} sentences: {text}"
    
    def _detect_language(self, text: str) -> str:
        """
        根据输入文本检测语言
        :param text: 输入文本
        :return: 语言代码 ('zh' 或 'en')
        """
        # 统计中文字符数量
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        
        # 如果中文比例超过 50%，判定为中文
        if len(text) > 0 and chinese_chars / len(text) > 0.5:
            return 'zh'
        else:
            return 'en'
    
    def summarize(self, text: str, 
                  max_length: int = 150,
                  min_length: int = 30,
                  num_sentences: int = 3) -> Tuple[str, float]:
        """
        使用 T5 生成摘要
        :param text: 输入文本
        :param max_length: 最大长度
        :param min_length: 最小长度
        :param num_sentences: 目标句子数
        :return: (摘要文本，置信度)
        """
        if not self.model:
            # 如果模型未加载，根据语言重新初始化
            if self.language == 'auto':
                detected_lang = self._detect_language(text)
                print(f"检测到输入文本为 {detected_lang} 文，正在加载对应模型...")
                self.model_name = self._get_default_model(detected_lang)
                try:
                    self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                    self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
                    self.model.to(self.device)
                    self.model.eval()
                    print(f"✓ 成功加载 {self.model_name} 模型")
                except Exception as e:
                    print(f"警告：T5 模型加载失败：{e}")
                    return "[错误] T5 模型未加载", 0.0
            else:
                return "[错误] T5 模型未加载", 0.0
        
        try:
            # 检查文本是否包含有效内容
            if len(text.strip()) < 50:
                return "[错误] 文本太短，无法生成有意义的摘要", 0.0
            
            # 检查是否有大量非中英文字符（可能是乱码）
            valid_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff' or c.isalnum() or c in '，。、；：？！')
            if valid_chars / len(text) < 0.5:  # 少于 50% 是有效字符
                print("⚠ 警告：文本质量较差，可能影响摘要效果")
            
            # 检测语言并使用优化的提示词，传入实际的 num_sentences 参数
            detected_lang = 'zh' if self.language == 'auto' else self.language
            if detected_lang == 'auto':
                detected_lang = self._detect_language(text)
            
            input_text = self._get_t5_prompt(text, detected_lang, num_sentences)
            print(f"💡 T5 使用提示词类型：{'中文' if detected_lang == 'zh' else '英文'} - {self.model_name.split('/')[-1]} (目标句子数：{num_sentences})")
            
            # 编码
            inputs = self.tokenizer.encode(
                input_text, 
                return_tensors="pt", 
                truncation=True, 
                max_length=512
            ).to(self.device)
            
            # 检查编码结果
            if inputs.shape[1] < 10:
                return "[错误] 文本编码后太短", 0.0
            
            # 生成
            outputs = self.model.generate(
                inputs,
                max_length=max_length,
                min_length=min_length,
                length_penalty=2.0,
                num_beams=4,
                early_stopping=True,
                no_repeat_ngram_size=3,
                do_sample=True,  # 使用采样增加多样性
                temperature=0.7  # 温度参数
            )
            
            # 解码
            summary = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # 验证生成的摘要质量
            if self._is_invalid_summary(summary):
                print("⚠ 检测到生成的摘要质量不佳")
                print("💡 建议：使用抽取式方法获得更好的效果\n")
                return "[警告] 生成的摘要质量不佳", 0.2
            
            confidence = min(1.0, len(summary) / max_length)
            
            return summary, confidence
            
        except Exception as e:
            return f"[错误] T5 生成失败：{e}", 0.0
    
    def _is_invalid_summary(self, summary: str) -> bool:
        """
        检测生成的摘要是否无效（乱码、符号等）
        :param summary: 生成的摘要
        :return: 是否无效
        """
        if not summary or len(summary.strip()) < 10:
            return True
        
        # 统计有效字符比例
        clean_summary = summary.strip()
        valid_chars = sum(1 for c in clean_summary 
                         if '\u4e00' <= c <= '\u9fff'  # 中文
                         or c.isalnum()  # 字母数字
                         or c in '，。、；：？！,.!? ')  # 标点
        
        # 如果有效字符少于 70%，认为是乱码
        if valid_chars / len(clean_summary) < 0.7:
            return True
        
        # 检查是否全是重复符号
        if len(set(clean_summary)) < 5:
            return True
        
        # 检查是否包含 T5 的特殊 token（如 <extra_id_0> 或 extra0 等）
        import re
        # 检测标准格式的特殊 token
        special_tokens1 = re.findall(r'<extra_id_\d+>', clean_summary)
        # 检测简化格式的特殊 token（如 extra0, extra1 等）
        special_tokens2 = re.findall(r'extra\d+', clean_summary)
        total_special_tokens = len(special_tokens1) + len(special_tokens2)
        
        if total_special_tokens > 2:  # 超过 2 个特殊 token 判定为无效
            print(f"⚠ 检测到 T5 特殊 token: {total_special_tokens} 个")
            return True
        
        return False


class SummarizationModelSelector:
    """摘要模型选择器"""
    
    @staticmethod
    def get_summarizer(method: str = 'bert', language: str = 'zh'):
        """
        获取摘要生成器
        :param method: 方法 ('bert', 't5', 'textrank', 'tfidf')
        :param language: 语言 ('zh', 'en')
        :return: 摘要生成器实例
        """
        if method.lower() == 'bert':
            return BertSummarizer(language=language)
        elif method.lower() == 't5':
            return T5Summarizer(language=language)
        elif method.lower() in ['textrank', 'tfidf']:
            # 从 summarization.py 导入
            from summarization import SummarizerFactory
            return SummarizerFactory.get_summarizer(method)
        else:
            raise ValueError(f"不支持的方法：{method}")


# 测试代码
if __name__ == '__main__':
    sample_text = """
    深度学习是机器学习的一个分支，它通过多层神经网络来学习数据的层次化表示。
    近年来，深度学习在计算机视觉、自然语言处理等领域取得了显著的成果。
    卷积神经网络（CNN）和循环神经网络（RNN）是两种常用的深度学习模型。
    """
    
    print("=" * 60)
    print("测试 BERT 生成式摘要")
    print("=" * 60)
    
    # 测试 BERT
    bert_summarizer = BertSummarizer(language='zh')
    summary, conf = bert_summarizer.summarize(sample_text, max_length=100)
    print(f"\nBERT 摘要：{summary}")
    print(f"置信度：{conf:.2f}")
    
    print("\n" + "=" * 60)
    print("测试 T5 摘要")
    print("=" * 60)
    
    # 测试 T5
    t5_summarizer = T5Summarizer()
    summary_t5, conf_t5 = t5_summarizer.summarize(sample_text, max_length=100)
    print(f"\nT5 摘要：{summary_t5}")
    print(f"置信度：{conf_t5:.2f}")
