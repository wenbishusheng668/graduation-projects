"""
结果导出与对比模块
支持导出为 Word/TXT 格式，以及自动生成结果与人工摘要的对比
"""

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from typing import List, Tuple, Dict
import json
import os
from datetime import datetime


class ResultExporter:
    """结果导出器"""
    
    @staticmethod
    def export_to_txt(results: Dict, output_path: str):
        """
        导出结果为 TXT 格式
        :param results: 结果字典
        :param output_path: 输出路径
        """
        try:
            # ========== 调试打印：检查数据结构 ==========
            print(f"\n🔍 [导出] 准备导出数据...")
            print(f"   results 类型：{type(results)}")
            print(f"   results 键：{list(results.keys()) if isinstance(results, dict) else 'N/A'}")
            stats = results.get('stats', {})
            print(f"   stats 内容：{stats}")
            print(f"   original_length: {stats.get('original_length', 'N/A')}")
            print(f"   summary_length: {stats.get('summary_length', 'N/A')}")
            print(f"   compression_ratio: {stats.get('compression_ratio', 'N/A')}\n")
            # ===========================================
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("学术论文摘要生成与关键词提取结果\n")
                f.write("=" * 80 + "\n\n")
                
                # 基本信息
                f.write(f"处理时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                stats = results.get('stats', {})
                original_length = stats.get('original_length', len(results.get('original_text', '')))
                summary_length = stats.get('summary_length', len(results.get('summary', '')))
                compression_ratio = stats.get('compression_ratio', 0)
                
                f.write(f"原文长度：{original_length} 字符\n")
                f.write(f"摘要长度：{summary_length} 字符\n")
                f.write(f"压缩比：{compression_ratio*100:.1f}%\n\n")
                
                # 摘要内容
                f.write("-" * 80 + "\n")
                f.write("【摘要内容】\n")
                f.write("-" * 80 + "\n")
                f.write(results.get('summary', '') + "\n\n")
                
                # 关键词
                f.write("-" * 80 + "\n")
                f.write("【关键词】\n")
                f.write("-" * 80 + "\n")
                keywords = results.get('keywords', [])
                for word, score in keywords:
                    f.write(f"{word}: {score:.4f}\n")
                f.write("\n")
                
                # 统计信息
                f.write("-" * 80 + "\n")
                f.write("【统计信息】\n")
                f.write("-" * 80 + "\n")
                stats = results.get('stats', {})
                f.write(f"总词数：{stats.get('total_words', 0)}\n")
                f.write(f"不重复词语：{stats.get('unique_words', 0)}\n")
                f.write(f"过滤后词数：{stats.get('filtered_words', 0)}\n")
                
                print(f"✓ TXT 文件已保存：{output_path}")
        
        except Exception as e:
            print(f"✗ 导出失败：{e}")
            raise
    
    @staticmethod
    def export_to_word(results: Dict, output_path: str):
        """
        导出结果为 Word 格式
        :param results: 结果字典
        :param output_path: 输出路径
        """
        try:
            # ========== 调试打印：检查数据结构 ==========
            print(f"\n🔍 [导出] 准备导出 Word...")
            print(f"   results 类型：{type(results)}")
            print(f"   results 键：{list(results.keys()) if isinstance(results, dict) else 'N/A'}")
            stats = results.get('stats', {})
            print(f"   stats 内容：{stats}")
            print(f"   original_length: {stats.get('original_length', 'N/A')}")
            print(f"   summary_length: {stats.get('summary_length', 'N/A')}")
            print(f"   compression_ratio: {stats.get('compression_ratio', 'N/A')}\n")
            # ===========================================
            
            doc = Document()
            
            # 标题
            title = doc.add_heading('学术论文摘要生成结果', 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # 基本信息
            doc.add_heading('基本信息', level=1)
            p = doc.add_paragraph()
            stats = results.get('stats', {})
            original_length = stats.get('original_length', len(results.get('original_text', '')))
            summary_length = stats.get('summary_length', len(results.get('summary', '')))
            compression_ratio = stats.get('compression_ratio', 0)
            
            p.add_run(f"处理时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            p.add_run(f"原文长度：{original_length} 字符\n")
            p.add_run(f"摘要长度：{summary_length} 字符\n")
            p.add_run(f"压缩比：{compression_ratio*100:.1f}%")
            
            # 摘要内容
            doc.add_heading('摘要内容', level=1)
            summary_para = doc.add_paragraph()
            summary_para.add_run(results.get('summary', ''))
            
            # 关键词
            doc.add_heading('关键词', level=1)
            keywords = results.get('keywords', [])
            if keywords:
                table = doc.add_table(rows=1, cols=3)
                table.style = 'Table Grid'
                
                # 表头
                hdr_cells = table.rows[0].cells
                hdr_cells[0].text = '关键词'
                hdr_cells[1].text = '得分'
                hdr_cells[2].text = '排名'
                
                # 添加数据
                for idx, (word, score) in enumerate(keywords, 1):
                    row_cells = table.add_row().cells
                    row_cells[0].text = word
                    row_cells[1].text = f"{score:.4f}"
                    row_cells[2].text = str(idx)
            
            # 统计信息
            doc.add_heading('统计信息', level=1)
            stats = results.get('stats', {})
            stats_para = doc.add_paragraph()
            stats_para.add_run(f"总词数：{stats.get('total_words', 0)}\n")
            stats_para.add_run(f"不重复词语：{stats.get('unique_words', 0)}\n")
            stats_para.add_run(f"过滤后词数：{stats.get('filtered_words', 0)}\n")
            
            # 保存文档
            doc.save(output_path)
            print(f"✓ Word 文档已保存：{output_path}")
        
        except Exception as e:
            print(f"✗ Word 导出失败：{e}")
            raise
    
    @staticmethod
    def export_to_json(results: Dict, output_path: str):
        """
        导出结果为 JSON 格式
        :param results: 结果字典
        :param output_path: 输出路径
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"✓ JSON 文件已保存：{output_path}")
        except Exception as e:
            print(f"✗ JSON 导出失败：{e}")
            raise


class ResultComparator:
    """结果对比器"""
    
    @staticmethod
    def calculate_similarity(text1: str, text2: str) -> float:
        """
        计算两个文本的相似度（简单版本）
        :param text1: 文本 1
        :param text2: 文本 2
        :return: 相似度 (0-1)
        """
        # 使用 Jaccard 相似度
        set1 = set(text1.lower())
        set2 = set(text2.lower())
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    @staticmethod
    def compare_summaries(generated: str, reference: str) -> Dict:
        """
        对比生成的摘要和参考摘要
        :param generated: 生成的摘要
        :param reference: 参考摘要（人工摘要）
        :return: 对比结果
        """
        similarity = ResultComparator.calculate_similarity(generated, reference)
        
        # 长度对比
        gen_len = len(generated)
        ref_len = len(reference)
        length_ratio = gen_len / ref_len if ref_len > 0 else 0
        
        # 句子数对比
        gen_sentences = len([s for s in generated.split('。') if s.strip()])
        ref_sentences = len([s for s in reference.split('。') if s.strip()])
        
        return {
            'similarity': similarity,
            'generated_length': gen_len,
            'reference_length': ref_len,
            'length_ratio': length_ratio,
            'generated_sentences': gen_sentences,
            'reference_sentences': ref_sentences,
            'quality_score': similarity * 0.7 + min(1.0, length_ratio) * 0.3
        }
    
    @staticmethod
    def compare_keywords(generated: List[Tuple[str, float]], 
                        reference: List[str]) -> Dict:
        """
        对比生成的关键词和参考关键词
        :param generated: 生成的关键词列表 [(词，得分), ...]
        :param reference: 参考关键词列表 [词，...]
        """
        gen_words = set([word for word, _ in generated])
        ref_words = set(reference)
        
        # 计算精确率、召回率、F1 值
        correct = len(gen_words & ref_words)
        precision = correct / len(gen_words) if gen_words else 0
        recall = correct / len(ref_words) if ref_words else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
        
        # 找出匹配和不匹配的
        matched = list(gen_words & ref_words)
        missing = list(ref_words - gen_words)
        extra = list(gen_words - ref_words)
        
        return {
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'matched_keywords': matched,
            'missing_keywords': missing,
            'extra_keywords': extra,
            'total_generated': len(gen_words),
            'total_reference': len(ref_words)
        }
    
    @staticmethod
    def generate_comparison_report(summary_result: Dict,
                                  keyword_result: Dict) -> str:
        """
        生成对比报告
        :param summary_result: 摘要对比结果
        :param keyword_result: 关键词对比结果
        :return: 报告文本
        """
        report = []
        report.append("=" * 80)
        report.append("结果对比报告")
        report.append("=" * 80)
        
        # 摘要对比
        report.append("\n【摘要质量评估】")
        report.append(f"  相似度：{summary_result['similarity']*100:.1f}%")
        report.append(f"  长度比例：{summary_result['length_ratio']:.2f}")
        report.append(f"  质量得分：{summary_result['quality_score']*100:.1f}/100")
        
        # 关键词对比
        report.append("\n【关键词质量评估】")
        report.append(f"  精确率：{keyword_result['precision']*100:.1f}%")
        report.append(f"  召回率：{keyword_result['recall']*100:.1f}%")
        report.append(f"  F1 分数：{keyword_result['f1_score']*100:.1f}%")
        report.append(f"  匹配关键词：{', '.join(keyword_result['matched_keywords']) or '无'}")
        
        if keyword_result['missing_keywords']:
            report.append(f"  缺失关键词：{', '.join(keyword_result['missing_keywords'])}")
        
        if keyword_result['extra_keywords']:
            report.append(f"  额外关键词：{', '.join(keyword_result['extra_keywords'])}")
        
        report.append("\n" + "=" * 80)
        
        return "\n".join(report)


# 测试代码
if __name__ == '__main__':
    # 示例用法
    sample_results = {
        'summary': '这是一个测试摘要。深度学习很重要。',
        'keywords': [('深度学习', 0.95), ('神经网络', 0.87)],
        'original_length': 500,
        'summary_length': 100,
        'compression_ratio': 0.8,
        'stats': {
            'total_words': 200,
            'unique_words': 150,
            'filtered_words': 100
        }
    }
    
    exporter = ResultExporter()
    
    # 测试导出
    exporter.export_to_txt(sample_results, 'test_output.txt')
    exporter.export_to_word(sample_results, 'test_output.docx')
    exporter.export_to_json(sample_results, 'test_output.json')
    
    print("\n所有导出测试完成！")
