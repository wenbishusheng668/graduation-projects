# -*- coding: utf-8 -*-
"""
数据库操作模块
提供统一的数据库访问接口
"""

import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class DatabaseManager:
    """数据库管理器（单例模式）"""
    
    _instance = None
    _connection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._connection is None:
            db_path = Path("flower_system.db")
            if not db_path.exists():
                raise FileNotFoundError(f"数据库文件不存在: {db_path}")
            self._connection = sqlite3.connect(db_path, check_same_thread=False)
            self._connection.row_factory = sqlite3.Row  # 使结果可通过列名访问
            self._connection.execute("PRAGMA foreign_keys = ON")
    
    def get_connection(self):
        return self._connection
    
    def execute_query(self, query: str, params: tuple = ()) -> List[sqlite3.Row]:
        """执行查询并返回结果"""
        cursor = self._connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
    
    def execute_update(self, query: str, params: tuple = ()) -> int:
        """执行更新/插入/删除操作，返回影响的行数"""
        cursor = self._connection.cursor()
        cursor.execute(query, params)
        self._connection.commit()
        return cursor.rowcount
    
    def execute_many(self, query: str, params_list: List[tuple]) -> int:
        """批量执行"""
        cursor = self._connection.cursor()
        cursor.executemany(query, params_list)
        self._connection.commit()
        return cursor.rowcount


# ==================== 用户相关操作 ====================

def authenticate_user(username: str, password_hash: str) -> Optional[Dict]:
    """验证用户登录"""
    db = DatabaseManager()
    rows = db.execute_query(
        "SELECT * FROM users WHERE username = ? AND password_hash = ?",
        (username, password_hash)
    )
    if rows:
        return dict(rows[0])
    return None


def get_user_by_id(user_id: int) -> Optional[Dict]:
    """根据ID获取用户信息"""
    db = DatabaseManager()
    rows = db.execute_query("SELECT * FROM users WHERE user_id = ?", (user_id,))
    if rows:
        return dict(rows[0])
    return None


def create_user(username: str, password_hash: str, role: str = 'user', email: str = None) -> bool:
    """创建新用户"""
    db = DatabaseManager()
    try:
        db.execute_update(
            "INSERT INTO users (username, password_hash, role, email) VALUES (?, ?, ?, ?)",
            (username, password_hash, role, email)
        )
        return True
    except sqlite3.IntegrityError:
        return False  # 用户名已存在


def check_username_exists(username: str) -> bool:
    """检查用户名是否已存在"""
    db = DatabaseManager()
    rows = db.execute_query("SELECT COUNT(*) as count FROM users WHERE username = ?", (username,))
    return rows[0]['count'] > 0


def update_user_password(user_id: int, new_password_hash: str) -> bool:
    """更新用户密码"""
    db = DatabaseManager()
    try:
        db.execute_update(
            "UPDATE users SET password_hash = ? WHERE user_id = ?",
            (new_password_hash, user_id)
        )
        return True
    except Exception:
        return False


def update_user_email(user_id: int, new_email: str) -> bool:
    """更新用户邮箱"""
    db = DatabaseManager()
    try:
        db.execute_update(
            "UPDATE users SET email = ? WHERE user_id = ?",
            (new_email, user_id)
        )
        return True
    except Exception:
        return False


def get_all_users() -> List[Dict]:
    """获取所有用户列表（管理员用）"""
    db = DatabaseManager()
    rows = db.execute_query("SELECT * FROM users ORDER BY created_at DESC")
    return [dict(row) for row in rows]


def delete_user(user_id: int) -> bool:
    """删除用户（管理员用）"""
    db = DatabaseManager()
    try:
        db.execute_update("DELETE FROM users WHERE user_id = ?", (user_id,))
        return True
    except Exception:
        return False


def get_user_statistics(user_id: int) -> Dict:
    """获取用户统计数据"""
    db = DatabaseManager()
    
    # 总识别次数
    total_logs = db.execute_query(
        "SELECT COUNT(*) as count FROM recognition_logs WHERE user_id = ?",
        (user_id,)
    )[0]['count']
    
    # 今日识别次数
    today_logs = db.execute_query(
        "SELECT COUNT(*) as count FROM recognition_logs WHERE user_id = ? AND date(created_at) = date('now')",
        (user_id,)
    )[0]['count']
    
    # 最常用的模型
    top_model = db.execute_query(
        """SELECT model_used, COUNT(*) as count 
           FROM recognition_logs 
           WHERE user_id = ? 
           GROUP BY model_used 
           ORDER BY count DESC 
           LIMIT 1""",
        (user_id,)
    )
    
    # 最常识别的花卉 Top 5
    top_flowers = db.execute_query(
        """SELECT f.class_id, f.zh_name, f.en_name, COUNT(*) as count
           FROM recognition_logs r
           JOIN flowers f ON r.predicted_class_id = f.class_id
           WHERE r.user_id = ?
           GROUP BY r.predicted_class_id
           ORDER BY count DESC
           LIMIT 5""",
        (user_id,)
    )
    
    return {
        'total_recognitions': total_logs,
        'today_recognitions': today_logs,
        'most_used_model': top_model[0]['model_used'] if top_model else 'N/A',
        'top_flowers': [dict(row) for row in top_flowers]
    }


# ==================== 花卉相关操作 ====================

def get_all_flowers() -> List[Dict]:
    """获取所有花卉信息"""
    db = DatabaseManager()
    rows = db.execute_query("SELECT * FROM flowers ORDER BY class_id")
    return [dict(row) for row in rows]


