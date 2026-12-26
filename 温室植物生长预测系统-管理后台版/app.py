"""
温室植物生长预测系统 - Flask 应用主文件（重构版）
模块化设计：用户管理、数据管理、预测模块分离
"""
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_required, current_user
from flask_bcrypt import Bcrypt
import os
import json
from datetime import datetime

# 导入模型和工具
from models.models import db, User, Dataset, PredictionRecord, SystemLog, ModelInfo, DataBackup, PasswordResetToken, DatasetVersion
from models.predictor import GrowthPredictor

# 导入路由蓝图
from routes import user_bp, data_bp, predict_bp, visualize_bp, admin_bp, init_user_routes, init_data_routes, init_predict_routes, init_visualize_routes, init_admin_routes


def log_action(action, module='system', status='success', description=None):
    """装饰器：记录用户操作日志"""
    def decorator(f):
        def wrapper(*args, **kwargs):
            result = f(*args, **kwargs)
            try:
                if current_user and current_user.is_authenticated:
                    log = SystemLog(
                        user_id=current_user.id,
                        action=action,
                        module=module,
                        status=status if isinstance(status, str) else 'success',
                        description=description or f'{action} operation',
                        ip_address=request.remote_addr
                    )
                    db.session.add(log)
                    db.session.commit()
            except Exception as e:
                print(f"记录日志失败：{e}")
                db.session.rollback()
            return result
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator


def create_app():
    """创建 Flask 应用"""
    app = Flask(__name__, template_folder='app/templates', static_folder='app/static')
    
    # 配置
    app.config['SECRET_KEY'] = 'your-secret-key-change-in-production-2024'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///greenhouse.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = 'uploads'
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
    
    # 初始化
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    os.makedirs('models/saved_models', exist_ok=True)
    
    CORS(app)
    db.init_app(app)
    bcrypt = Bcrypt(app)
    login_manager = LoginManager(app)
    login_manager.login_view = 'login'
    
    # 创建数据库表和默认管理员
    with app.app_context():
        db.create_all()
        create_default_admin(bcrypt)
    
    # 全局变量
    app.current_predictor = None
    app.current_model_name = None
    app.loaded_models = {}
    
    # 加载已训练的模型
    load_all_models(app)
    
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))
    
    # 注册页面路由
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        return render_template('dashboard.html')
    
    @app.route('/profile')
    @login_required
    def profile():
        return render_template('profile.html')
    
    @app.route('/admin')
    @login_required
    def admin_panel():
        return render_template('admin.html')
    
    # 提供上传文件访问
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        """提供上传文件的访问"""
        from flask import send_from_directory
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    
    # 初始化 API 路由（使用 @app.route 直接注册）
    init_user_routes(app, db, User, PasswordResetToken, bcrypt, log_action, SystemLog)
    init_data_routes(app, db, Dataset, DatasetVersion, log_action, SystemLog)
    init_predict_routes(app, db, GrowthPredictor, PredictionRecord, SystemLog, log_action, Dataset, ModelInfo)
    init_visualize_routes(app, db, Dataset, PredictionRecord, SystemLog, log_action)
    init_admin_routes(app, db, User, Dataset, PredictionRecord, SystemLog, ModelInfo, DataBackup)
    
    return app


def load_all_models(app):
    """加载所有已训练的模型"""
    try:
        import glob
        model_files = glob.glob('models/saved_models/greenhouse_*_model.pkl')
        
        if model_files:
            print(f"\n{'='*60}")
            print("正在加载所有已训练的模型...")
            print(f"{'='*60}\n")
            
            for model_file in model_files:
                try:
                    model_name = os.path.basename(model_file).replace('greenhouse_', '').replace('_model.pkl', '')
                    print(f"正在加载模型：{model_name}...")
                    predictor = GrowthPredictor()
                    predictor.load_model(model_file)
                    app.loaded_models[model_name] = predictor
                    print(f"✓ 模型 {model_name} 加载成功\n")
                except Exception as e:
                    print(f"✗ 模型 {model_name} 加载失败：{e}\n")
                    continue
            
            if app.loaded_models:
                default_model_name = list(app.loaded_models.keys())[0]
                app.current_predictor = app.loaded_models[default_model_name]
                app.current_model_name = default_model_name
                print(f"{'='*60}")
                print(f"✓ 所有模型加载完成！共加载 {len(app.loaded_models)} 个模型")
                print(f"✓ 默认使用模型：{default_model_name}")
                print(f"{'='*60}\n")
            else:
                print("\n⚠ 未找到已训练的模型，首次使用请先训练模型\n")
        else:
            print("\n⚠ 未找到已训练的模型，首次使用请先训练模型\n")
    except Exception as e:
        print(f"\n⚠ 模型加载失败：{e}\n")


    return app


def create_default_admin(bcrypt):
    """创建默认管理员账户"""
    admin = User.query.filter_by(username='').first()
    if not admin:
        password_hash = bcrypt.generate_password_hash(__import__('os').environ['INITIAL_ADMIN_PASSWORD']).decode('utf-8')
        admin = User(
            username='',
            email='example@example.org',
            password_hash=password_hash,
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("\n已创建默认管理员账户：admin / 请在本地配置初始密码\n")


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
