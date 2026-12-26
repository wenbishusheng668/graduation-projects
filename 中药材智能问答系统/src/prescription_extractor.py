"""
方剂抽取模块
从中医方书中提取方剂及其组成的药材信息
"""
import re
import sys
from pathlib import Path
from typing import List, Dict, Optional
import pandas as pd
from tqdm import tqdm

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))
from config import DATA_DIR, CATEGORY_MAPPING


class PrescriptionExtractor:
    """方剂抽取器"""
    
    def __init__(self):
        # 方书类别
        self.prescription_categories = ['7', '8']  # 方书、医案
        
        # 常见方剂名称模式
        self.prescription_patterns = [
            r'([一二三四五六七八九十百千万]+[味汤散丸膏丹饮汁露酒浆])',
            r'((?:加减|加味|新加|化裁|合)?[^\s，,]{2,6}(?:汤|散|丸|膏|丹|饮|汁|露|酒|浆))',
        ]
        
        # 药材关键词（用于识别方剂组成中的药材）
        self.herb_indicators = [
            '各', '钱', '两', '分', '克', '斤', '枚', '个', '片', '段',
            '去心', '去皮', '炙', '炒', '炮', '洗', '浸', '熬'
        ]
    
    def extract_prescriptions_from_file(self, filepath: Path, book_title: str) -> List[Dict]:
        """从文件中提取方剂信息
        
        Args:
            filepath: 文件路径
            book_title: 书籍标题
            
        Returns:
            方剂列表
        """
        prescriptions = []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 尝试不同的格式
            if '<篇名>' in content:
                prescriptions.extend(self._extract_from_tagged_format(content, book_title))
            else:
                prescriptions.extend(self._extract_from_text_format(content, book_title))
                
        except Exception as e:
            print(f"⚠️ 处理文件失败 {filepath.name}: {e}")
        
        return prescriptions
    
    def _extract_from_tagged_format(self, content: str, book_title: str) -> List[Dict]:
        """从<篇名>格式中提取方剂
        
        格式示例：
        <篇名>四君子汤
        内容：人参一钱，白术一钱，茯苓一钱，甘草五分。水煎服。
        """
        prescriptions = []
        
        # 匹配方剂章节
        pattern = r'<篇名>(.+?(?:汤|散|丸|膏|丹|饮))\n+内容：(.+?)(?=\n\n<篇名>|$)'
        matches = re.finditer(pattern, content, re.DOTALL)
        
        for match in matches:
            title = match.group(1).strip()
            text = match.group(2).strip()
            
            # 验证是否为方剂（包含剂量单位或药材分隔符）
            if self._is_prescription(text):
                prescription = self._parse_prescription(title, text, book_title)
                if prescription:
                    prescriptions.append(prescription)
        
        return prescriptions
    
    def _extract_from_text_format(self, content: str, book_title: str) -> List[Dict]:
        """从普通文本格式中提取方剂"""
        prescriptions = []
        
        # 查找方剂名称
        for pattern in self.prescription_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                name = match.group(1)
                # 获取上下文
                start = max(0, match.start() - 50)
                end = min(len(content), match.end() + 200)
                context = content[start:end]
                
                if self._is_prescription(context):
                    prescription = self._parse_prescription(name, context, book_title)
                    if prescription and len(prescription['herbs']) > 0:
                        prescriptions.append(prescription)
        
        return prescriptions
    
    def _is_prescription(self, text: str) -> bool:
        """判断文本是否为方剂描述
        
        方剂特征：
        1. 包含剂量单位（钱、两、分等）
        2. 包含多个药材（用逗号分隔）
        3. 包含煎服方法
        """
        # 检查是否包含剂量单位
        has_dosage = any(unit in text for unit in ['钱', '两', '分', '克', '斤'])
        
        # 检查是否包含多个成分（至少有2个逗号分隔的部分）
        parts = [p.strip() for p in re.split(r'[，,;；]', text) if p.strip()]
        has_multiple_parts = len(parts) >= 2
        
        # 检查是否包含煎服说明
        has_preparation = any(kw in text for kw in ['煎', '服', '煮', '温', '下'])
        
        return has_dosage or (has_multiple_parts and has_preparation)
    
    def _parse_prescription(self, name: str, text: str, book_title: str) -> Optional[Dict]:
        """解析方剂内容
        
        Args:
            name: 方剂名称
            text: 方剂文本
            book_title: 来源书籍
            
        Returns:
            方剂字典
        """
        prescription = {
            'name': name,
            'herbs': [],
            'dosage': None,
            'preparation': None,
            'indications': None,
            'source_book': book_title
        }
        
        # 提取药材组成
        herbs = self._extract_herbs_from_prescription(text)
        prescription['herbs'] = herbs
        
        # 提取煎服方法
        prep_match = re.search(r'(?:水|酒|醋)?煎[至服温下]{1,3}|研末|为丸|为散', text)
        if prep_match:
            prescription['preparation'] = prep_match.group(0)
        
        # 提取主治
        indication_match = re.search(r'主(?:治)?[：:]?([^。；]{5,50})', text)
        if indication_match:
            prescription['indications'] = indication_match.group(1).strip()
        
        # 只保留有药材的方剂
        if not herbs:
            return None
        
        return prescription
    
    def _extract_herbs_from_prescription(self, text: str) -> List[Dict]:
        """从方剂文本中提取药材组成
        
        Args:
            text: 方剂文本
            
        Returns:
            药材列表 [{'name': '人参', 'dosage': '一钱'}, ...]
        """
        herbs = []
        
        # 分割药材（按逗号、顿号分隔）
        parts = re.split(r'[，,;；]', text)
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            # 尝试提取药材名和剂量
            herb_info = self._parse_herb_in_prescription(part)
            if herb_info:
                herbs.append(herb_info)
        
        return herbs
    
    def _parse_herb_in_prescription(self, text: str) -> Optional[Dict]:
        """解析方剂中的单个药材
        
        Args:
            text: 药材文本（如"人参一钱"）
            
        Returns:
            {'name': '人参', 'dosage': '一钱'} 或 None
        """
        # 匹配模式：药材名 + 剂量
        # 例如：人参一钱、白术三钱、甘草五分
        
        # 模式1：药材名 + 数字 + 单位
        pattern1 = r'^([^\d钱两分克斤，,;；]{1,6})([\d一二三四五六七八九十百千万]+[钱两分克斤])'
        match1 = re.search(pattern1, text)
        
        if match1:
            return {
                'name': match1.group(1).strip(),
                'dosage': match1.group(2).strip()
            }
        
        # 模式2：药材名 + 各 + 剂量
        pattern2 = r'^([^\d钱两分克斤，,;；]{1,6})各([\d一二三四五六七八九十百千万]+[钱两分克斤])'
        match2 = re.search(pattern2, text)
        
        if match2:
            return {
                'name': match2.group(1).strip(),
                'dosage': match2.group(2).strip()
            }
        
        # 模式3：只有药材名（无剂量）
        pattern3 = r'^([^\d钱两分克斤，,;；]{2,6})$'
        match3 = re.search(pattern3, text.strip())
        
        if match3:
            herb_name = match3.group(1).strip()
            # 过滤掉非药材词汇
            if not any(kw in herb_name for kw in ['水', '煎', '服', '主', '治']):
                return {
                    'name': herb_name,
                    'dosage': None
                }
        
        return None
    
    def extract_all_prescriptions(self, limit_files: int = None) -> pd.DataFrame:
        """从所有方书中提取方剂
        
        Args:
            limit_files: 限制处理的文件数量（用于测试）
            
        Returns:
            方剂DataFrame
        """
        all_prescriptions = []
        
        # 获取数据目录
        books_dir = Path(DATA_DIR)
        
        if not books_dir.exists():
            print(f"⚠️ 数据目录不存在: {books_dir}")
            return pd.DataFrame()
        
        # 收集所有文件
        txt_files = list(books_dir.glob('*.txt'))
        md_files = list(books_dir.glob('*.md'))
        all_files = txt_files + md_files
        
        # 过滤出方书类文件（文件名以7.或05-120开头的为方书）
        prescription_files = []
        for filepath in all_files:
            filename = filepath.name
            # 方书特征：文件名包含特定编号范围
            # 059-太平惠民和剂局方.txt 到 122-医方简义.txt
            if any(filename.startswith(f'{i:03d}-') for i in range(59, 123)):
                prescription_files.append(filepath)
            # 或者文件名以 (7. 开头
            elif filename.startswith('(7.'):
                prescription_files.append(filepath)
        
        print(f"📚 找到 {len(prescription_files)} 个方书文件")
        
        if limit_files:
            prescription_files = prescription_files[:limit_files]
        
        print(f"🔍 开始从 {len(prescription_files)} 个文件中提取方剂...")
        
        # 处理每个文件
        for filepath in tqdm(prescription_files, desc="提取方剂"):
            # 从文件名中获取书籍标题
            book_title = filepath.stem.split('-', 1)[-1] if '-' in filepath.stem else filepath.stem
            book_title = book_title.replace('《', '').replace('》', '').split('.')[0]
            
            prescriptions = self.extract_prescriptions_from_file(filepath, book_title)
            all_prescriptions.extend(prescriptions)
        
        print(f"✅ 共提取 {len(all_prescriptions)} 个方剂")
        
        # 转换为DataFrame
        df = pd.DataFrame(all_prescriptions)
        
        if not df.empty:
            # 展开herbs列
            df['herb_count'] = df['herbs'].apply(len)
            df['herb_names'] = df['herbs'].apply(lambda x: [h['name'] for h in x])
        
        return df
    
    def save_to_csv(self, df: pd.DataFrame, output_path: str = './data/extracted_prescriptions.csv'):
        """保存方剂数据到CSV
        
        Args:
            df: 方剂DataFrame
            output_path: 输出路径
        """
        if df.empty:
            print("⚠️ 没有数据可保存")
            return
        
        # 保存前将herbs列转换为字符串
        df_copy = df.copy()
        df_copy['herbs'] = df_copy['herbs'].apply(lambda x: str(x))
        df_copy['herb_names'] = df_copy['herb_names'].apply(lambda x: ','.join(x) if isinstance(x, list) else x)
        
        df_copy.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"💾 方剂数据已保存到: {output_path}")
        print(f"   共 {len(df_copy)} 个方剂")


def main():
    """主函数"""
    extractor = PrescriptionExtractor()
    
    # 提取方剂（先测试少量文件）
    print("="*70)
    print("从方书中提取方剂数据")
    print("="*70)
    
    df = extractor.extract_all_prescriptions(limit_files=50)
    
    if not df.empty:
        print("\n前5个方剂示例:")
        for idx, row in df.head().iterrows():
            print(f"\n【{row['name']}】")
            print(f"  药材: {', '.join(row['herb_names'])}")
            if row.get('preparation'):
                print(f"  煎服法: {row['preparation']}")
            if row.get('indications'):
                print(f"  主治: {row['indications']}")
            print(f"  来源: {row['source_book']}")
        
        # 保存数据
        extractor.save_to_csv(df)
    else:
        print("\n⚠️ 未提取到方剂数据，可能需要调整抽取规则")


if __name__ == "__main__":
    main()
