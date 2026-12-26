"""
PDF 文本提取模块
支持从 PDF 文件中提取学术论文文本
"""

import pdfplumber
import PyPDF2
from typing import Optional, List
import os


class PDFTextExtractor:
    """PDF 文本提取器"""
    
    def __init__(self):
        """初始化 PDF 提取器"""
        pass
    
    def extract_with_pdfplumber(self, pdf_path: str) -> str:
        """
        使用 pdfplumber 提取 PDF 文本（推荐，效果更好）
        :param pdf_path: PDF 文件路径
        :return: 提取的文本
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF 文件不存在：{pdf_path}")
        
        text_parts = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                # 遍历所有页面
                for page_num, page in enumerate(pdf.pages, 1):
                    try:
                        text = page.extract_text()
                        if text:
                            text_parts.append(f"\n--- 第{page_num}页 ---\n")
                            text_parts.append(text)
                    except Exception as e:
                        print(f"警告：第{page_num}页提取失败：{e}")
                        continue
            
            return "\n".join(text_parts)
        
        except Exception as e:
            raise Exception(f"PDF 提取失败：{e}")
    
    def extract_with_pypdf2(self, pdf_path: str) -> str:
        """
        使用 PyPDF2 提取 PDF 文本（备选方案）
        :param pdf_path: PDF 文件路径
        :return: 提取的文本
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF 文件不存在：{pdf_path}")
        
        text_parts = []
        
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                # 遍历所有页面
                for page_num, page in enumerate(reader.pages, 1):
                    try:
                        text = page.extract_text()
                        if text:
                            text_parts.append(f"\n--- 第{page_num}页 ---\n")
                            text_parts.append(text)
                    except Exception as e:
                        print(f"警告：第{page_num}页提取失败：{e}")
                        continue
            
            return "\n".join(text_parts)
        
        except Exception as e:
            raise Exception(f"PDF 提取失败：{e}")
    
    def extract(self, pdf_path: str, method: str = 'pdfplumber') -> str:
        """
        提取 PDF 文本（自动选择方法）
        :param pdf_path: PDF 文件路径
        :param method: 提取方法 ('pdfplumber' 或 'pypdf2')
        :return: 提取的文本
        """
        if method.lower() == 'pdfplumber':
            return self.extract_with_pdfplumber(pdf_path)
        elif method.lower() == 'pypdf2':
            return self.extract_with_pypdf2(pdf_path)
        else:
            # 默认使用 pdfplumber
            try:
                return self.extract_with_pdfplumber(pdf_path)
            except Exception:
                print("pdfplumber 提取失败，尝试使用 PyPDF2...")
                return self.extract_with_pypdf2(pdf_path)
    
    def get_page_count(self, pdf_path: str) -> int:
        """
        获取 PDF 页数
        :param pdf_path: PDF 文件路径
        :return: 页数
        """
        try:
            with pdfplumber.open(pdf_path) as pdf:
                return len(pdf.pages)
        except:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                return len(reader.pages)
    
    def extract_metadata(self, pdf_path: str) -> dict:
        """
        提取 PDF 元数据
        :param pdf_path: PDF 文件路径
        :return: 元数据字典
        """
        metadata = {}
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                if pdf.metadata:
                    metadata['title'] = pdf.metadata.get('Title', '')
                    metadata['author'] = pdf.metadata.get('Author', '')
                    metadata['subject'] = pdf.metadata.get('Subject', '')
                    metadata['keywords'] = pdf.metadata.get('Keywords', '')
                    metadata['creator'] = pdf.metadata.get('Creator', '')
                    metadata['producer'] = pdf.metadata.get('Producer', '')
                    metadata['creation_date'] = pdf.metadata.get('CreationDate', '')
        except:
            pass
        
        return metadata


class TextFileLoader:
    """文本文件加载器"""
    
    @staticmethod
    def load_text_file(file_path: str) -> str:
        """
        加载文本文件
        :param file_path: 文件路径
        :return: 文本内容
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在：{file_path}")
        
        # 支持的编码格式
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        
        raise Exception(f"无法解码文件，请尝试其他编码格式")


# 测试代码
if __name__ == '__main__':
    # 示例用法
    extractor = PDFTextExtractor()
    
    # 如果有 PDF 文件，可以测试
    print("PDF 文本提取模块已就绪")
    print("\n支持的文件格式:")
    print("  - PDF (使用 pdfplumber 或 PyPDF2)")
    print("  - TXT (使用 TextFileLoader)")
    print("\n示例用法:")
    print("  extractor = PDFTextExtractor()")
    print("  text = extractor.extract('paper.pdf')")