def get_flower_by_id(class_id: int) -> Optional[Dict]:
    """根据ID获取花卉详细信息"""
    db = DatabaseManager()
    rows = db.execute_query("SELECT * FROM flowers WHERE class_id = ?", (class_id,))
    if rows:
        return dict(rows[0])
    return None


def search_flowers(keyword: str) -> List[Dict]:
    """搜索花卉（支持中文名、英文名）"""
    db = DatabaseManager()
    query = """
        SELECT * FROM flowers 
        WHERE zh_name LIKE ? OR en_name LIKE ? OR flower_language LIKE ?
        ORDER BY class_id
    """
    search_pattern = f"%{keyword}%"
    rows = db.execute_query(query, (search_pattern, search_pattern, search_pattern))
    return [dict(row) for row in rows]


# ==================== 模型相关操作 ====================

def get_all_models() -> List[Dict]:
    """获取所有模型信息"""
    db = DatabaseManager()
    rows = db.execute_query("SELECT * FROM models ORDER BY model_id")
    return [dict(row) for row in rows]


def get_model_by_backbone(backbone: str) -> Optional[Dict]:
    """根据骨干网络名称获取模型信息"""
    db = DatabaseManager()
    rows = db.execute_query("SELECT * FROM models WHERE backbone_name = ?", (backbone,))
    if rows:
        return dict(rows[0])
    return None


def update_model_performance(backbone: str, accuracy: float, inference_time: float) -> bool:
    """更新模型性能指标"""
    db = DatabaseManager()
    try:
        db.execute_update(
            "UPDATE models SET top1_accuracy = ?, avg_inference_time = ? WHERE backbone_name = ?",
            (accuracy, inference_time, backbone)
        )
        return True
    except Exception:
        return False


# ==================== 识别历史相关操作 ====================

def save_recognition_log(user_id: int, image_path: str, predicted_class_id: int,
                        confidence: float, model_used: str, inference_time: float) -> bool:
    """保存识别记录"""
    db = DatabaseManager()
    try:
        db.execute_update(
            """INSERT INTO recognition_logs 
               (user_id, image_path, predicted_class_id, confidence_score, model_used, inference_time)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, image_path, predicted_class_id, confidence, model_used, inference_time)
        )
        return True
    except Exception as e:
        print(f"保存识别记录失败: {e}")
        return False


def get_user_recognition_history(user_id: int, limit: int = 50) -> List[Dict]:
    """获取用户的识别历史"""
    db = DatabaseManager()
    query = """
        SELECT r.*, f.zh_name, f.en_name
        FROM recognition_logs r
        LEFT JOIN flowers f ON r.predicted_class_id = f.class_id
        WHERE r.user_id = ?
        ORDER BY r.created_at DESC
        LIMIT ?
    """
    rows = db.execute_query(query, (user_id, limit))
    return [dict(row) for row in rows]


def get_recent_recognitions(limit: int = 20) -> List[Dict]:
    """获取最近的识别记录（管理员用）"""
    db = DatabaseManager()
    query = """
        SELECT r.*, u.username, f.zh_name, f.en_name
        FROM recognition_logs r
        LEFT JOIN users u ON r.user_id = u.user_id
        LEFT JOIN flowers f ON r.predicted_class_id = f.class_id
        ORDER BY r.created_at DESC
        LIMIT ?
    """
    rows = db.execute_query(query, (limit,))
    return [dict(row) for row in rows]


# ==================== 系统日志相关操作 ====================

def log_system_action(user_id: int, action_type: str, details: str, ip_address: str = "127.0.0.1"):
    """记录系统操作日志"""
    db = DatabaseManager()
    try:
        db.execute_update(
            """INSERT INTO system_logs (user_id, action_type, details, ip_address)
               VALUES (?, ?, ?, ?)""",
            (user_id, action_type, details, ip_address)
        )
    except Exception as e:
        print(f"记录日志失败: {e}")


def get_system_logs(user_id: int = None, limit: int = 100) -> List[Dict]:
    """获取系统日志"""
    db = DatabaseManager()
    if user_id:
        query = """
            SELECT l.*, u.username
            FROM system_logs l
            LEFT JOIN users u ON l.user_id = u.user_id
            WHERE l.user_id = ?
            ORDER BY l.created_at DESC
            LIMIT ?
        """
        rows = db.execute_query(query, (user_id, limit))
    else:
        query = """
            SELECT l.*, u.username
            FROM system_logs l
            LEFT JOIN users u ON l.user_id = u.user_id
            ORDER BY l.created_at DESC
            LIMIT ?
        """
        rows = db.execute_query(query, (limit,))
    return [dict(row) for row in rows]


# ==================== 统计相关操作 ====================

def get_statistics() -> Dict:
    """获取系统统计数据"""
    db = DatabaseManager()
    
    # 总识别次数
    total_logs = db.execute_query("SELECT COUNT(*) as count FROM recognition_logs")[0]['count']
    
    # 今日识别次数
    today_logs = db.execute_query(
        "SELECT COUNT(*) as count FROM recognition_logs WHERE date(created_at) = date('now')"
    )[0]['count']
    
    # 总用户数
    total_users = db.execute_query("SELECT COUNT(*) as count FROM users")[0]['count']
    
    # 最受欢迎的类别 Top 10
    top_classes = db.execute_query("""
        SELECT f.class_id, f.zh_name, f.en_name, COUNT(*) as count
        FROM recognition_logs r
        JOIN flowers f ON r.predicted_class_id = f.class_id
        GROUP BY r.predicted_class_id
        ORDER BY count DESC
        LIMIT 10
    """)
    
    return {
        'total_recognitions': total_logs,
        'today_recognitions': today_logs,
        'total_users': total_users,
        'top_classes': [dict(row) for row in top_classes]
    }
