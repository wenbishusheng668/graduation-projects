"""
直接使用 SQLite 更新数据库结构
不通过 SQLAlchemy，避免模型不匹配问题
"""
import sqlite3
import os

def update_sqlite_db():
    """直接更新 SQLite 数据库"""
    print("=" * 80)
    print("开始更新 SQLite 数据库...")
    print("=" * 80)
    
    db_path = 'instance/greenhouse.db'
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在：{db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查当前表结构
        print("\n[步骤 1] 检查当前表结构...")
        cursor.execute("PRAGMA table_info(users)")
        columns = [row[1] for row in cursor.fetchall()]
        
        print(f"\n当前 users 表的列:")
        for col in columns:
            print(f"  - {col}")
        
        # 添加新列
        new_columns = []
        if 'avatar_url' not in columns:
            new_columns.append(('avatar_url', 'VARCHAR(500)'))
        if 'is_active' not in columns:
            new_columns.append(('is_active', 'BOOLEAN DEFAULT 1'))
        if 'last_login_at' not in columns:
            new_columns.append(('last_login_at', 'DATETIME'))
        
        if new_columns:
            print(f"\n需要添加的列：{new_columns}")
            
            print("\n[步骤 2] 添加新列...")
            for col_name, col_type in new_columns:
                try:
                    sql = f"ALTER TABLE users ADD COLUMN {col_name} {col_type}"
                    print(f"\n添加列 {col_name}...")
                    cursor.execute(sql)
                    print(f"✓ 列 {col_name} 添加成功")
                except Exception as e:
                    print(f"✗ 添加列 {col_name} 失败：{e}")
            
            conn.commit()
            print("\n✅ 表结构更新完成!")
        else:
            print("\n✅ 所有列已存在，无需更新")
        
        # 创建 password_reset_tokens 表
        print("\n[步骤 3] 创建 password_reset_tokens 表...")
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS password_reset_tokens (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    token VARCHAR(100) NOT NULL UNIQUE,
                    expires_at DATETIME NOT NULL,
                    is_used BOOLEAN DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            conn.commit()
            print("✓ password_reset_tokens 表创建成功")
        except Exception as e:
            print(f"✗ 创建失败：{e}")
            conn.rollback()
        
        # 创建 model_infos 表
        print("\n[步骤 4] 创建 model_infos 表...")
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS model_infos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_name VARCHAR(100) NOT NULL UNIQUE,
                    model_type VARCHAR(50),
                    accuracy FLOAT,
                    precision FLOAT,
                    recall FLOAT,
                    f1_score FLOAT,
                    cv_scores TEXT,
                    training_samples INTEGER,
                    features TEXT,
                    hyperparameters TEXT,
                    file_path VARCHAR(500),
                    is_active BOOLEAN DEFAULT 1,
                    trained_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            print("✓ model_infos 表创建成功")
        except Exception as e:
            print(f"✗ 创建失败：{e}")
            conn.rollback()
        
        # 创建 system_logs 表
        print("\n[步骤 5] 创建 system_logs 表...")
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS system_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    action VARCHAR(100) NOT NULL,
                    module VARCHAR(50),
                    status VARCHAR(20) DEFAULT 'success',
                    description TEXT,
                    ip_address VARCHAR(50),
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            conn.commit()
            print("✓ system_logs 表创建成功")
        except Exception as e:
            print(f"✗ 创建失败：{e}")
            conn.rollback()
        
        # 创建 data_backups 表
        print("\n[步骤 6] 创建 data_backups 表...")
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS data_backups (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    backup_name VARCHAR(200) NOT NULL,
                    backup_type VARCHAR(50),
                    file_path VARCHAR(500) NOT NULL,
                    file_size INTEGER,
                    description TEXT,
                    created_by INTEGER,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (created_by) REFERENCES users (id)
                )
            """)
            conn.commit()
            print("✓ data_backups 表创建成功")
        except Exception as e:
            print(f"✗ 创建失败：{e}")
            conn.rollback()
        
        # 验证更新结果
        print("\n[步骤 7] 验证更新结果...")
        cursor.execute("PRAGMA table_info(users)")
        updated_columns = [row[1] for row in cursor.fetchall()]
        
        print(f"\n更新后 users 表的列:")
        for col in updated_columns:
            print(f"  - {col}")
        
        required_columns = ['avatar_url', 'is_active', 'last_login_at']
        missing_columns = [col for col in required_columns if col not in updated_columns]
        
        if missing_columns:
            print(f"\n⚠️  以下列仍然缺失：{missing_columns}")
            success = False
        else:
            print("\n✅ 所有必需列都已添加!")
            success = True
        
        # 显示所有表
        print("\n[步骤 8] 显示所有表...")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = [row[0] for row in cursor.fetchall()]
        
        print(f"\n数据库中的表:")
        for table in sorted(tables):
            print(f"  - {table}")
        
        print("\n" + "=" * 80)
        if success:
            print("✅ SQLite 数据库更新完成!")
        else:
            print("⚠️  数据库更新部分完成")
        print("=" * 80)
        
        conn.close()
        return success
        
    except Exception as e:
        print(f"\n❌ 数据库更新失败：{e}")
        import traceback
        traceback.print_exc()
        if 'conn' in locals():
            conn.close()
        return False

if __name__ == "__main__":
    success = update_sqlite_db()
    exit(0 if success else 1)
