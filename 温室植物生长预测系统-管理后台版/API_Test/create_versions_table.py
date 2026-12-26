"""
创建 dataset_versions 表
"""
import sqlite3
import os

def create_dataset_versions_table():
    """创建数据集版本表"""
    print("=" * 80)
    print("创建 dataset_versions 表")
    print("=" * 80)
    
    db_path = 'instance/greenhouse.db'
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在：{db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查表是否已存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='dataset_versions'")
        if cursor.fetchone():
            print("✓ dataset_versions 表已存在")
            conn.close()
            return True
        
        # 创建表
        cursor.execute("""
            CREATE TABLE dataset_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id INTEGER NOT NULL,
                version_number INTEGER NOT NULL,
                file_path VARCHAR(500) NOT NULL,
                description TEXT,
                records_count INTEGER,
                created_by INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (dataset_id) REFERENCES datasets (id),
                FOREIGN KEY (created_by) REFERENCES users (id)
            )
        """)
        
        conn.commit()
        print("✓ dataset_versions 表创建成功")
        
        # 验证
        cursor.execute("PRAGMA table_info(dataset_versions)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"\n表结构:")
        for col in columns:
            print(f"  - {col}")
        
        conn.close()
        print("\n✅ 表创建完成!")
        return True
        
    except Exception as e:
        print(f"\n❌ 创建失败：{e}")
        import traceback
        traceback.print_exc()
        if 'conn' in locals():
            conn.close()
        return False

if __name__ == "__main__":
    success = create_dataset_versions_table()
    exit(0 if success else 1)
