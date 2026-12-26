"""
知识抽取模块
从中医古籍中提取药材、方剂、症状等实体及关系
"""
import sys
import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import pandas as pd
from tqdm import tqdm

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent.parent))
from config import DATA_DIR


class KnowledgeExtractor:
    """中医知识抽取器"""
    
    def __init__(self):
        self.herbs = []  # 药材列表
        self.prescriptions = []  # 方剂列表
        self.symptoms = []  # 症状列表
        self.relationships = []  # 关系列表
        
        # 常见药性
        self.nature_patterns = ['寒', '热', '温', '凉', '平', '微温', '微寒', '大热', '大寒']
        # 常见药味
        self.flavor_patterns = ['甘', '苦', '辛', '酸', '咸', '涩', '淡']
        # 归经
        self.meridian_patterns = ['心', '肝', '脾', '肺', '肾', '胃', '胆', '大肠', '小肠', '膀胱', '三焦', '心包']
    
    def extract_herb_info_from_section(self, title: str, content: str, source_book: str = None) -> Optional[Dict]:
        """从章节中提取药材信息
        
        格式示例：
        <篇名>人参
        内容：味甘，微寒。主补五脏，安精神，定魂魄，止惊悸...
        """
        # 跳过书籍序言等非药材内容
        if any(skip in title for skip in ['序', '目录', '篇名', '神农本草经', '本草']):
            return None
        
        # 验证是否包含药材特征描述
        if not any(kw in content for kw in ['味', '主', '生']):
            return None
        
        herb_info = {
            'name': title.strip(),
            'nature': None,
            'flavor': None,
            'meridian': None,
            'efficacy': None,
            'indications': None,
            'toxicity': '无毒',
            'source_book': source_book
        }
        
        # 从内容中提取信息
        # 提取性味：如"味甘，微寒"或"味辛，温"
        flavor_nature_match = re.search(r'味([^，,]+)，([^。；]+)', content)
        if flavor_nature_match:
            herb_info['flavor'] = flavor_nature_match.group(1).strip()
            nature_text = flavor_nature_match.group(2).strip()
            # 识别药性
            for nature in self.nature_patterns:
                if nature in nature_text:
                    herb_info['nature'] = nature
                    break
        
        # 提取主治功效：如"主补五脏，安精神..."
        main_match = re.search(r'主([^。；]{5,100})', content)
        if main_match:
            herb_info['indications'] = main_match.group(1).strip()
        
        # 提取生长环境
        habitat_match = re.search(r'生([^。；]{2,50})', content)
        if habitat_match:
            habitat = habitat_match.group(1).strip()
            if '山' in habitat or '谷' in habitat or '水' in habitat:
                herb_info['efficacy'] = f'生于{habitat}'
        
        # 验证是否成功提取了关键信息（至少有味或主治）
        if herb_info['flavor'] or herb_info['indications']:
            return herb_info
        
        return None
    
    def extract_herbs_from_file(self, filepath: Path, book_title: str) -> List[Dict]:
        """从单个文件中提取药材"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            herbs_found = []
            
            # 使用正则提取<篇名>和<内容>格式
            pattern = r'<篇名>(.+?)\n+内容：(.+?)(?=\n\n<篇名>|\n\n\n|$)'
            matches = re.finditer(pattern, content, re.DOTALL)
            
            for match in matches:
                title = match.group(1).strip()
                body = match.group(2).strip()
                
                # 提取药材信息
                herb_info = self.extract_herb_info_from_section(title, body, book_title)
                if herb_info:
                    herbs_found.append(herb_info)
            
            return herbs_found
            
        except Exception as e:
            print(f"  ✗ 解析失败: {e}")
            return []
    
    def extract_symptoms_from_text(self, text: str) -> List[str]:
        """从文本中提取症状"""
        symptoms = []
        
        # 常见症状模式
        symptom_patterns = [
            r'([^\s，。；]{2,4}痛)',
            r'([^\s，。；]{2,4}虚)',
            r'([^\s，。；]{2,4}热)',
            r'([^\s，。；]{2,4}寒)',
            r'([^\s，。；]{2,4}胀)',
            r'([^\s，。；]{2,4}满)',
        ]
        
        for pattern in symptom_patterns:
            matches = re.findall(pattern, text)
            symptoms.extend(matches)
        
        return list(set(symptoms))  # 去重
    
    def extract_all_herbs(self, data_dir: str = None, limit: int = None) -> List[Dict]:
        """从所有文件中提取药材
        
        Args:
            data_dir: 数据目录
            limit: 限制处理文件数量（用于测试）
        """
        if data_dir is None:
            data_dir = DATA_DIR
        
        data_path = Path(data_dir)
        
        # 获取所有文件
        md_files = list(data_path.glob('*.md'))
        txt_files = list(data_path.glob('*.txt'))
        all_files = md_files + txt_files
        
        if limit:
            all_files = all_files[:limit]
        
        print(f"\n开始从 {len(all_files)} 个文件中提取药材知识...")
        
        for filepath in tqdm(all_files, desc="提取进度"):
            # 从文件名提取书名
            book_title = filepath.stem.split('-', 1)[-1] if '-' in filepath.stem else filepath.stem
            
            # 提取药材
            herbs = self.extract_herbs_from_file(filepath, book_title)
            self.herbs.extend(herbs)
        
        print(f"\n✅ 共提取 {len(self.herbs)} 个药材")
        return self.herbs
    
    def save_to_csv(self, output_dir: str = './data'):
        """保存抽取结果到CSV"""
        Path(output_dir).mkdir(exist_ok=True)
        
        # 保存药材
        if self.herbs:
            df_herbs = pd.DataFrame(self.herbs)
            df_herbs.to_csv(f'{output_dir}/extracted_herbs.csv', index=False, encoding='utf-8-sig')
            print(f"✅ 药材数据已保存: {output_dir}/extracted_herbs.csv ({len(self.herbs)}条)")
        
        # 保存方剂（如果有）
        if self.prescriptions:
            df_prescriptions = pd.DataFrame(self.prescriptions)
            df_prescriptions.to_csv(f'{output_dir}/extracted_prescriptions.csv', index=False, encoding='utf-8-sig')
            print(f"✅ 方剂数据已保存: {output_dir}/extracted_prescriptions.csv ({len(self.prescriptions)}条)")
        
        # 保存症状（如果有）
        if self.symptoms:
            df_symptoms = pd.DataFrame(self.symptoms, columns=['name'])
            df_symptoms.to_csv(f'{output_dir}/extracted_symptoms.csv', index=False, encoding='utf-8-sig')
            print(f"✅ 症状数据已保存: {output_dir}/extracted_symptoms.csv ({len(self.symptoms)}条)")
    
    def get_statistics(self):
        """获取统计信息"""
        print("\n" + "="*60)
        print("知识抽取统计")
        print("="*60)
        print(f"药材数量: {len(self.herbs)}")
        print(f"方剂数量: {len(self.prescriptions)}")
        print(f"症状数量: {len(self.symptoms)}")
        print(f"关系数量: {len(self.relationships)}")
        print("="*60)
        
        # 药材性味分布
        if self.herbs:
            nature_count = {}
            for herb in self.herbs:
                nature = herb.get('nature')
                if nature:
                    nature_count[nature] = nature_count.get(nature, 0) + 1
            
            print("\n药性分布:")
            for nature, count in sorted(nature_count.items(), key=lambda x: x[1], reverse=True)[:10]:
                print(f"  {nature}: {count}")


def main():
    """主函数"""
    extractor = KnowledgeExtractor()
    
    # 提取药材（先从少量文件测试）
    extractor.extract_all_herbs(limit=20)
    
    # 获取统计
    extractor.get_statistics()
    
    # 保存到CSV
    extractor.save_to_csv()
    
    # 显示提取的药材
    if extractor.herbs:
        print("\n提取的药材示例:")
        for i, herb in enumerate(extractor.herbs[:15], 1):
            print(f"\n{i}. {herb['name']}")
            print(f"   性: {herb.get('nature', '未知')}")
            print(f"   味: {herb.get('flavor', '未知')}")
            if herb.get('indications'):
                print(f"   主治: {herb['indications'][:60]}...")
            if herb.get('efficacy'):
                print(f"   功效: {herb['efficacy'][:60]}...")


if __name__ == "__main__":
    main()
