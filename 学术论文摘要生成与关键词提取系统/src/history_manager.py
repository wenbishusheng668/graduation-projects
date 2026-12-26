"""
历史记录管理模块
支持保存、加载和管理论文处理历史
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional


class HistoryManager:
    """历史记录管理器"""
    
    def __init__(self, history_file: str = "history.json"):
        """
        初始化历史记录管理器
        :param history_file: 历史记录文件路径
        """
        self.history_file = history_file
        self.history: List[Dict] = []
        self.load_history()
    
    def load_history(self):
        """从文件加载历史记录"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
                print(f"✓ 已加载 {len(self.history)} 条历史记录")
            else:
                self.history = []
                print("ℹ 未发现历史记录文件，将创建新文件")
        except Exception as e:
            print(f"⚠ 加载历史记录失败：{e}")
            self.history = []
    
    def save_history(self):
        """保存历史记录到文件"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            print(f"✓ 已保存 {len(self.history)} 条历史记录")
        except Exception as e:
            print(f"✗ 保存历史记录失败：{e}")
    
    def add_record(self, record: Dict):
        """
        添加处理记录
        :param record: 处理记录字典
        """
        # 添加时间戳
        record['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 添加到历史记录列表
        self.history.insert(0, record)  # 新记录插入开头
        
        # 限制历史记录数量（最多 50 条）
        if len(self.history) > 50:
            self.history = self.history[:50]
        
        # 立即保存到文件
        self.save_history()
    
    def get_all_records(self) -> List[Dict]:
        """获取所有历史记录"""
        return self.history
    
    def get_recent_records(self, limit: int = 10) -> List[Dict]:
        """获取最近的记录"""
        return self.history[:limit]
    
    def delete_record(self, index: int) -> bool:
        """
        删除指定记录
        :param index: 记录索引
        :return: 是否成功删除
        """
        if 0 <= index < len(self.history):
            del self.history[index]
            self.save_history()
            return True
        return False
    
    def clear_history(self):
        """清空历史记录"""
        self.history = []
        if os.path.exists(self.history_file):
            os.remove(self.history_file)
        print("✓ 历史记录已清空")
    
    def get_record(self, index: int) -> Optional[Dict]:
        """
        获取单条记录
        :param index: 记录索引
        :return: 记录字典，如果不存在则返回 None
        """
        if 0 <= index < len(self.history):
            return self.history[index]
        return None
    
    def search_records(self, keyword: str) -> List[Dict]:
        """
        搜索包含关键词的记录
        :param keyword: 搜索关键词
        :return: 匹配的记录列表
        """
        keyword = keyword.lower()
        matched = []
        for record in self.history:
            # 在文件名、摘要、关键词中搜索
            filename = record.get('filename', '').lower()
            summary = record.get('summary', '').lower()
            keywords = ' '.join([k for k, _ in record.get('keywords', [])]).lower()
            
            if keyword in filename or keyword in summary or keyword in keywords:
                matched.append(record)
        
        return matched
