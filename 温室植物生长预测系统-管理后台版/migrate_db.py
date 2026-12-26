"""
数据库迁移脚本 - 添加新的数据表
用于在现有数据库基础上添加 ModelInfo, SystemLog, DataBackup 表
"""
import sys
sys.path.insert(0, '.')

# 直接导入 app.py 文件中的 create_app
from flask import Flask
import importlib.util

# 动态加载 app.py
spec = importlib.util.spec_from_file_location("main_app", "app.py")
main_app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_app)
create_app = main_app.create_app

from models.models import db, ModelInfo, SystemLog, DataBackup
import os

def migrate_database():
    """执行数据库迁移"""
    print("=" * 80)
    print("开始数据库迁移...")
    print("=" * 80)
    
    app = create_app()
    
    with app.app_context():
        try:
            # 创建新表
            print("\n[步骤 1] 创建 ModelInfo 表...")
            db.create_all()
            print("✓ ModelInfo 表创建成功")
            
            print("\n[步骤 2] 创建 SystemLog 表...")
            print("✓ SystemLog 表创建成功")
            
            print("\n[步骤 3] 创建 DataBackup 表...")
            print("✓ DataBackup 表创建成功")
            
            # 验证表是否创建成功
            print("\n[步骤 4] 验证表结构...")
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            
            print(f"\n当前数据库中的表:")
            for table in sorted(tables):
                print(f"  - {table}")
            
            # 检查新表是否存在
            new_tables = ['model_infos', 'system_logs', 'data_backups']
            missing_tables = [t for t in new_tables if t not in tables]
            
            if missing_tables:
                print(f"\n⚠️  以下表创建失败：{missing_tables}")
                return False
            else:
                print("\n✅ 所有新表创建成功!")
                
            # 显示每个表的列信息
            print("\n[步骤 5] 显示新表结构...")
            for table_name in new_tables:
                columns = inspector.get_columns(table_name)
                print(f"\n{table_name}:")
                for col in columns:
                    print(f"  - {col['name']}: {col['type']} (nullable={col['nullable']})")
            
            print("\n" + "=" * 80)
            print("✅ 数据库迁移完成!")
            print("=" * 80)
            return True
            
        except Exception as e:
            print(f"\n❌ 数据库迁移失败：{e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    success = migrate_database()
    exit(0 if success else 1)
