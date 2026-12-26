"""
测试数据库更新是否成功
"""
import sys
sys.path.insert(0, '.')

# 直接导入模型
from models.models import db, User, PasswordResetToken, ModelInfo, SystemLog, DataBackup
import importlib.util

# 动态加载 app.py
spec = importlib.util.spec_from_file_location("main_app", "app.py")
main_app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_app)
create_app = main_app.create_app

print("=" * 80)
print("测试数据库更新")
print("=" * 80)

app = create_app()

with app.app_context():
    print("\n[步骤 1] 测试用户模型...")
    try:
        # 查询第一个用户
        user = User.query.first()
        if user:
            print(f"✓ 查询到用户：{user.username}")
            user_dict = user.to_dict()
            print(f"✓ to_dict() 正常，包含字段：{list(user_dict.keys())}")
            
            # 检查新字段
            new_fields = ['avatar_url', 'is_active', 'last_login_at']
            for field in new_fields:
                if field in user_dict:
                    print(f"  ✓ {field}: {user_dict[field]}")
                else:
                    print(f"  ✗ {field}: 缺失")
        else:
            print("⚠️  暂无用户")
    except Exception as e:
        print(f"✗ 用户模型测试失败：{e}")
    
    print("\n[步骤 2] 测试新模型...")
    
    # 测试 PasswordResetToken
    try:
        token_count = PasswordResetToken.query.count()
        print(f"✓ PasswordResetToken 模型正常，当前记录数：{token_count}")
    except Exception as e:
        print(f"✗ PasswordResetToken 测试失败：{e}")
    
    # 测试 ModelInfo
    try:
        model_count = ModelInfo.query.count()
        print(f"✓ ModelInfo 模型正常，当前记录数：{model_count}")
    except Exception as e:
        print(f"✗ ModelInfo 测试失败：{e}")
    
    # 测试 SystemLog
    try:
        log_count = SystemLog.query.count()
        print(f"✓ SystemLog 模型正常，当前记录数：{log_count}")
    except Exception as e:
        print(f"✗ SystemLog 测试失败：{e}")
    
    # 测试 DataBackup
    try:
        backup_count = DataBackup.query.count()
        print(f"✓ DataBackup 模型正常，当前记录数：{backup_count}")
    except Exception as e:
        print(f"✗ DataBackup 测试失败：{e}")
    
    print("\n" + "=" * 80)
    print("✅ 数据库测试完成!")
    print("=" * 80)
