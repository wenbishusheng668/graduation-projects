# init_database.py
# -*- coding: utf-8 -*-

"""
数据库初始化脚本
功能：
1. 创建 6 张核心表（flowers, models, recognition_logs, users, system_logs, retrieval_index）
2. 从 JSON 文件导入花卉描述数据
3. 预置管理员和访客账号
4. 初始化模型元数据
"""

import sqlite3
import json
import hashlib
from pathlib import Path
from datetime import datetime


def hash_password(password):
    """使用 SHA-256 加密密码"""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def create_tables(cursor):
    """创建所有数据表"""
    
    # 1. 花卉基础信息表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS flowers (
            class_id INTEGER PRIMARY KEY,
            en_name TEXT,
            zh_name TEXT,
            en_intro TEXT,
            zh_intro TEXT,
            flower_language TEXT,
            morphology TEXT,
            care_tips TEXT,
            recommended_scene TEXT
        )
    ''')
    
    # 2. 模型元数据表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS models (
            model_id INTEGER PRIMARY KEY AUTOINCREMENT,
            backbone_name TEXT UNIQUE NOT NULL,
            label TEXT,
            ckpt_path TEXT,
            top1_accuracy REAL,
            param_count INTEGER,
            avg_inference_time REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 3. 用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 4. 识别历史记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recognition_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            image_path TEXT,
            predicted_class_id INTEGER,
            confidence_score REAL,
            model_used TEXT,
            inference_time REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(user_id),
            FOREIGN KEY(predicted_class_id) REFERENCES flowers(class_id)
        )
    ''')
    
    # 5. 系统操作日志表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action_type TEXT,
            details TEXT,
            ip_address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        )
    ''')
    
    # 6. 图像检索特征表（可选）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS retrieval_index (
            feature_id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER,
            image_filename TEXT,
            feature_vector BLOB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(class_id) REFERENCES flowers(class_id)
        )
    ''')
    
    print("✅ 所有数据表创建成功")


