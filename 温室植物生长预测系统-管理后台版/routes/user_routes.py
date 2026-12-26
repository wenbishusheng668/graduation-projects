"""
用户管理模块 API 路由
"""
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user, login_user, logout_user
import os
import secrets
from datetime import datetime, timedelta

user_bp = Blueprint('user', __name__, url_prefix='/api/user')


def init_user_routes(app, db, User, PasswordResetToken, bcrypt, log_action, SystemLog):
    """初始化用户管理路由"""
    
    # 兼容旧版路由（无前缀）
    @app.route('/api/login', methods=['POST'])
    def login_legacy():
        """用户登录（兼容旧版）"""
        try:
            data = request.json
            username = data.get('username')
            password = data.get('password')
            
            print(f"\n[登录尝试] username={username}")
            
            user = User.query.filter_by(username=username).first()
            print(f"[登录查询] user found: {user is not None}")
            
            if user and bcrypt.check_password_hash(user.password_hash, password):
                if not user.is_active:
                    return jsonify({'error': '账户已被禁用'}), 403
                
                # 更新最后登录时间
                user.last_login_at = datetime.utcnow()
                
                login_user(user)
                
                # 记录日志
                log = SystemLog(
                    user_id=user.id,
                    action='login',
                    module='user',
                    status='success',
                    description=f'用户 {user.username} 登录成功',
                    ip_address=request.remote_addr
                )
                db.session.add(log)
                db.session.commit()
                
                print(f"[登录成功] {user.username}")
                return jsonify({
                    'message': '登录成功',
                    'user': user.to_dict()
                })
            else:
                if user:
                    log = SystemLog(
                        user_id=user.id,
                        action='login_attempt',
                        module='user',
                        status='error',
                        description='密码错误',
                        ip_address=request.remote_addr
                    )
                    db.session.add(log)
                    db.session.commit()
                
                print(f"[登录失败] 用户名或密码错误")
                return jsonify({'error': '用户名或密码错误'}), 401
                
        except Exception as e:
            print(f"[登录异常] {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/register', methods=['POST'])
    def register_legacy():
        """用户注册（兼容旧版）"""
        try:
            data = request.json
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            role = data.get('role', 'user')
            
            if not username or not email or not password:
                return jsonify({'error': '用户名、邮箱和密码为必填项'}), 400
            
            if User.query.filter_by(username=username).first():
                return jsonify({'error': '用户名已存在'}), 400
            
            if User.query.filter_by(email=email).first():
                return jsonify({'error': '邮箱已被注册'}), 400
            
            password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
            user = User(
                username=username,
                email=email,
                password_hash=password_hash,
                role=role
            )
            
            db.session.add(user)
            db.session.commit()
            
            return jsonify({
                'message': '注册成功',
                'user': user.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @user_bp.route('/register', methods=['POST'])
    def register():
        """用户注册"""
        try:
            data = request.json
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            role = data.get('role', 'user')
            
            if not username or not email or not password:
                return jsonify({'error': '用户名、邮箱和密码为必填项'}), 400
            
            if User.query.filter_by(username=username).first():
                return jsonify({'error': '用户名已存在'}), 400
            
            if User.query.filter_by(email=email).first():
                return jsonify({'error': '邮箱已被注册'}), 400
            
            password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
            user = User(
                username=username,
                email=email,
                password_hash=password_hash,
                role=role
            )
            
            db.session.add(user)
            db.session.commit()
            
            return jsonify({
                'message': '注册成功',
                'user': user.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @user_bp.route('/login', methods=['POST'])
    def login():
        """用户登录"""
        try:
            data = request.json
            username = data.get('username')
            password = data.get('password')
            
            user = User.query.filter_by(username=username).first()
            
            if user and bcrypt.check_password_hash(user.password_hash, password):
                if not user.is_active:
                    return jsonify({'error': '账户已被禁用'}), 403
                
                # 更新最后登录时间
                user.last_login_at = datetime.utcnow()
                
                login_user(user)
                
                # 记录日志
                log = SystemLog(
                    user_id=user.id,
                    action='login',
                    module='user',
                    status='success',
                    description=f'用户 {user.username} 登录成功',
                    ip_address=request.remote_addr
                )
                db.session.add(log)
                db.session.commit()
                
                return jsonify({
                    'message': '登录成功',
                    'user': user.to_dict()
                })
            else:
                if user:
                    log = SystemLog(
                        user_id=user.id,
                        action='login_attempt',
                        module='user',
                        status='error',
                        description='密码错误',
                        ip_address=request.remote_addr
                    )
                    db.session.add(log)
                    db.session.commit()
                
                return jsonify({'error': '用户名或密码错误'}), 401
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @user_bp.route('/logout', methods=['POST'])
    @login_required
    def logout():
        """用户登出"""
        logout_user()
        return jsonify({'message': '已退出登录'})
    
    @user_bp.route('/info', methods=['GET'])
    @login_required
    def get_user_info():
        """获取用户信息"""
        return jsonify({'user': current_user.to_dict()})
    
    @user_bp.route('/update', methods=['PUT'])
    @login_required
    def update_user_info():
        """更新用户信息"""
        try:
            data = request.json
            current_user.email = data.get('email', current_user.email)
            
            if 'password' in data and data['password']:
                current_user.password_hash = bcrypt.generate_password_hash(
                    data['password']
                ).decode('utf-8')
            
            db.session.commit()
            
            return jsonify({
                'message': '更新成功',
                'user': current_user.to_dict()
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @user_bp.route('/avatar', methods=['PUT'])
    @login_required
    def upload_avatar():
        """上传头像"""
        try:
            if 'file' not in request.files:
                return jsonify({'error': '未找到上传文件'}), 400
            
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': '未选择文件'}), 400
            
            allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
            if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
                return jsonify({'error': '仅支持 PNG、JPG、JPEG、GIF 格式'}), 400
            
            avatar_folder = os.path.join(app.config['UPLOAD_FOLDER'], 'avatars')
            os.makedirs(avatar_folder, exist_ok=True)
            
            filename = f"avatar_{current_user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file.filename.rsplit('.', 1)[1].lower()}"
            filepath = os.path.join(avatar_folder, filename)
            file.save(filepath)
            
            avatar_url = f'/uploads/avatars/{filename}'
            current_user.avatar_url = avatar_url
            db.session.commit()
            
            return jsonify({
                'message': '头像上传成功',
                'avatar_url': avatar_url,
                'user': current_user.to_dict()
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @user_bp.route('/reset-password/request', methods=['POST'])
    def request_password_reset():
        """请求密码重置"""
        try:
            data = request.json
            email = data.get('email')
            
            if not email:
                return jsonify({'error': '邮箱为必填项'}), 400
            
            user = User.query.filter_by(email=email).first()
            
            if not user or not user.is_active:
                return jsonify({
                    'message': '如果该邮箱已注册，您将收到一封重置邮件'
                })
            
            token = secrets.token_urlsafe(32)
            expires_at = datetime.utcnow() + timedelta(hours=24)
            
            reset_token = PasswordResetToken(
                user_id=user.id,
                token=token,
                expires_at=expires_at
            )
            db.session.add(reset_token)
            db.session.commit()
            
            print(f"\n[密码重置] 用户 {user.username} 的重置令牌：{token}")
            print(f"[密码重置] 过期时间：{expires_at}\n")
            
            return jsonify({
                'message': '如果该邮箱已注册，您将收到一封重置邮件',
                'token': token,
                'expires_at': expires_at.strftime('%Y-%m-%d %H:%M:%S')
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @user_bp.route('/reset-password/verify', methods=['POST'])
    def verify_password_reset_token():
        """验证重置令牌"""
        try:
            data = request.json
            token = data.get('token')
            
            if not token:
                return jsonify({'error': '令牌为必填项'}), 400
            
            reset_token = PasswordResetToken.query.filter_by(token=token).first()
            
            if not reset_token:
                return jsonify({'error': '无效的令牌'}), 404
            
            if reset_token.is_used:
                return jsonify({'error': '令牌已使用'}), 400
            
            if reset_token.expires_at < datetime.utcnow():
                return jsonify({'error': '令牌已过期'}), 400
            
            user = User.query.get(reset_token.user_id)
            if not user or not user.is_active:
                return jsonify({'error': '用户不存在或已禁用'}), 404
            
            return jsonify({
                'message': '令牌验证通过',
                'user_id': user.id,
                'username': user.username
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @user_bp.route('/reset-password', methods=['POST'])
    def reset_password():
        """重置密码"""
        try:
            data = request.json
            token = data.get('token')
            new_password = data.get('password')
            
            if not token or not new_password:
                return jsonify({'error': '令牌和新密码为必填项'}), 400
            
            reset_token = PasswordResetToken.query.filter_by(token=token).first()
            
            if not reset_token:
                return jsonify({'error': '无效的令牌'}), 404
            
            if reset_token.is_used:
                return jsonify({'error': '令牌已使用'}), 400
            
            if reset_token.expires_at < datetime.utcnow():
                return jsonify({'error': '令牌已过期'}), 400
            
            user = User.query.get(reset_token.user_id)
            if not user or not user.is_active:
                return jsonify({'error': '用户不存在或已禁用'}), 404
            
            user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
            reset_token.is_used = True
            db.session.commit()
            
            return jsonify({
                'message': '密码重置成功'
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    # 注册蓝图
    app.register_blueprint(user_bp)
