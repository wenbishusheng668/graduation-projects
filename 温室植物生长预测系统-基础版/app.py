"""
温室植物生长预测系统 - Flask 应用主文件
"""
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
import os
import json
import pandas as pd
from datetime import datetime
import traceback

# 导入模型和工具
from models.models import db, User, Dataset, PredictionRecord
from utils.data_preprocessing import DataPreprocessor
from models.predictor import GrowthPredictor


def create_app():
    """创建 Flask 应用"""
    app = Flask(__name__, template_folder='app/templates', static_folder='app/static')
    
    # 配置
    app.config['SECRET_KEY'] = 'your-secret-key-change-in-production-2024'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///greenhouse.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = 'uploads'
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
    
    # 确保上传目录存在
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs('data/raw', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    os.makedirs('models/saved_models', exist_ok=True)
    
    # 初始化扩展
    CORS(app)
    db.init_app(app)
    bcrypt = Bcrypt(app)
    login_manager = LoginManager(app)
    login_manager.login_view = 'login'
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
        # 创建默认管理员账户
        create_default_admin(bcrypt)
    
    # 全局变量存储当前模型
    app.current_predictor = None
    app.current_model_name = None
    app.loaded_models = {}  # 存储所有已加载的模型 {model_name: predictor_instance}
    
    # 尝试加载所有已保存的模型
    try:
        import glob
        model_files = glob.glob('models/saved_models/greenhouse_*_model.pkl')
        
        if model_files:
            print(f"\n{'='*60}")
            print("正在加载所有已训练的模型...")
            print(f"{'='*60}\n")
            
            for model_file in model_files:
                try:
                    # 提取模型名称
                    model_name = os.path.basename(model_file).replace('greenhouse_', '').replace('_model.pkl', '')
                    
                    print(f"正在加载模型：{model_name}...")
                    predictor = GrowthPredictor()
                    predictor.load_model(model_file)
                    
                    # 存储到字典中
                    app.loaded_models[model_name] = predictor
                    print(f"✓ 模型 {model_name} 加载成功\n")
                    
                except Exception as e:
                    print(f"✗ 模型 {model_name} 加载失败：{e}\n")
                    continue
            
            # 设置默认使用第一个加载的模型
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
    
    @login_manager.user_loader
    def load_user(user_id):
        # 使用新的 db.session.get() 方法替代已弃用的 User.query.get()
        return db.session.get(User, int(user_id))
    
    # ==================== 路由定义 ====================
    
    @app.route('/')
    def index():
        """首页 - 登录/注册"""
        return render_template('index.html')
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        """仪表板页面"""
        return render_template('dashboard.html')
    
    # ========== 用户管理模块 ==========
    
    @app.route('/api/register', methods=['POST'])
    def register():
        """用户注册"""
        try:
            data = request.json
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            role = data.get('role', 'user')  # 默认为普通用户
            
            if not username or not email or not password:
                return jsonify({'error': '用户名、邮箱和密码为必填项'}), 400
            
            # 检查用户名是否已存在
            if User.query.filter_by(username=username).first():
                return jsonify({'error': '用户名已存在'}), 400
            
            # 检查邮箱是否已存在
            if User.query.filter_by(email=email).first():
                return jsonify({'error': '邮箱已被注册'}), 400
            
            # 创建新用户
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
    
    @app.route('/api/login', methods=['POST'])
    def login():
        """用户登录"""
        try:
            data = request.json
            username = data.get('username')
            password = data.get('password')
            
            user = User.query.filter_by(username=username).first()
            
            if user and bcrypt.check_password_hash(user.password_hash, password):
                login_user(user)
                return jsonify({
                    'message': '登录成功',
                    'user': user.to_dict()
                })
            else:
                return jsonify({'error': '用户名或密码错误'}), 401
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/logout', methods=['POST'])
    @login_required
    def logout():
        """用户登出"""
        logout_user()
        return jsonify({'message': '已退出登录'})
    
    @app.route('/api/user/info', methods=['GET'])
    @login_required
    def get_user_info():
        """获取当前用户信息"""
        return jsonify({'user': current_user.to_dict()})
    
    @app.route('/api/user/update', methods=['PUT'])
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
    
    # ========== 数据管理模块 ==========
    
    @app.route('/api/data/upload', methods=['POST'])
    @login_required
    def upload_data():
        """上传数据文件"""
        try:
            if 'file' not in request.files:
                return jsonify({'error': '未找到上传文件'}), 400
            
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': '未选择文件'}), 400
            
            if not file.filename.endswith('.csv'):
                return jsonify({'error': '仅支持 CSV 格式文件'}), 400
            
            # 保存文件
            filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # 记录数据集
            dataset = Dataset(
                name=file.filename,
                file_path=filepath,
                user_id=current_user.id,
                records_count=count_csv_rows(filepath)
            )
            db.session.add(dataset)
            db.session.commit()
            
            return jsonify({
                'message': '文件上传成功',
                'dataset': dataset.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/data/preprocess', methods=['POST'])
    @login_required
    def preprocess_data():
        """数据预处理"""
        try:
            data = request.json
            file_path = data.get('file_path')
            
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': '文件不存在'}), 400
            
            # 执行预处理
            preprocessor = DataPreprocessor()
            df, report, encoded_info = preprocessor.full_pipeline(file_path)
            
            if df is None:
                return jsonify({'error': '预处理失败'}), 500
            
            # 保存预处理后的数据
            processed_filename = f"processed_{os.path.basename(file_path)}"
            processed_path = os.path.join('data/processed', processed_filename)
            df.to_csv(processed_path, index=False)
            
            print(f"\n类别编码信息:")
            print(encoded_info)
            
            return jsonify({
                'message': '预处理完成',
                'report': report,
                'encoded_info': encoded_info,
                'processed_file': processed_path
            })
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/data/view', methods=['POST'])
    @login_required
    def view_data():
        """查看数据"""
        try:
            data = request.json
            file_path = data.get('file_path')
            page = data.get('page', 1)
            per_page = data.get('per_page', 20)
            
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': '文件不存在'}), 400
            
            df = pd.read_csv(file_path)
            
            # 分页
            start = (page - 1) * per_page
            end = start + per_page
            paginated_df = df.iloc[start:end]
            
            return jsonify({
                'total': len(df),
                'pages': (len(df) + per_page - 1) // per_page,
                'current_page': page,
                'data': paginated_df.to_dict('records'),
                'columns': df.columns.tolist()
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/data/export/<int:dataset_id>', methods=['GET'])
    @login_required
    def export_data(dataset_id):
        """导出数据集"""
        try:
            dataset = Dataset.query.get_or_404(dataset_id)
            
            # 权限检查
            if current_user.role != 'admin' and dataset.user_id != current_user.id:
                return jsonify({'error': '无权限访问该数据集'}), 403
            
            return send_from_directory(
                os.path.dirname(dataset.file_path),
                os.path.basename(dataset.file_path),
                as_attachment=True
            )
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/datasets/my', methods=['GET'])
    @login_required
    def get_my_datasets():
        """获取当前用户的数据集"""
        try:
            print(f"\n[DEBUG] 当前用户 ID: {current_user.id}, 用户名：{current_user.username}")
            
            # 管理员可以看到所有数据集，普通用户只能看自己的
            if current_user.role == 'admin':
                datasets = db.session.query(Dataset).order_by(Dataset.upload_time.desc()).all()
                print(f"[DEBUG] 管理员模式，查询到 {len(datasets)} 个数据集")
            else:
                datasets = db.session.query(Dataset).filter_by(user_id=current_user.id).order_by(Dataset.upload_time.desc()).all()
                print(f"[DEBUG] 用户模式，查询到 {len(datasets)} 个数据集")
            
            datasets_data = []
            for d in datasets:
                try:
                    datasets_data.append(d.to_dict())
                except Exception as e:
                    print(f"[DEBUG] 数据集 {d.id} 转换失败：{e}")
                    continue
            
            print(f"[DEBUG] 返回 {len(datasets_data)} 个数据集")
            
            return jsonify({
                'datasets': datasets_data,
                'total': len(datasets_data)
            })
        except Exception as e:
            print(f"[DEBUG] 查询失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
        
    @app.route('/api/model/info', methods=['GET'])
    @login_required
    def get_model_info():
        """获取当前模型信息（包括准确率）"""
        try:
            import json
                
            # 尝试加载模型性能数据
            model_comparison_path = 'models/saved_models/model_comparison.json'
            if os.path.exists(model_comparison_path):
                with open(model_comparison_path, 'r', encoding='utf-8') as f:
                    comparison_data = json.load(f)
                    
                # 返回最佳模型的信息
                models = comparison_data.get('models', [])
                best_model_name = comparison_data.get('best_model', 'random_forest')
                    
                # 找到最佳模型的准确率
                best_model = next((m for m in models if m['model_name'] == best_model_name), None)
                    
                if best_model:
                    return jsonify({
                        'model_name': best_model_name,
                        'accuracy': best_model.get('accuracy', 0.0),
                        'precision': best_model.get('precision', 0.0),
                        'recall': best_model.get('recall', 0.0),
                        'f1_score': best_model.get('f1_score', 0.0),
                        'message': '模型性能数据加载成功'
                    })
                
            # 如果没有对比数据，尝试从单个模型文件加载
            model_info_path = 'models/saved_models/greenhouse_random_forest_info.json'
            if os.path.exists(model_info_path):
                with open(model_info_path, 'r', encoding='utf-8') as f:
                    info = json.load(f)
                    
                return jsonify({
                    'model_name': 'random_forest',
                    'accuracy': 1.0,  # 默认值
                    'message': '模型已加载但无详细性能数据'
                })
                
            return jsonify({
                'message': '暂无模型信息，请先训练模型',
                'accuracy': None
            }), 404
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500
        
    # ========== 生长等级预测模块 ==========
    
    @app.route('/api/predict/train', methods=['POST'])
    @login_required
    def train_model():
        """训练预测模型"""
        try:
            data = request.json
            file_path = data.get('file_path')
            model_name = data.get('model_name', 'random_forest')
            
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': '文件不存在'}), 400
            
            # 加载数据
            df = pd.read_csv(file_path)
            
            # 训练模型
            predictor = GrowthPredictor()
            X, y = predictor.prepare_data(df)
            result = predictor.train_model(X, y, model_name=model_name)
            
            # 保存模型
            model_path = predictor.save_model(model_name)
            
            # 保存到应用全局变量
            app.current_predictor = predictor
            app.current_model_name = model_name
            
            return jsonify({
                'message': '模型训练完成',
                'metrics': result['metrics'],
                'cv_scores': result['cv_scores'],
                'model_path': model_path
            })
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/predict/compare', methods=['POST'])
    @login_required
    def compare_models():
        """对比多个模型"""
        try:
            data = request.json
            file_path = data.get('file_path')
            
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': '文件不存在'}), 400
            
            # 加载数据
            df = pd.read_csv(file_path)
            
            # 训练并对比模型
            predictor = GrowthPredictor()
            X, y = predictor.prepare_data(df)
            results, best_model = predictor.compare_models(X, y)
            
            # 保存最佳模型
            predictor.save_model(best_model)
            app.current_predictor = predictor
            app.current_model_name = best_model
            
            return jsonify({
                'message': '模型对比完成',
                'results': results,
                'best_model': best_model
            })
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/predict/single', methods=['POST'])
    @login_required
    def predict_single():
        """单样本预测"""
        try:
            data = request.json
            input_data = data.get('input_data')
            model_name = data.get('model_name')  # 支持指定模型名称
            
            if not input_data:
                return jsonify({'error': '请输入预测数据'}), 400
            
            # 如果没有加载模型，需要重新加载
            if not app.loaded_models:
                return jsonify({'error': '请先训练或加载模型'}), 400
            
            # 如果指定了模型名称且与当前加载的模型不同，则切换到该模型
            if model_name and model_name != app.current_model_name:
                if model_name in app.loaded_models:
                    print(f"\n[模型切换] 从 {app.current_model_name} 切换到 {model_name}")
                    app.current_predictor = app.loaded_models[model_name]
                    app.current_model_name = model_name
                    print(f"[模型切换] 切换成功")
                else:
                    return jsonify({'error': f'模型 {model_name} 不存在，请先训练该模型'}), 404
            elif not model_name:
                # 如果用户没有指定模型，使用默认模型（第一个加载的）
                if app.current_predictor is None:
                    default_model_name = list(app.loaded_models.keys())[0]
                    app.current_predictor = app.loaded_models[default_model_name]
                    app.current_model_name = default_model_name
            
            print(f"\n[API 预测] 使用模型：{app.current_model_name}")
            default_values = {
                'ADWR': 1.00,
                'PDMVG': 22.67,
                'ARL': 18.07,
                'AWWR': 2.91,
                'ADWV': 0.29,
                'PDMRG': 34.92
            }
            for key, value in default_values.items():
                if key not in input_data:
                    input_data[key] = value
            
            print(f"\n[API 预测] 请求模型：{model_name or '自动（使用当前模型）'}")
            print(f"[API 预测] 当前加载的模型：{app.current_model_name}")
            
            # 预测 - 支持指定模型
            result = app.current_predictor.predict_single(input_data, model_name)
            used_model = model_name or app.current_model_name
            
            # 保存预测记录
            record = PredictionRecord(
                user_id=current_user.id,
                input_data=json.dumps(input_data),
                predicted_class=str(result['predicted_class']),  # 转换为字符串
                confidence=float(result['confidence']),  # 确保是 float
                model_used=used_model
            )
            db.session.add(record)
            db.session.commit()
            
            # 转换结果为可 JSON 序列化的格式
            response_result = {
                'predicted_class': str(result['predicted_class']),
                'confidence': float(result['confidence']),
                'probabilities': {str(k): float(v) for k, v in result['probabilities'].items()}
            }
            
            return jsonify({
                'message': '预测完成',
                'result': response_result,
                'model_used': used_model,
                'record_id': record.id
            })
            
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/predict/batch', methods=['POST'])
    @login_required
    def predict_batch():
        """批量预测"""
        try:
            data = request.json
            file_path = data.get('file_path')
            
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': '文件不存在'}), 400
            
            # 如果没有加载模型，尝试加载默认模型
            if not hasattr(app, 'current_predictor') or app.current_predictor is None:
                try:
                    from models.predictor import GrowthPredictor
                    predictor = GrowthPredictor()
                    predictor.load_model('models/saved_models/greenhouse_random_forest_model.pkl')
                    app.current_predictor = predictor
                    app.current_model_name = 'random_forest'
                except Exception as e:
                    return jsonify({'error': '请先训练或加载模型'}), 400
            
            # 读取 CSV 文件
            df = pd.read_csv(file_path)
            
            # 批量预测
            predictor = app.current_predictor
            predictions = []
            
            for index, row in df.iterrows():
                try:
                    # 转换为字典
                    input_data = row.to_dict()
                    
                    # 预测
                    result = predictor.predict_single(input_data)
                    
                    # 保存预测记录
                    record = PredictionRecord(
                        user_id=current_user.id,
                        input_data=json.dumps(input_data, ensure_ascii=False),
                        predicted_class=result['predicted_class'],
                        confidence=result['confidence'],
                        model_used=app.current_model_name
                    )
                    db.session.add(record)
                    
                    # 将 NumPy 类型转换为 Python 原生类型
                    input_data_clean = {}
                    for k, v in input_data.items():
                        if hasattr(v, 'item'):
                            input_data_clean[k] = v.item()
                        else:
                            input_data_clean[k] = v
                    
                    predictions.append({
                        'row': int(index + 1),
                        'input_data': input_data_clean,
                        'predicted_class': int(result['predicted_class']) if hasattr(result['predicted_class'], 'item') else result['predicted_class'],
                        'confidence': float(result['confidence']),
                        'probabilities': {str(k): float(v) for k, v in result['probabilities'].items()}
                    })
                except Exception as e:
                    print(f"第{index+1}行预测失败：{e}")
                    continue
            
            db.session.commit()
            
            return jsonify({
                'message': f'批量预测完成，成功预测 {len(predictions)} 条记录',
                'predictions': predictions,
                'total': len(predictions)
            })
            
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    # ========== 可视化模块 ==========
    
    @app.route('/api/visualize/distribution', methods=['POST'])
    @login_required
    def visualize_distribution():
        """类别分布可视化 - 从数据库查询预测记录"""
        try:
            # 直接从数据库查询该用户的所有预测记录
            records = PredictionRecord.query.filter_by(user_id=current_user.id).all()
            
            if not records:
                return jsonify({
                    'error': '暂无预测记录，请先进行预测',
                    'labels': [],
                    'values': []
                }), 404
            
            # 统计预测的类别分布
            class_distribution = {}
            for record in records:
                cls = str(record.predicted_class)
                class_distribution[cls] = class_distribution.get(cls, 0) + 1
            
            print(f"[类别分布] 从数据库中找到 {sum(class_distribution.values())} 条预测记录")
            
            return jsonify({
                'distribution': class_distribution,
                'labels': list(class_distribution.keys()),
                'values': list(class_distribution.values()),
                'total': sum(class_distribution.values()),
                'source': 'database'
            })
            
        except Exception as e:
            print(f"[错误] 分布可视化失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/visualize/correlation', methods=['POST'])
    @login_required
    def visualize_correlation():
        """特征相关性分析 - 从数据库查询预测记录"""
        try:
            # 从数据库查询该用户的所有预测记录
            records = PredictionRecord.query.filter_by(user_id=current_user.id).all()
            
            if not records:
                return jsonify({
                    'error': '暂无预测记录，请先进行预测',
                    'correlation_matrix': {}
                }), 404
            
            # 从预测记录中提取所有特征数据
            import json
            features_data = {}
            feature_names = ['ACHP', 'PHR', 'AWWGV', 'ALAP', 'ANPL', 'ARD']
            
            for record in records:
                try:
                    input_data = json.loads(record.input_data)
                    for feat in feature_names:
                        if feat in input_data:
                            if feat not in features_data:
                                features_data[feat] = []
                            features_data[feat].append(float(input_data[feat]))
                except:
                    continue
            
            if not features_data:
                return jsonify({
                    'error': '无法提取特征数据',
                    'correlation_matrix': {}
                }), 404
            
            # 计算相关系数矩阵
            import numpy as np
            correlation_matrix = {}
            
            for feat1 in feature_names:
                correlation_matrix[feat1] = {}
                for feat2 in feature_names:
                    if feat1 in features_data and feat2 in features_data:
                        # 计算皮尔逊相关系数
                        data1 = features_data[feat1]
                        data2 = features_data[feat2]
                        
                        if len(data1) > 1 and len(data2) > 1:
                            mean1 = sum(data1) / len(data1)
                            mean2 = sum(data2) / len(data2)
                            
                            numerator = sum((d1 - mean1) * (d2 - mean2) for d1, d2 in zip(data1, data2))
                            denom1 = sum((d - mean1) ** 2 for d in data1) ** 0.5
                            denom2 = sum((d - mean2) ** 2 for d in data2) ** 0.5
                            
                            if denom1 > 0 and denom2 > 0:
                                corr = numerator / (denom1 * denom2)
                                correlation_matrix[feat1][feat2] = round(corr, 3)
                            else:
                                correlation_matrix[feat1][feat2] = 0.0
                        else:
                            correlation_matrix[feat1][feat2] = 0.0
                    else:
                        correlation_matrix[feat1][feat2] = 0.0
            
            return jsonify({
                'correlation_matrix': correlation_matrix,
                'features': feature_names,
                'total_records': len(records)
            })
            
        except Exception as e:
            print(f"[错误] 相关性分析失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/visualize/trend', methods=['POST'])
    @login_required
    def visualize_trend():
        """数据趋势分析 - 从数据库查询预测记录中的特征数据"""
        try:
            data = request.json
            feature = data.get('feature')  # 要分析的特征
            
            # 从数据库查询该用户的所有预测记录
            records = PredictionRecord.query.filter_by(user_id=current_user.id).all()
            
            if not records:
                return jsonify({
                    'error': '暂无预测记录，请先进行预测',
                    'data': []
                }), 404
            
            # 从预测记录中提取特征数据
            import json
            feature_values = []
            for record in records:
                try:
                    input_data = json.loads(record.input_data)
                    if feature and feature in input_data:
                        feature_values.append(float(input_data[feature]))
                except:
                    continue
            
            if not feature_values:
                return jsonify({
                    'error': f'未找到特征 {feature} 的数据',
                    'data': []
                }), 404
            
            # 取前 100 个数据点
            sample_data = feature_values[:100]
            labels = list(range(1, len(sample_data) + 1))
            
            return jsonify({
                'feature': feature,
                'labels': labels,
                'data': sample_data,
                'min': float(min(sample_data)),
                'max': float(max(sample_data)),
                'mean': float(sum(sample_data) / len(sample_data)),
                'std': float((sum((x - sum(sample_data) / len(sample_data)) ** 2 for x in sample_data) / len(sample_data)) ** 0.5),
                'total_records': len(records)
            })
            
        except Exception as e:
            print(f"[错误] 趋势可视化失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/visualize/scatter', methods=['POST'])
    @login_required
    def visualize_scatter():
        """散点图分析"""
        try:
            data = request.json
            file_path = data.get('file_path')
            x_feature = data.get('x_feature')
            y_feature = data.get('y_feature')
            color_by = data.get('color_by', 'Class')  # 按类别着色
            
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': '文件不存在'}), 400
            
            df = pd.read_csv(file_path)
            
            # 采样避免数据量过大
            if len(df) > 500:
                df = df.sample(n=500, random_state=42)
            
            scatter_data = []
            for cls in df[color_by].unique():
                cls_data = df[df[color_by] == cls]
                scatter_data.append({
                    'class': str(cls),
                    'x': cls_data[x_feature].tolist() if x_feature else [],
                    'y': cls_data[y_feature].tolist() if y_feature else []
                })
            
            return jsonify({
                'x_feature': x_feature,
                'y_feature': y_feature,
                'color_by': color_by,
                'data': scatter_data
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/visualize/boxplot', methods=['POST'])
    @login_required
    def visualize_boxplot():
        """箱线图分析"""
        try:
            data = request.json
            file_path = data.get('file_path')
            feature = data.get('feature')
            group_by = data.get('group_by', 'Class')
            
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': '文件不存在'}), 400
            
            df = pd.read_csv(file_path)
            
            # 按类别分组统计
            boxplot_data = []
            for group in sorted(df[group_by].unique()):
                group_data = df[df[group_by] == group][feature]
                boxplot_data.append({
                    'group': str(group),
                    'values': group_data.tolist(),
                    'min': float(group_data.min()),
                    'q1': float(group_data.quantile(0.25)),
                    'median': float(group_data.median()),
                    'q3': float(group_data.quantile(0.75)),
                    'max': float(group_data.max()),
                    'mean': float(group_data.mean())
                })
            
            return jsonify({
                'feature': feature,
                'group_by': group_by,
                'data': boxplot_data
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    # ========== 系统管理模块 (管理员) ==========
    
    @app.route('/admin')
    @login_required
    def admin_panel():
        """管理员后台页面"""
        return render_template('admin.html')
    
    @app.route('/api/admin/users', methods=['GET'])
    @login_required
    def get_all_users():
        """获取所有用户 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        users = User.query.all()
        return jsonify({
            'users': [user.to_dict() for user in users]
        })
    
    @app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
    @login_required
    def delete_user(user_id):
        """删除用户 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        # 不能删除自己
        if user_id == current_user.id:
            return jsonify({'error': '不能删除自己的账户'}), 400
        
        user = User.query.get_or_404(user_id)
        
        # 不能删除其他管理员
        if user.role == 'admin':
            return jsonify({'error': '不能删除管理员账户'}), 400
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'message': '删除成功'})
    
    @app.route('/api/admin/datasets', methods=['GET'])
    @login_required
    def get_all_datasets():
        """获取所有数据集 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        datasets = Dataset.query.all()
        return jsonify({
            'datasets': [ds.to_dict() for ds in datasets]
        })
    
    @app.route('/api/admin/datasets/<int:dataset_id>/set-processed', methods=['POST'])
    @login_required
    def set_dataset_processed(dataset_id):
        """设置数据集状态为已处理 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        dataset = Dataset.query.get_or_404(dataset_id)
        dataset.is_processed = True
        db.session.commit()
        
        return jsonify({'message': '状态已更新'})
    
    @app.route('/api/admin/datasets/<int:dataset_id>/set-unprocessed', methods=['POST'])
    @login_required
    def set_dataset_unprocessed(dataset_id):
        """设置数据集状态为未处理 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        dataset = Dataset.query.get_or_404(dataset_id)
        dataset.is_processed = False
        db.session.commit()
        
        return jsonify({'message': '状态已更新'})
    
    @app.route('/api/admin/datasets/<int:dataset_id>', methods=['DELETE'])
    @login_required
    def delete_dataset(dataset_id):
        """删除数据集 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        dataset = Dataset.query.get_or_404(dataset_id)
        
        # 删除关联的预测记录
        PredictionRecord.query.filter_by(user_id=dataset.user_id).delete()
        
        # 删除数据集
        db.session.delete(dataset)
        db.session.commit()
        
        return jsonify({'message': '删除成功'})
    
    @app.route('/api/admin/predictions', methods=['GET'])
    @login_required
    def get_all_predictions():
        """获取所有预测记录 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        predictions = PredictionRecord.query.all()
        
        # 手动转换为字典，确保所有字段都是 JSON 可序列化的
        result = []
        for pred in predictions:
            try:
                pred_dict = {
                    'id': int(pred.id),
                    'user_id': int(pred.user_id),
                    'input_data': str(pred.input_data) if pred.input_data else '',
                    'predicted_class': str(pred.predicted_class),
                    'confidence': float(pred.confidence) if pred.confidence else 0.0,
                    'model_used': str(pred.model_used) if pred.model_used else '',
                    'created_at': pred.created_at.strftime('%Y-%m-%d %H:%M:%S') if pred.created_at else None
                }
                result.append(pred_dict)
            except Exception as e:
                print(f"转换预测记录失败：{e}")
                continue
        
        return jsonify({'predictions': result})
    
    # ========== 预测记录管理 ==========
    
    @app.route('/api/predictions/my', methods=['GET'])
    @login_required
    def get_my_predictions():
        """获取我的预测记录"""
        # 获取总数（用于显示预测次数）
        total_count = PredictionRecord.query.filter_by(user_id=current_user.id).count()
        
        # 获取所有记录（用于显示列表）
        predictions = PredictionRecord.query.filter_by(
            user_id=current_user.id
        ).order_by(PredictionRecord.created_at.desc()).all()
        
        # 手动转换为字典，确保所有字段都是 JSON 可序列化的
        result = []
        for pred in predictions:
            try:
                pred_dict = {
                    'id': int(pred.id),
                    'user_id': int(pred.user_id),
                    'input_data': str(pred.input_data) if pred.input_data else '',
                    'predicted_class': str(pred.predicted_class),
                    'confidence': float(pred.confidence) if pred.confidence else 0.0,
                    'model_used': str(pred.model_used) if pred.model_used else '',
                    'created_at': pred.created_at.strftime('%Y-%m-%d %H:%M:%S') if pred.created_at else None
                }
                result.append(pred_dict)
            except Exception as e:
                print(f"转换预测记录失败：{e}")
                continue
        
        return jsonify({
            'predictions': result,
            'total': total_count  # 返回总数
        })
    
    @app.route('/api/predictions/<int:record_id>', methods=['DELETE'])
    @login_required
    def delete_prediction(record_id):
        """删除预测记录"""
        record = PredictionRecord.query.get_or_404(record_id)
        
        # 权限检查
        if current_user.role != 'admin' and record.user_id != current_user.id:
            return jsonify({'error': '无权限删除该记录'}), 403
        
        db.session.delete(record)
        db.session.commit()
        
        return jsonify({'message': '删除成功'})
    
    # ========== 模型管理和分析 API ==========
    
    @app.route('/api/admin/models/comparison', methods=['GET'])
    @login_required
    def get_model_comparison():
        """获取模型对比数据 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        import json
        try:
            with open('models/saved_models/model_comparison.json', 'r', encoding='utf-8') as f:
                comparison_data = json.load(f)
            return jsonify(comparison_data)
        except FileNotFoundError:
            return jsonify({'models': [], 'message': '暂无对比数据'})
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/admin/models/train', methods=['POST'])
    @login_required
    def train_all_models():
        """重新训练所有模型 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        import subprocess
        import threading
        
        def run_training():
            try:
                subprocess.run(['python', 'train_multiple_models.py'], 
                             capture_output=True, text=True, timeout=300)
                print("模型训练完成")
            except Exception as e:
                print(f"模型训练失败：{e}")
        
        # 在后台线程中运行训练
        thread = threading.Thread(target=run_training)
        thread.start()
        
        return jsonify({
            'message': '训练已开始，将在后台运行',
            'status': 'running'
        })
    
    @app.route('/api/admin/analysis/correlation', methods=['GET'])
    @login_required
    def get_correlation_analysis():
        """获取特征相关性分析数据 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        import json
        try:
            with open('models/saved_models/correlation_analysis.json', 'r', encoding='utf-8') as f:
                analysis_data = json.load(f)
            return jsonify(analysis_data)
        except FileNotFoundError:
            return jsonify({'message': '暂无分析数据'})
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/admin/analysis/run-correlation', methods=['POST'])
    @login_required
    def run_correlation_analysis():
        """运行特征相关性分析 (仅管理员)"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        import subprocess
        try:
            result = subprocess.run(['python', 'analyze_correlation.py'], 
                                  capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                return jsonify({'message': '分析完成', 'status': 'success'})
            else:
                return jsonify({'error': result.stderr}), 500
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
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
        print("已创建默认管理员账户：admin / 请在本地配置初始密码")


def count_csv_rows(file_path):
    """统计 CSV 文件行数"""
    try:
        df = pd.read_csv(file_path)
        return len(df)
    except:
        return 0


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
