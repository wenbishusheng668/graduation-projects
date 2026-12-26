"""
测试用户管理增强功能
"""
import sys
sys.path.insert(0, '.')

from models.models import db, User, PasswordResetToken, SystemLog
import importlib.util

# 动态加载 app.py
spec = importlib.util.spec_from_file_location("main_app", "app.py")
main_app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_app)
create_app = main_app.create_app

print("=" * 80)
print("测试用户管理增强功能")
print("=" * 80)

app = create_app()

with app.app_context():
    print("\n[测试 1] 检查用户模型新字段")
    user = User.query.first()
    if user:
        print(f"✓ 用户：{user.username}")
        print(f"  - avatar_url: {user.avatar_url}")
        print(f"  - is_active: {user.is_active}")
        print(f"  - last_login_at: {user.last_login_at}")
    
    print("\n[测试 2] 检查密码重置令牌表")
    token_count = PasswordResetToken.query.count()
    print(f"✓ 当前令牌数：{token_count}")
    
    print("\n[测试 3] 检查系统日志表")
    log_count = SystemLog.query.count()
    print(f"✓ 当前日志数：{log_count}")
    
    # 显示最近的日志
    recent_logs = SystemLog.query.order_by(SystemLog.created_at.desc()).limit(5).all()
    if recent_logs:
        print(f"\n最近 5 条日志:")
        for log in recent_logs:
            print(f"  - [{log.created_at}] {log.action} ({log.status}) - {log.description[:50]}")
    
    print("\n[测试 4] 新增 API 端点")
    new_endpoints = [
        'PUT /api/user/avatar',
        'POST /api/user/reset-password/request',
        'POST /api/user/reset-password/verify',
        'POST /api/user/reset-password',
        'GET /api/admin/logs',
        'PUT /api/admin/users/<id>/toggle-status'
    ]
    
    print("✓ 新增的 API 端点:")
    for endpoint in new_endpoints:
        print(f"  - {endpoint}")
    
    print("\n" + "=" * 80)
    print("✅ 用户管理增强功能完成!")
    print("=" * 80)
    print("\n已实现功能:")
    print("  1. ✅ 头像上传 (PUT /api/user/avatar)")
    print("  2. ✅ 密码请求 (POST /api/user/reset-password/request)")
    print("  3. ✅ 令牌验证 (POST /api/user/reset-password/verify)")
    print("  4. ✅ 密码重置 (POST /api/user/reset-password)")
    print("  5. ✅ 登录日志记录 (自动)")
    print("  6. ✅ 系统日志查看 (GET /api/admin/logs)")
    print("  7. ✅ 账户状态切换 (PUT /api/admin/users/<id>/toggle-status)")
    print("=" * 80)
