"""
数据管理模块 API 路由
"""
from flask import Blueprint, request, jsonify, send_from_directory
from flask_login import login_required, current_user
import os
import pandas as pd
import shutil
import datetime
import traceback

data_bp = Blueprint('data', __name__, url_prefix='/api/data')


def init_data_routes(app, db, Dataset, DatasetVersion, log_action, SystemLog):
    """初始化数据管理路由"""
    
    @data_bp.route('/upload', methods=['POST'])
    @login_required
    def upload_data():
        """上传数据文件"""
        try:
            print(f"\n[文件上传] 开始处理...")
            
            if 'file' not in request.files:
                print("[文件上传] 未找到文件")
                return jsonify({'error': '未找到上传文件'}), 400
            
            file = request.files['file']
            print(f"[文件上传] 文件名：{file.filename}")
            
            if file.filename == '':
                print("[文件上传] 文件名为空")
                return jsonify({'error': '未选择文件'}), 400
            
            if not file.filename.endswith('.csv'):
                print("[文件上传] 非 CSV 格式")
                return jsonify({'error': '仅支持 CSV 格式文件'}), 400
            
            # 确保上传目录存在
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            
            filename = f"{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            print(f"[文件上传] 保存路径：{filepath}")
            
            file.save(filepath)
            print(f"[文件上传] 文件已保存")
            
            # 将路径转换为正斜杠格式（避免 JSON 传输时的转义问题）
            filepath = filepath.replace('\\', '/')
            print(f"[文件上传] 规范化路径：{filepath}")
            
            # 统计行数
            records_count = count_csv_rows(filepath)
            print(f"[文件上传] 记录数：{records_count}")
            
            dataset = Dataset(
                name=file.filename,
                file_path=filepath,
                user_id=current_user.id,
                records_count=records_count
            )
            db.session.add(dataset)
            db.session.commit()
            
            print(f"[文件上传] 数据库记录已创建，ID: {dataset.id}")
            
            return jsonify({
                'message': '文件上传成功',
                'dataset': dataset.to_dict()
            }), 201
            
        except Exception as e:
            print(f"[文件上传] 错误：{type(e).__name__}: {e}")
            traceback.print_exc()
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @data_bp.route('/view', methods=['POST'])
    @login_required
    def view_data():
        """查看数据"""
        try:
            data = request.json
            file_path = data.get('file_path')
            page = data.get('page', 1)
            per_page = data.get('per_page', 20)
            
            if not file_path:
                return jsonify({'error': '文件路径不能为空'}), 400
            
            # 转换为绝对路径（处理相对路径）
            if not os.path.isabs(file_path):
                # 使用项目根目录作为基准，先规范化路径避免反斜杠问题
                file_path = os.path.normpath(file_path)
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                file_path = os.path.join(base_dir, file_path)
            
            # 再次规范化路径
            file_path = os.path.normpath(file_path)
            
            if not os.path.exists(file_path):
                print(f"[错误] 文件不存在：{file_path}")
                print(f"[调试] 原始路径：{data.get('file_path')}")
                return jsonify({'error': '文件不存在'}), 404
            
            df = pd.read_csv(file_path)
            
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
    
    @data_bp.route('/add-row', methods=['POST'])
    @login_required
    def add_data_row():
        """手动添加数据行"""
        try:
            data = request.json
            dataset_id = data.get('dataset_id')
            row_data = data.get('row_data')
            
            if not dataset_id or not row_data:
                return jsonify({'error': '数据集 ID 和数据行为必填项'}), 400
            
            dataset = Dataset.query.get_or_404(dataset_id)
            
            if current_user.role != 'admin' and dataset.user_id != current_user.id:
                return jsonify({'error': '无权限操作'}), 403
            
            df = pd.read_csv(dataset.file_path)
            
            missing_columns = set(row_data.keys()) - set(df.columns)
            if missing_columns:
                return jsonify({'error': f'包含未知字段：{list(missing_columns)}'}), 400
            
            new_row = pd.DataFrame([row_data])
            df = pd.concat([df, new_row], ignore_index=True)
            df.to_csv(dataset.file_path, index=False)
            
            dataset.records_count = len(df)
            db.session.commit()
            
            return jsonify({
                'message': '数据行添加成功',
                'new_total': len(df)
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @data_bp.route('/update-row', methods=['PUT'])
    @login_required
    def update_data_row():
        """更新数据行"""
        try:
            data = request.json
            dataset_id = data.get('dataset_id')
            row_index = data.get('row_index')
            row_data = data.get('row_data')
            
            if not all([dataset_id, row_index is not None, row_data]):
                return jsonify({'error': '必填项缺失'}), 400
            
            dataset = Dataset.query.get_or_404(dataset_id)
            
            if current_user.role != 'admin' and dataset.user_id != current_user.id:
                return jsonify({'error': '无权限操作'}), 403
            
            df = pd.read_csv(dataset.file_path)
            
            if row_index < 0 or row_index >= len(df):
                return jsonify({'error': '行索引超出范围'}), 400
            
            for col, value in row_data.items():
                df.at[row_index, col] = value
            
            df.to_csv(dataset.file_path, index=False)
            
            return jsonify({
                'message': '数据行更新成功',
                'row_index': row_index
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @data_bp.route('/delete-row', methods=['DELETE'])
    @login_required
    def delete_data_row():
        """删除数据行"""
        try:
            data = request.json
            dataset_id = data.get('dataset_id')
            row_index = data.get('row_index')
            
            if not all([dataset_id, row_index is not None]):
                return jsonify({'error': '必填项缺失'}), 400
            
            dataset = Dataset.query.get_or_404(dataset_id)
            
            if current_user.role != 'admin' and dataset.user_id != current_user.id:
                return jsonify({'error': '无权限操作'}), 403
            
            df = pd.read_csv(dataset.file_path)
            
            if row_index < 0 or row_index >= len(df):
                return jsonify({'error': '行索引超出范围'}), 400
            
            df = df.drop(row_index).reset_index(drop=True)
            df.to_csv(dataset.file_path, index=False)
            
            dataset.records_count = len(df)
            db.session.commit()
            
            return jsonify({
                'message': '数据行删除成功',
                'new_total': len(df)
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @data_bp.route('/create-version', methods=['POST'])
    @login_required
    def create_dataset_version():
        """创建数据集版本"""
        try:
            data = request.json
            dataset_id = data.get('dataset_id')
            description = data.get('description', '')
            
            if not dataset_id:
                return jsonify({'error': '数据集 ID 为必填项'}), 400
            
            dataset = Dataset.query.get_or_404(dataset_id)
            
            if current_user.role != 'admin' and dataset.user_id != current_user.id:
                return jsonify({'error': '无权限操作'}), 403
            
            last_version = DatasetVersion.query.filter_by(
                dataset_id=dataset_id
            ).order_by(DatasetVersion.version_number.desc()).first()
            
            next_version = (last_version.version_number + 1) if last_version else 1
            
            backup_filename = f"v{next_version}_{os.path.basename(dataset.file_path)}"
            backup_path = os.path.join('data/backups', backup_filename)
            os.makedirs('data/backups', exist_ok=True)
            shutil.copy2(dataset.file_path, backup_path)
            
            version = DatasetVersion(
                dataset_id=dataset_id,
                version_number=next_version,
                file_path=backup_path,
                description=description,
                records_count=dataset.records_count,
                created_by=current_user.id
            )
            db.session.add(version)
            db.session.commit()
            
            return jsonify({
                'message': '版本创建成功',
                'version': version.to_dict()
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @data_bp.route('/versions/<int:dataset_id>', methods=['GET'])
    @login_required
    def get_dataset_versions(dataset_id):
        """获取数据集版本历史"""
        try:
            dataset = Dataset.query.get_or_404(dataset_id)
            
            if current_user.role != 'admin' and dataset.user_id != current_user.id:
                return jsonify({'error': '无权限访问'}), 403
            
            versions = DatasetVersion.query.filter_by(
                dataset_id=dataset_id
            ).order_by(DatasetVersion.version_number.desc()).all()
            
            return jsonify({
                'versions': [v.to_dict() for v in versions],
                'total': len(versions)
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/datasets/my', methods=['GET'])
    @login_required
    def get_my_datasets():
        """获取当前用户的数据集列表"""
        try:
            datasets = Dataset.query.filter_by(user_id=current_user.id).order_by(Dataset.upload_time.desc()).all()
            
            return jsonify({
                'datasets': [ds.to_dict() for ds in datasets],
                'total': len(datasets)
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @data_bp.route('/rollback/<int:version_id>', methods=['POST'])
    @login_required
    def rollback_to_version(version_id):
        """回滚到指定版本"""
        try:
            version = DatasetVersion.query.get_or_404(version_id)
            dataset = Dataset.query.get_or_404(version.dataset_id)
            
            if current_user.role != 'admin' and dataset.user_id != current_user.id:
                return jsonify({'error': '无权限操作'}), 403
            
            if not os.path.exists(version.file_path):
                return jsonify({'error': '版本文件不存在'}), 404
            
            shutil.copy2(version.file_path, dataset.file_path)
            dataset.records_count = version.records_count
            db.session.commit()
            
            return jsonify({
                'message': f'已回滚到版本 v{version.version_number}',
                'version_number': version.version_number
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @data_bp.route('/export/<int:dataset_id>', methods=['GET'])
    @login_required
    def export_dataset(dataset_id):
        """导出数据集"""
        try:
            dataset = Dataset.query.get_or_404(dataset_id)
            
            # 权限检查
            if current_user.role != 'admin' and dataset.user_id != current_user.id:
                return jsonify({'error': '无权限访问'}), 403
            
            # 转换为绝对路径并检查文件是否存在
            file_path = dataset.file_path
            if not os.path.isabs(file_path):
                # 使用项目根目录作为基准
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                file_path = os.path.join(base_dir, file_path)
            
            # 规范化路径
            file_path = os.path.normpath(file_path)
            
            if not os.path.exists(file_path):
                print(f"[错误] 数据集文件不存在：{file_path}")
                return jsonify({'error': '数据集文件不存在'}), 404
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='export_dataset',
                module='data',
                status='success',
                description=f'导出数据集：{dataset.name}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            print(f"[导出] 文件路径：{file_path}")
            
            # 发送文件
            from flask import send_file
            return send_file(
                file_path,
                mimetype='text/csv',
                as_attachment=True,
                download_name=f"{dataset.name}.csv"
            )
            
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @data_bp.route('/stats/<int:dataset_id>', methods=['GET'])
    @login_required
    def get_dataset_stats(dataset_id):
        """获取数据集统计信息"""
        try:
            dataset = Dataset.query.get_or_404(dataset_id)
            
            # 权限检查
            if current_user.role != 'admin' and dataset.user_id != current_user.id:
                return jsonify({'error': '无权限访问'}), 403
            
            # 转换为绝对路径并检查文件是否存在
            file_path = dataset.file_path
            if not os.path.isabs(file_path):
                file_path = os.path.abspath(file_path)
            
            if not os.path.exists(file_path):
                print(f"[错误] 数据集文件不存在：{file_path}")
                return jsonify({'error': '数据集文件不存在'}), 404
            
            # 加载数据
            df = pd.read_csv(file_path)
            
            # 基本统计信息
            stats = {
                'total_records': len(df),
                'total_columns': len(df.columns),
                'columns': df.columns.tolist(),
                'column_types': {col: str(dtype) for col, dtype in df.dtypes.items()},
                'missing_values': df.isnull().sum().to_dict(),
                'duplicate_rows': int(df.duplicated().sum())
            }
            
            # 数值列的统计信息
            numeric_stats = {}
            for col in df.select_dtypes(include=['number']).columns:
                numeric_stats[col] = {
                    'mean': float(df[col].mean()) if not pd.isna(df[col].mean()) else None,
                    'std': float(df[col].std()) if not pd.isna(df[col].std()) else None,
                    'min': float(df[col].min()) if not pd.isna(df[col].min()) else None,
                    'max': float(df[col].max()) if not pd.isna(df[col].max()) else None,
                    'median': float(df[col].median()) if not pd.isna(df[col].median()) else None
                }
            stats['numeric_stats'] = numeric_stats
            
            # 类别列的唯一值数量
            categorical_stats = {}
            for col in df.select_dtypes(include=['object', 'category']).columns:
                categorical_stats[col] = {
                    'unique_count': int(df[col].nunique()),
                    'top_values': df[col].value_counts().head(5).to_dict()
                }
            stats['categorical_stats'] = categorical_stats
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='view_dataset_stats',
                module='data',
                status='success',
                description=f'查看数据集统计：{dataset.name}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify(stats)
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    # 添加获取用户数据集列表的接口
    @data_bp.route('/my', methods=['GET'])
    @login_required
    def get_my_datasets():
        """获取当前用户的所有数据集"""
        try:
            # 如果是管理员，获取所有用户的数据集；否则只获取自己的
            if current_user.role == 'admin':
                datasets = Dataset.query.order_by(Dataset.upload_time.desc()).all()
            else:
                datasets = Dataset.query.filter_by(user_id=current_user.id).order_by(Dataset.upload_time.desc()).all()
            
            return jsonify({
                'datasets': [ds.to_dict() for ds in datasets]
            })
            
        except Exception as e:
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    # 注册蓝图
    app.register_blueprint(data_bp)


def count_csv_rows(filepath):
    """统计 CSV 文件行数"""
    try:
        df = pd.read_csv(filepath)
        return len(df)
    except:
        return 0
