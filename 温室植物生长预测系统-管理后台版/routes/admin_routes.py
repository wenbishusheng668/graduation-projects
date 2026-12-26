"""
管理员模块 API 路由
"""
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
import os
from datetime import datetime
import shutil

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


def init_admin_routes(app, db, User, Dataset, PredictionRecord, SystemLog, ModelInfo, DataBackup):
    """初始化管理员路由"""
    
    # ========== 用户管理 ==========
    
    @admin_bp.route('/users', methods=['GET'])
    @login_required
    def get_all_users():
        """获取所有用户（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            users = User.query.all()
            users_data = []
            
            for user in users:
                # 统计用户的预测次数和数据集数
                prediction_count = PredictionRecord.query.filter_by(user_id=user.id).count()
                dataset_count = Dataset.query.filter_by(user_id=user.id).count()
                
                user_dict = user.to_dict()
                user_dict['prediction_count'] = prediction_count
                user_dict['dataset_count'] = dataset_count
                users_data.append(user_dict)
            
            return jsonify({
                'users': users_data,
                'total': len(users_data)
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @admin_bp.route('/users/<int:user_id>', methods=['GET'])
    @login_required
    def get_user_detail(user_id):
        """获取用户详细信息（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            user = User.query.get_or_404(user_id)
            
            # 获取用户的统计数据
            total_predictions = PredictionRecord.query.filter_by(user_id=user_id).count()
            total_datasets = Dataset.query.filter_by(user_id=user_id).count()
            
            # 最近 10 次预测记录
            recent_predictions = PredictionRecord.query.filter_by(
                user_id=user_id
            ).order_by(PredictionRecord.created_at.desc()).limit(10).all()
            
            # 最近登录日志
            recent_logs = SystemLog.query.filter_by(
                user_id=user_id,
                action='login'
            ).order_by(SystemLog.created_at.desc()).limit(10).all()
            
            return jsonify({
                'user': user.to_dict(),
                'stats': {
                    'total_predictions': total_predictions,
                    'total_datasets': total_datasets
                },
                'recent_predictions': [p.to_dict() for p in recent_predictions],
                'recent_logins': [log.to_dict() for log in recent_logs]
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
    @login_required
    def delete_user(user_id):
        """删除用户（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            if user_id == current_user.id:
                return jsonify({'error': '不能删除自己的账户'}), 400
            
            user = User.query.get_or_404(user_id)
            
            if user.role == 'admin':
                return jsonify({'error': '不能删除管理员账户'}), 400
            
            # 删除相关数据
            PredictionRecord.query.filter_by(user_id=user_id).delete()
            Dataset.query.filter_by(user_id=user_id).delete()
            
            db.session.delete(user)
            db.session.commit()
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='delete_user',
                module='admin',
                status='success',
                description=f'管理员 {current_user.username} 删除了用户 {user.username}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'message': f'用户 {user.username} 已删除'
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @admin_bp.route('/users/<int:user_id>/toggle-status', methods=['PUT'])
    @login_required
    def toggle_user_status(user_id):
        """切换用户状态（启用/禁用）（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            if user_id == current_user.id:
                return jsonify({'error': '不能禁用自己'}), 400
            
            user = User.query.get_or_404(user_id)
            
            if user.role == 'admin':
                return jsonify({'error': '不能禁用管理员账户'}), 400
            
            user.is_active = not user.is_active
            db.session.commit()
            
            status_text = '启用' if user.is_active else '禁用'
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='toggle_user_status',
                module='admin',
                status='success',
                description=f'管理员 {current_user.username} {status_text}了用户 {user.username}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'message': f'用户账户已{status_text}',
                'user_id': user.id,
                'is_active': user.is_active
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @admin_bp.route('/users/<int:user_id>/role', methods=['PUT'])
    @login_required
    def update_user_role(user_id):
        """更新用户角色（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            data = request.json
            new_role = data.get('role')
            
            if not new_role or new_role not in ['user', 'admin']:
                return jsonify({'error': '无效的角色'}), 400
            
            user = User.query.get_or_404(user_id)
            user.role = new_role
            db.session.commit()
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='update_user_role',
                module='admin',
                status='success',
                description=f'管理员 {current_user.username} 将用户 {user.username} 的角色更改为 {new_role}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'message': f'用户角色已更新为 {new_role}',
                'user_id': user.id,
                'role': user.role
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    # ========== 数据集管理 ==========
    
    @admin_bp.route('/datasets', methods=['GET'])
    @login_required
    def get_all_datasets():
        """获取所有数据集（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            datasets = Dataset.query.all()
            datasets_data = []
            
            for ds in datasets:
                owner = User.query.get(ds.user_id)
                ds_dict = ds.to_dict()
                ds_dict['owner_name'] = owner.username if owner else 'Unknown'
                datasets_data.append(ds_dict)
            
            return jsonify({
                'datasets': datasets_data,
                'total': len(datasets_data)
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @admin_bp.route('/datasets/<int:dataset_id>', methods=['DELETE'])
    @login_required
    def delete_dataset(dataset_id):
        """删除数据集（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            dataset = Dataset.query.get_or_404(dataset_id)
            
            # 删除文件
            if os.path.exists(dataset.file_path):
                os.remove(dataset.file_path)
            
            # 删除数据库记录
            db.session.delete(dataset)
            db.session.commit()
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='delete_dataset',
                module='admin',
                status='success',
                description=f'管理员 {current_user.username} 删除了数据集 {dataset.name}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'message': f'数据集 {dataset.name} 已删除'
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    # ========== 预测记录管理 ==========
    
    @admin_bp.route('/predictions', methods=['GET'])
    @login_required
    def get_all_predictions():
        """获取所有预测记录（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 50, type=int)
            
            query = PredictionRecord.query.order_by(PredictionRecord.created_at.desc())
            pagination = query.paginate(page=page, per_page=per_page, error_out=False)
            
            predictions_data = []
            for pred in pagination.items:
                user = User.query.get(pred.user_id)
                pred_dict = pred.to_dict()
                pred_dict['username'] = user.username if user else 'Unknown'
                predictions_data.append(pred_dict)
            
            return jsonify({
                'predictions': predictions_data,
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': page
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @admin_bp.route('/predictions/stats', methods=['GET'])
    @login_required
    def get_prediction_statistics():
        """获取预测统计信息（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            # 总预测次数
            total_predictions = PredictionRecord.query.count()
            
            # 按模型统计
            model_stats = db.session.query(
                PredictionRecord.model_used,
                db.func.count(PredictionRecord.id)
            ).group_by(PredictionRecord.model_used).all()
            
            # 按类别统计
            class_stats = db.session.query(
                PredictionRecord.predicted_class,
                db.func.count(PredictionRecord.id)
            ).group_by(PredictionRecord.predicted_class).all()
            
            # 按用户统计（Top 10）
            user_stats = db.session.query(
                PredictionRecord.user_id,
                db.func.count(PredictionRecord.id)
            ).group_by(PredictionRecord.user_id).order_by(
                db.func.count(PredictionRecord.id).desc()
            ).limit(10).all()
            
            user_stats_with_names = []
            for user_id, count in user_stats:
                user = User.query.get(user_id)
                user_stats_with_names.append({
                    'user_id': user_id,
                    'username': user.username if user else 'Unknown',
                    'count': count
                })
            
            return jsonify({
                'total_predictions': total_predictions,
                'model_usage': [{'model': m, 'count': c} for m, c in model_stats],
                'class_distribution': [{'class': c, 'count': cnt} for c, cnt in class_stats],
                'top_users': user_stats_with_names
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    # ========== 系统日志管理 ==========
    
    @admin_bp.route('/logs', methods=['GET'])
    @login_required
    def get_system_logs():
        """获取系统日志（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            user_id = request.args.get('user_id', type=int)
            module = request.args.get('module')
            status = request.args.get('status')
            action = request.args.get('action')
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 50, type=int)
            
            query = SystemLog.query
            
            if user_id:
                query = query.filter_by(user_id=user_id)
            if module:
                query = query.filter_by(module=module)
            if status:
                query = query.filter_by(status=status)
            if action:
                query = query.filter(SystemLog.action.contains(action))
            if start_date:
                query = query.filter(SystemLog.created_at >= start_date)
            if end_date:
                query = query.filter(SystemLog.created_at <= end_date)
            
            query = query.order_by(SystemLog.created_at.desc())
            pagination = query.paginate(page=page, per_page=per_page, error_out=False)
            
            return jsonify({
                'logs': [log.to_dict() for log in pagination.items],
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': page
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @admin_bp.route('/logs/stats', methods=['GET'])
    @login_required
    def get_logs_statistics():
        """获取日志统计信息（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            # 总日志数
            total_logs = SystemLog.query.count()
            
            # 按模块统计
            module_stats = db.session.query(
                SystemLog.module,
                db.func.count(SystemLog.id)
            ).group_by(SystemLog.module).all()
            
            # 按状态统计
            status_stats = db.session.query(
                SystemLog.status,
                db.func.count(SystemLog.id)
            ).group_by(SystemLog.status).all()
            
            # 最近 7 天趋势
            from datetime import timedelta
            seven_days_ago = datetime.utcnow() - timedelta(days=7)
            trend_query = SystemLog.query.filter(SystemLog.created_at >= seven_days_ago)
            
            trend_data = []
            for i in range(7):
                date = seven_days_ago + timedelta(days=i)
                date_str = date.strftime('%Y-%m-%d')
                count = trend_query.filter(
                    SystemLog.created_at >= date,
                    SystemLog.created_at < date + timedelta(days=1)
                ).count()
                trend_data.append({
                    'date': date_str,
                    'count': count
                })
            
            return jsonify({
                'total_logs': total_logs,
                'module_stats': [{'module': m, 'count': c} for m, c in module_stats],
                'status_stats': [{'status': s, 'count': c} for s, c in status_stats],
                'recent_trend': trend_data
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    # ========== 系统备份管理 ==========
    
    @admin_bp.route('/backup/create', methods=['POST'])
    @login_required
    def create_backup():
        """创建系统备份（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            data = request.json
            backup_type = data.get('type', 'database')  # database, files, all
            description = data.get('description', '')
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_dir = os.path.join('data/backups', timestamp)
            os.makedirs(backup_dir, exist_ok=True)
            
            backed_up_files = []
            
            # 备份数据库
            if backup_type in ['database', 'all']:
                db_path = 'instance/greenhouse.db'
                if os.path.exists(db_path):
                    backup_db_path = os.path.join(backup_dir, 'greenhouse.db')
                    shutil.copy2(db_path, backup_db_path)
                    backed_up_files.append(backup_db_path)
            
            # 备份上传的文件
            if backup_type in ['files', 'all']:
                uploads_path = 'uploads'
                if os.path.exists(uploads_path):
                    backup_uploads_path = os.path.join(backup_dir, 'uploads')
                    shutil.copytree(uploads_path, backup_uploads_path)
                    backed_up_files.append(backup_uploads_path)
            
            # 创建备份记录
            backup = DataBackup(
                backup_name=f"backup_{timestamp}",
                backup_type=backup_type,
                file_path=backup_dir,
                description=description,
                created_by=current_user.id
            )
            db.session.add(backup)
            db.session.commit()
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='create_backup',
                module='admin',
                status='success',
                description=f'管理员 {current_user.username} 创建了系统备份',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'message': '备份创建成功',
                'backup': backup.to_dict(),
                'backed_up_files': backed_up_files
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @admin_bp.route('/backup/list', methods=['GET'])
    @login_required
    def list_backups():
        """查看备份列表（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            backups = DataBackup.query.order_by(DataBackup.created_at.desc()).all()
            
            return jsonify({
                'backups': [b.to_dict() for b in backups],
                'total': len(backups)
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @admin_bp.route('/backup/restore/<int:backup_id>', methods=['POST'])
    @login_required
    def restore_backup(backup_id):
        """恢复系统备份（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            backup = DataBackup.query.get_or_404(backup_id)
            
            # 检查备份文件是否存在
            if not os.path.exists(backup.file_path):
                return jsonify({'error': '备份文件不存在'}), 404
            
            # 恢复数据库
            db_path = 'instance/greenhouse.db'
            backup_db_path = os.path.join(backup.file_path, 'greenhouse.db')
            
            if os.path.exists(backup_db_path):
                # 先备份当前数据库
                if os.path.exists(db_path):
                    current_backup_path = db_path + '.pre_restore_backup'
                    shutil.copy2(db_path, current_backup_path)
                
                # 恢复备份
                shutil.copy2(backup_db_path, db_path)
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='restore_backup',
                module='admin',
                status='success',
                description=f'管理员 {current_user.username} 恢复了系统备份',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'message': '系统恢复成功'
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    # ========== 系统概览 ==========
    
    @admin_bp.route('/overview', methods=['GET'])
    @login_required
    def get_system_overview():
        """获取系统概览（仅管理员）"""
        if current_user.role != 'admin':
            return jsonify({'error': '无权限访问'}), 403
        
        try:
            # 用户统计
            total_users = User.query.count()
            active_users = User.query.filter_by(is_active=True).count()
            
            # 数据集统计
            total_datasets = Dataset.query.count()
            total_records = sum(ds.records_count for ds in Dataset.query.with_entities(Dataset.records_count).all())
            
            # 预测统计
            total_predictions = PredictionRecord.query.count()
            
            # 日志统计
            total_logs = SystemLog.query.count()
            
            # 模型统计
            model_count = ModelInfo.query.count()
            
            return jsonify({
                'users': {
                    'total': total_users,
                    'active': active_users,
                    'inactive': total_users - active_users
                },
                'datasets': {
                    'total': total_datasets,
                    'total_records': total_records
                },
                'predictions': {
                    'total': total_predictions
                },
                'logs': {
                    'total': total_logs
                },
                'models': {
                    'count': model_count
                }
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    # 注册蓝图
    app.register_blueprint(admin_bp)