def import_flower_data(cursor):
    """从 JSON 文件导入花卉描述数据"""
    print("\n📖 正在导入花卉描述数据...")
    
    base_path = Path("flower_descriptions_zh_en.json")
    patch_path = Path("flower_descriptions_rich_patch.json")
    
    if not base_path.exists():
        print("⚠️  警告: 未找到 flower_descriptions_zh_en.json")
        return
    
    # 读取基础描述
    with open(base_path, 'r', encoding='utf-8') as f:
        base_data = json.load(f)
    
    # 读取扩展补丁
    patch_data = {}
    if patch_path.exists():
        with open(patch_path, 'r', encoding='utf-8') as f:
            patches = json.load(f)
            patch_data = {p['class_id']: p for p in patches}
        print(f"   - 已加载 {len(patch_data)} 条扩展描述")
    
    # 合并并插入数据库
    count = 0
    for item in base_data:
        cid = item['class_id']
        patch = patch_data.get(cid, {})
        
        cursor.execute('''
            INSERT OR REPLACE INTO flowers 
            (class_id, en_name, zh_name, en_intro, zh_intro, flower_language, 
             morphology, care_tips, recommended_scene)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            cid,
            item.get('en_name', ''),
            item.get('zh_name', ''),
            item.get('en_intro', ''),
            item.get('zh_intro', ''),
            item.get('flower_language', ''),
            patch.get('morphology', ''),
            patch.get('care_tips', ''),
            patch.get('recommended_scene', '')
        ))
        count += 1
    
    print(f"✅ 成功导入 {count} 条花卉记录到 flowers 表")


def init_users(cursor):
    """预置默认用户账号"""
    print("\n👤 正在初始化用户账号...")
    
    # 管理员账号
    admin_pwd = hash_password("123456")
    cursor.execute('''
        INSERT OR IGNORE INTO users (username, password_hash, role, email) 
        VALUES ('admin', ?, 'admin', 'example@example.org')
    ''', (admin_pwd,))
    
    # 访客账号
    guest_pwd = hash_password("guest")
    cursor.execute('''
        INSERT OR IGNORE INTO users (username, password_hash, role) 
        VALUES ('guest', ?, 'user')
    ''', (guest_pwd,))
    
    # 测试用户
    test_pwd = hash_password("test123")
    cursor.execute('''
        INSERT OR IGNORE INTO users (username, password_hash, role, email) 
        VALUES ('testuser', ?, 'user', 'example@example.org')
    ''', (test_pwd,))
    
    print("✅ 默认账号创建成功:")
    print("   - 管理员: admin / 123456")
    print("   - 访客: guest / guest")
    print("   - 测试用户: testuser / test123")


def init_models(cursor):
    """初始化模型元数据（根据实际训练结果更新）"""
    print("\n🤖 正在初始化模型元数据...")
    
    models_data = [
        {
            'backbone': 'resnet50',
            'label': 'ResNet50 (Baseline)',
            'ckpt_path': 'outputs/resnet50/best_model_resnet50.pt',
            'accuracy': 0.9927,
            'params': 25557038,
            'inference_time': 12.5
        },
        {
            'backbone': 'desnet101',
            'label': 'DenseNet121 (Alias desnet101)',
            'ckpt_path': 'outputs/desnet101/best_model_desnet101.pt',
            'accuracy': 0.9915,
            'params': 7978854,
            'inference_time': 15.3
        },
        {
            'backbone': 'vgg16',
            'label': 'VGG16 (Classic)',
            'ckpt_path': 'outputs/vgg16/best_model_vgg16.pt',
            'accuracy': 0.9902,
            'params': 134268736,
            'inference_time': 45.8
        }
    ]
    
    for model in models_data:
        cursor.execute('''
            INSERT OR REPLACE INTO models 
            (backbone_name, label, ckpt_path, top1_accuracy, param_count, avg_inference_time)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            model['backbone'],
            model['label'],
            model['ckpt_path'],
            model['accuracy'],
            model['params'],
            model['inference_time']
        ))
    
    print(f"✅ 已初始化 {len(models_data)} 个模型元数据")


def verify_database(cursor):
    """验证数据库内容"""
    print("\n🔍 数据库验证报告:")
    print("-" * 50)
    
    # 检查各表记录数
    tables = ['flowers', 'models', 'users', 'recognition_logs', 'system_logs', 'retrieval_index']
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"   {table:<25} : {count} 条记录")
    
    # 示例查询：显示前 3 种花卉
    print("\n📋 示例数据（前3种花卉）:")
    cursor.execute("SELECT class_id, zh_name, en_name FROM flowers LIMIT 3")
    for row in cursor.fetchall():
        print(f"   ID {row[0]:03d}: {row[1]} ({row[2]})")


def main():
    print("="*60)
    print("🌸 花卉分类系统 - 数据库初始化")
    print("="*60)
    
    db_path = "flower_system.db"
    
    # 如果数据库已存在，询问是否覆盖
    if Path(db_path).exists():
        response = input(f"\n⚠️  数据库文件 {db_path} 已存在，是否重新初始化？(y/n): ")
        if response.lower() != 'y':
            print("❌ 操作已取消")
            return
        else:
            Path(db_path).unlink()
            print(f"🗑️  已删除旧数据库文件")
    
    # 连接数据库
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 启用外键支持
        cursor.execute("PRAGMA foreign_keys = ON")
        
        # 1. 创建表
        create_tables(cursor)
        
        # 2. 导入花卉数据
        import_flower_data(cursor)
        
        # 3. 初始化用户
        init_users(cursor)
        
        # 4. 初始化模型元数据
        init_models(cursor)
        
        # 提交事务
        conn.commit()
        
        # 5. 验证数据
        verify_database(cursor)
        
        print("\n" + "="*60)
        print(f"✅ 数据库初始化完成！")
        print(f"📁 数据库文件: {Path(db_path).absolute()}")
        print("="*60)
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ 初始化失败: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        conn.close()


if __name__ == "__main__":
    main()
