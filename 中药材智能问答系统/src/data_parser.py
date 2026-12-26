"""
数据解析模块
解析Markdown文件中的YAML元数据和正文内容
"""
import os
import re
import sys
import yaml
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd
from tqdm import tqdm

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))
from config import DATA_DIR, PROCESSED_DATA_DIR, CATEGORY_MAPPING


class DataParser:
    """中医古籍数据解析器"""
    
    def __init__(self, data_dir: str = DATA_DIR):
        self.data_dir = Path(data_dir)
        self.books_data = []
        
    def parse_front_matter(self, content: str) -> Optional[Dict]:
        """解析YAML front-matter元数据"""
        try:
            # 匹配YAML front-matter（---之间的内容）
            match = re.match(r'^---\n(.*?)\n---\n', content, re.DOTALL)
            if match:
                yaml_content = match.group(1)
                metadata = yaml.safe_load(yaml_content)
                return metadata
            return None
        except Exception as e:
            print(f"解析元数据失败: {e}")
            return None
    
    def parse_txt_filename(self, filename: str) -> Dict:
        """解析TXT文件名提取信息
        格式: 编号-书名.txt 例如: 030-本草纲目别名录.txt
        """
        pattern = r'(\d+)-(.*?)(?:\.txt)?$'
        match = re.match(pattern, filename)
            
        if match:
            return {
                'code': match.group(1),
                'title': match.group(2),
                'category': 'unknown',
                'volume': None,
                'author': None,
                'era': None
            }
        return {}
        
    def parse_filename(self, filename: str) -> Dict:
        """解析文件名提取信息"""
        # 处理TXT文件
        if filename.endswith('.txt'):
            return self.parse_txt_filename(filename)
            
        # 处理MD文件
        # 文件名格式: (编号).类别.《书名》(卷数).作者.朝代.md
        pattern = r'\(([\d.-]+)\)\.(.*?)\.《([^》]+)》(?:\(([^)]+)\))?\.(.*?)\.(.*?)\.md'
        match = re.match(pattern, filename)
            
        if match:
            return {
                'code': match.group(1),
                'category': match.group(2),
                'title': match.group(3),
                'volume': match.group(4) if match.group(4) else None,
                'author': match.group(5),
                'era': match.group(6)
            }
        return {}
    
    def extract_content_sections(self, content: str) -> List[Dict]:
        """提取正文内容的章节结构"""
        sections = []
        current_section = {'level': 0, 'title': '', 'content': ''}
        
        lines = content.split('\n')
        for line in lines:
            # 检测标题级别
            heading_match = re.match(r'^(#{1,6})\s+(.+)', line)
            if heading_match:
                # 保存之前的章节
                if current_section['content'].strip():
                    sections.append(current_section.copy())
                
                level = len(heading_match.group(1))
                title = heading_match.group(2)
                current_section = {'level': level, 'title': title, 'content': ''}
            else:
                current_section['content'] += line + '\n'
        
        # 保存最后一个章节
        if current_section['content'].strip():
            sections.append(current_section)
        
        return sections
    
    def parse_single_file(self, filepath: Path) -> Optional[Dict]:
        """解析单个文件"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析元数据
            metadata = None
            body_content = content
            
            # 只处理MD文件的front-matter
            if filepath.suffix == '.md':
                metadata = self.parse_front_matter(content)
                # 提取正文（去除front-matter）
                body_content = re.sub(r'^---\n.*?\n---\n', '', content, flags=re.DOTALL)
            
            # 解析文件名
            filename_info = self.parse_filename(filepath.name)
            
            # 提取章节结构
            sections = self.extract_content_sections(body_content)
            
            return {
                'filepath': str(filepath),
                'filename': filepath.name,
                'file_type': filepath.suffix,
                'metadata': metadata,
                'filename_info': filename_info,
                'body_content': body_content,
                'sections': sections,
                'word_count': len(body_content)
            }
            
        except Exception as e:
            print(f"解析文件失败 {filepath.name}: {e}")
            return None
    
    def parse_all_files(self, category_filter: Optional[List[str]] = None) -> List[Dict]:
        """解析所有书籍文件
        
        Args:
            category_filter: 筛选特定类别，如['6', '7']表示只解析本草和方书
        """
        print(f"开始解析数据目录: {self.data_dir}")
        
        # 获取所有Markdown和TXT文件
        md_files = list(self.data_dir.glob('*.md'))
        txt_files = list(self.data_dir.glob('*.txt'))
        all_files = md_files + txt_files
        
        print(f"MD文件数: {len(md_files)}")
        print(f"TXT文件数: {len(txt_files)}")
        print(f"总文件数: {len(all_files)}")
        
        # 如果指定了类别过滤
        if category_filter:
            filtered_files = []
            for f in all_files:
                filename_info = self.parse_filename(f.name)
                if filename_info:
                    code = filename_info.get('code', '')
                    # 对于MD文件，code可能包含主类别（如"6.1.1-02438.3"）
                    # 对于TXT文件，需要根据书名判断或全部包含
                    if f.suffix == '.md':
                        main_category = code.split('-')[0].split('.')[0]
                        if main_category in category_filter:
                            filtered_files.append(f)
                    else:
                        # TXT文件暂时全部包含，或者根据编号范围判断
                        filtered_files.append(f)
            all_files = filtered_files
            print(f"筛选后文件数: {len(all_files)}")
        
        # 解析所有文件
        for filepath in tqdm(all_files, desc="解析进度"):
            book_data = self.parse_single_file(filepath)
            if book_data:
                self.books_data.append(book_data)
        
        print(f"\n✅ 成功解析 {len(self.books_data)} 个文件")
        return self.books_data
    
    def save_to_csv(self, output_dir: str = None):
        """将解析结果保存为CSV"""
        if output_dir is None:
            output_dir = PROCESSED_DATA_DIR
        
        os.makedirs(output_dir, exist_ok=True)
        
        # 创建扁平化的DataFrame
        records = []
        for book in self.books_data:
            record = {
                'filepath': book['filepath'],
                'filename': book['filename'],
                'file_type': book.get('file_type', ''),
                'code': book['filename_info'].get('code', ''),
                'category': book['filename_info'].get('category', ''),
                'title': book['filename_info'].get('title', '') or (book['metadata'].get('title', '') if book['metadata'] else ''),
                'volume': book['filename_info'].get('volume', ''),
                'author': book['filename_info'].get('author', '') or (book['metadata'].get('author', '') if book['metadata'] else ''),
                'era': book['filename_info'].get('era', '') or (book['metadata'].get('era', '') if book['metadata'] else ''),
                'metadata_category': book['metadata'].get('category', '') if book['metadata'] else '',
                'word_count': book['word_count'],
                'section_count': len(book['sections'])
            }
            records.append(record)
        
        df = pd.DataFrame(records)
        output_path = os.path.join(output_dir, 'books_metadata.csv')
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"✅ 元数据已保存至: {output_path}")
        
        return df
    
    def get_statistics(self):
        """获取数据统计信息"""
        if not self.books_data:
            print("暂无数据")
            return
        
        print("\n" + "="*50)
        print("数据统计")
        print("="*50)
        print(f"总文件数: {len(self.books_data)}")
        
        # 按类别统计
        category_count = {}
        for book in self.books_data:
            code = book['filename_info'].get('code', '')
            file_type = book.get('file_type', '')
            
            if code:
                if file_type == '.md':
                    # MD文件有明确的分类编码
                    main_category = code.split('-')[0].split('.')[0]
                    category_name = CATEGORY_MAPPING.get(main_category, main_category)
                else:
                    # TXT文件统一标记
                    category_name = '其他(txt)'
                
                category_count[category_name] = category_count.get(category_name, 0) + 1
        
        print("\n类别分布:")
        for cat, count in sorted(category_count.items()):
            print(f"  {cat}: {count} 本")
        
        # 总字数统计
        total_words = sum(book['word_count'] for book in self.books_data)
        print(f"\n总字数: {total_words:,}")
        print("="*50)


def main():
    """主函数"""
    parser = DataParser()
    
    # 解析所有文件
    # parser.parse_all_files()
    
    # 或者只解析本草类(6)和方书类(7)
    parser.parse_all_files(category_filter=['6', '7'])
    
    # 获取统计信息
    parser.get_statistics()
    
    # 保存为CSV
    df = parser.save_to_csv()
    
    print("\n预览数据:")
    print(df.head())


if __name__ == "__main__":
    main()
