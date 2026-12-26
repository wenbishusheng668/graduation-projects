"""
预测模块 API 路由
"""
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
import os
import json
import pandas as pd
import traceback
from datetime import datetime

predict_bp = Blueprint('predict', __name__, url_prefix='/api/predict')


def init_predict_routes(app, db, GrowthPredictor, PredictionRecord, SystemLog, log_action, Dataset, ModelInfo):
    """初始化预测模块路由"""
    
    @predict_bp.route('/train', methods=['POST'])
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
            
            # 目标变量编码
            from sklearn.preprocessing import LabelEncoder
            label_encoder = LabelEncoder()
            df['Class'] = label_encoder.fit_transform(df['Class'])
            print(f"目标变量编码完成，类别映射：{dict(zip(label_encoder.classes_, range(len(label_encoder.classes_))))}")
            
            # 训练模型
            predictor = GrowthPredictor()
            X, y = predictor.prepare_data(df)
            result = predictor.train_model(X, y, model_name=model_name)
            
            # 保存模型（包含用户ID，避免不同用户的模型互相覆盖）
            model_path = predictor.save_model(model_name, user_id=current_user.id)
            
            # 保存模型信息到数据库
            import json
            model_info = ModelInfo(
                model_name=model_name,
                model_type=model_name,
                user_id=current_user.id,
                accuracy=result['metrics']['accuracy'],
                precision=result['metrics']['precision'],
                recall=result['metrics']['recall'],
                f1_score=result['metrics']['f1'],
                cv_scores=json.dumps(result['cv_scores']),
                training_samples=len(X),
                features=json.dumps(X.columns.tolist()),
                file_path=model_path
            )
            db.session.add(model_info)
            db.session.commit()
            
            # 保存到应用全局变量
            app.current_predictor = predictor
            app.current_model_name = model_name
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='train_model',
                module='prediction',
                status='success',
                description=f'训练 {model_name} 模型',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'message': '模型训练完成',
                'metrics': result['metrics'],
                'cv_scores': result['cv_scores'],
                'model_path': model_path
            })
            
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @predict_bp.route('/compare', methods=['POST'])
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
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='compare_models',
                module='prediction',
                status='success',
                description=f'模型对比，最佳模型：{best_model}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'message': '模型对比完成',
                'results': results,
                'best_model': best_model
            })
            
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @predict_bp.route('/single', methods=['POST'])
    @login_required
    def predict_single():
        """单样本预测"""
        try:
            data = request.json
            input_data = data.get('input_data')
            model_name = data.get('model_name')
            
            if not input_data:
                return jsonify({'error': '请输入预测数据'}), 400
            
            # 检查模型是否加载
            if not app.loaded_models:
                return jsonify({'error': '请先训练或加载模型'}), 400
            
            # 切换模型（如果指定了不同的模型）
            if model_name and model_name != app.current_model_name:
                if model_name in app.loaded_models:
                    print(f"\n[模型切换] 从 {app.current_model_name} 切换到 {model_name}")
                    app.current_predictor = app.loaded_models[model_name]
                    app.current_model_name = model_name
                else:
                    return jsonify({'error': f'模型 {model_name} 不存在'}), 404
            elif not model_name and app.current_predictor is None:
                default_model_name = list(app.loaded_models.keys())[0]
                app.current_predictor = app.loaded_models[default_model_name]
                app.current_model_name = default_model_name
            
            # 填充默认值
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
            
            # 预测（注意：model_name 必须作为关键字参数传递）
            result = app.current_predictor.predict_single(input_data, model_name=model_name)
            used_model = model_name or app.current_model_name
            
            # 保存预测记录
            record = PredictionRecord(
                user_id=current_user.id,
                input_data=json.dumps(input_data),
                predicted_class=str(result['predicted_class']),
                confidence=float(result['confidence']),
                model_used=used_model
            )
            db.session.add(record)
            db.session.commit()
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='single_predict',
                module='prediction',
                status='success',
                description=f'单样本预测 - {used_model}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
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
    
    @predict_bp.route('/batch', methods=['POST'])
    @login_required
    def predict_batch():
        """批量预测"""
        try:
            data = request.json
            file_path = data.get('file_path')
            dataset_id = data.get('dataset_id')  # 获取数据集 ID
            model_name = data.get('model_name')
            
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': '文件不存在'}), 400
            
            # 检查模型
            if not app.loaded_models:
                return jsonify({'error': '请先训练或加载模型'}), 400
            
            # 切换模型（如果指定了不同的模型）
            if model_name and model_name != app.current_model_name:
                if model_name in app.loaded_models:
                    print(f"\n[批量预测] 切换到模型：{model_name}")
                    app.current_predictor = app.loaded_models[model_name]
                    app.current_model_name = model_name
                else:
                    return jsonify({'error': f'模型 {model_name} 不存在'}), 404
            
            # 读取 CSV 文件
            df = pd.read_csv(file_path)
            
            predictor = app.current_predictor
            
            # 准备特征数据（排除非特征列）
            exclude_cols = ['Random', 'Class']
            feature_cols = [col for col in df.columns if col not in exclude_cols]
            X = df[feature_cols]
            
            predictions = []
            success_count = 0
            error_count = 0
            
            # 逐行预测
            for index, row in df.iterrows():
                try:
                    # 提取特征数据
                    input_data = row[feature_cols].to_dict()
                    
                    # 单样本预测（不再使用标准化）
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
                    
                    # 数据清洗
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
                    success_count += 1
                    
                except Exception as e:
                    print(f"第{index+1}行预测失败：{e}")
                    error_count += 1
                    continue
            
            # 如果提供了 dataset_id，更新数据集状态为已处理
            if dataset_id:
                dataset = Dataset.query.get(dataset_id)
                if dataset:
                    dataset.is_processed = True
                    print(f"[批量预测] 已更新数据集 {dataset_id} 状态为已处理")
            
            db.session.commit()
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='batch_predict',
                module='prediction',
                status='success',
                description=f'批量预测 - 成功{success_count}条，失败{error_count}条，使用模型：{app.current_model_name}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'message': f'批量预测完成，成功预测 {success_count} 条记录',
                'predictions': predictions,
                'total': len(predictions),
                'error_count': error_count,
                'model_used': app.current_model_name
            })
            
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @predict_bp.route('/export', methods=['GET'])
    @login_required
    def export_predictions():
        """导出预测记录"""
        try:
            from io import BytesIO
            from flask import make_response
            
            # 获取筛选参数
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            model_used = request.args.get('model_used')
            
            # 查询预测记录
            query = PredictionRecord.query.filter_by(user_id=current_user.id)
            
            if start_date:
                query = query.filter(PredictionRecord.created_at >= start_date)
            if end_date:
                query = query.filter(PredictionRecord.created_at <= end_date)
            if model_used:
                query = query.filter_by(model_used=model_used)
            
            predictions = query.order_by(PredictionRecord.created_at.desc()).all()
            
            # 构建 CSV 内容
            lines = []
            # 表头
            lines.append('ID，用户 ID，预测类别，置信度，使用模型，创建时间')
            
            # 数据行
            for pred in predictions:
                line = f'{pred.id},{pred.user_id},{pred.predicted_class},{pred.confidence},{pred.model_used},{pred.created_at.strftime("%Y-%m-%d %H:%M:%S")}'
                lines.append(line)
            
            # 使用 UTF-8 BOM 编码，确保 Excel 正确识别中文
            csv_content = '\n'.join(lines) + '\n'
            csv_bytes = csv_content.encode('utf-8-sig')  # UTF-8 with BOM
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='export_predictions',
                module='prediction',
                status='success',
                description=f'导出 {len(predictions)} 条预测记录',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            # 返回 CSV 文件
            response = make_response(csv_bytes)
            response.headers['Content-Disposition'] = f'attachment; filename=predictions_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            response.headers['Content-Type'] = 'text/csv; charset=utf-8'
            return response
            
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @predict_bp.route('/history', methods=['GET'])
    @login_required
    def get_prediction_history():
        """获取预测历史记录"""
        try:
            # 获取筛选和分页参数
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            model_used = request.args.get('model_used')
            predicted_class = request.args.get('predicted_class')
            
            # 构建查询
            query = PredictionRecord.query.filter_by(user_id=current_user.id)
            
            if start_date:
                query = query.filter(PredictionRecord.created_at >= start_date)
            if end_date:
                query = query.filter(PredictionRecord.created_at <= end_date)
            if model_used:
                query = query.filter_by(model_used=model_used)
            if predicted_class:
                query = query.filter_by(predicted_class=predicted_class)
            
            # 按时间倒序排序并分页
            pagination = query.order_by(
                PredictionRecord.created_at.desc()
            ).paginate(page=page, per_page=per_page, error_out=False)
            
            predictions = []
            for pred in pagination.items:
                import json as json_module
                try:
                    input_data = json_module.loads(pred.input_data)
                except:
                    input_data = {}
                
                predictions.append({
                    'id': pred.id,
                    'user_id': pred.user_id,
                    'input_data': input_data,
                    'predicted_class': pred.predicted_class,
                    'confidence': pred.confidence,
                    'model_used': pred.model_used,
                    'created_at': pred.created_at.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            return jsonify({
                'predictions': predictions,
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': page
            })
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @predict_bp.route('/model-performance', methods=['GET'])
    @login_required
    def get_model_performance():
        """获取模型性能数据（支持指定模型）"""
        try:
            import json as json_module
            
            # 获取请求参数，支持指定模型名称
            model_name = request.args.get('model_name', None)
            
            # 从 JSON 文件加载模型性能数据
            json_path = os.path.join('models', 'saved_models', 'model_comparison.json')
            
            if not os.path.exists(json_path):
                return jsonify({'error': '模型性能数据文件不存在'}), 404
            
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json_module.load(f)
            
            # 如果指定了模型名称，只返回该模型的数据
            if model_name and 'models' in data:
                if model_name in data['models']:
                    return jsonify({
                        'model_name': model_name,
                        'metrics': data['models'][model_name].get('metrics', {}),
                        'cv_scores': data['models'][model_name].get('cv_scores', [])
                    })
                else:
                    return jsonify({'error': f'模型 {model_name} 不存在'}), 404
            
            return jsonify(data)
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @predict_bp.route('/feature-importance', methods=['POST'])
    @login_required
    def get_feature_importance():
        """获取特征重要性（支持指定模型）"""
        try:
            data = request.json
            model_name = data.get('model_name')
            file_path = data.get('file_path')
            
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': '文件不存在'}), 400
            
            # 加载数据
            df = pd.read_csv(file_path)
            
            # 创建预测器并准备数据
            predictor = GrowthPredictor()
            X, y = predictor.prepare_data(df)
            
            # 如果没有指定模型或指定了不同的模型，需要训练/加载该模型
            if model_name:
                if model_name not in predictor.models:
                    return jsonify({'error': f'不支持的模型：{model_name}'}), 400
                
                # 训练模型以获取特征重要性
                print(f"\n[特征重要性] 训练模型：{model_name}")
                result = predictor.train_model(X, y, model_name=model_name, use_cv=False)
            else:
                # 使用当前已加载的模型
                if app.current_predictor is None:
                    return jsonify({'error': '请先训练或加载模型'}), 400
                predictor = app.current_predictor
                model_name = app.current_model_name
            
            # 获取特征重要性
            importance_data = predictor.get_feature_importance(model_name=model_name)
            
            return jsonify(importance_data)
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @predict_bp.route('/confusion-matrix', methods=['POST'])
    @login_required
    def get_confusion_matrix():
        """获取混淆矩阵（支持指定模型）"""
        try:
            data = request.json
            model_name = data.get('model_name')
            file_path = data.get('file_path')
            test_size = float(data.get('test_size', 0.2))  # 默认 20% 作为测试集
            
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': '文件不存在'}), 400
            
            # 加载数据
            df = pd.read_csv(file_path)
            
            # 创建预测器并准备数据
            predictor = GrowthPredictor()
            X, y = predictor.prepare_data(df)
            
            # 如果没有指定模型或指定了不同的模型，需要训练/加载该模型
            if model_name:
                if model_name not in predictor.models:
                    return jsonify({'error': f'不支持的模型：{model_name}'}), 400
                
                # 训练模型以获取混淆矩阵
                print(f"\n[混淆矩阵] 训练模型：{model_name}")
                result = predictor.train_model(X, y, model_name=model_name, use_cv=False, test_size=test_size)
                
                # 获取测试集和预测结果
                X_test = result['X_test']
                y_test = result['y_test']
            else:
                # 使用当前已加载的模型
                if app.current_predictor is None:
                    return jsonify({'error': '请先训练或加载模型'}), 400
                predictor = app.current_predictor
                model_name = app.current_model_name
                # 重新划分数据集
                from sklearn.model_selection import train_test_split
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=test_size, random_state=42, stratify=y
                )
            
            # 获取混淆矩阵
            cm_data = predictor.get_confusion_matrix(X_test, y_test, model_name=model_name)
            
            return jsonify(cm_data)
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @predict_bp.route('/stats', methods=['GET'])
    @login_required
    def get_prediction_stats():
        """获取预测统计信息"""
        try:
            # 总预测次数
            total_count = PredictionRecord.query.filter_by(user_id=current_user.id).count()
            
            # 按模型统计
            model_stats = db.session.query(
                PredictionRecord.model_used,
                db.func.count(PredictionRecord.id)
            ).filter_by(user_id=current_user.id).group_by(PredictionRecord.model_used).all()
            
            # 按类别统计
            class_stats = db.session.query(
                PredictionRecord.predicted_class,
                db.func.count(PredictionRecord.id)
            ).filter_by(user_id=current_user.id).group_by(PredictionRecord.predicted_class).all()
            
            # 最近 7 天预测趋势
            from datetime import timedelta
            seven_days_ago = datetime.utcnow() - timedelta(days=7)
            trend_data = db.session.query(
                db.func.date(PredictionRecord.created_at),
                db.func.count(PredictionRecord.id)
            ).filter(
                PredictionRecord.user_id == current_user.id,
                PredictionRecord.created_at >= seven_days_ago
            ).group_by(db.func.date(PredictionRecord.created_at)).all()
            
            return jsonify({
                'total_count': total_count,
                'model_stats': [{'model': m, 'count': c} for m, c in model_stats],
                'class_stats': [{'class': c, 'count': cnt} for c, cnt in class_stats],
                'trend_data': [{'date': str(d), 'count': c} for d, c in trend_data]
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @predict_bp.route('/model/info', methods=['GET'])
    @login_required
    def get_model_info():
        """获取当前加载的模型信息"""
        try:
            if not hasattr(app, 'loaded_models') or not app.loaded_models:
                return jsonify({
                    'loaded': False,
                    'models': []
                })
            
            models_info = []
            for model_name, predictor in app.loaded_models.items():
                models_info.append({
                    'model_name': model_name,
                    'is_current': model_name == app.current_model_name,
                    'feature_names': predictor.feature_names if hasattr(predictor, 'feature_names') else [],
                    'class_labels': predictor.class_labels if hasattr(predictor, 'class_labels') else []
                })
            
            return jsonify({
                'loaded': True,
                'current_model': app.current_model_name,
                'models': models_info
            })
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @predict_bp.route('/models', methods=['GET'])
    @login_required
    def get_user_models():
        """获取用户自己训练的模型列表"""
        try:
            # 查询用户自己的模型
            models = ModelInfo.query.filter_by(user_id=current_user.id).order_by(ModelInfo.trained_at.desc()).all()
            
            models_list = []
            for model in models:
                models_list.append(model.to_dict())
            
            return jsonify({
                'models': models_list,
                'total': len(models_list)
            })
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    # 注册蓝图
    app.register_blueprint(predict_bp)
