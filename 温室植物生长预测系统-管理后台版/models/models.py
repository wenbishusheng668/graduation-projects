# 用户模型
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user')  # 'admin' or 'user'
    avatar_url = db.Column(db.String(500))  # 头像 URL
    is_active = db.Column(db.Boolean, default=True)  # 账户是否激活
    last_login_at = db.Column(db.DateTime)  # 最后登录时间
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Flask-Login 所需的方法
    def is_authenticated(self):
        return True if self.is_active else False
    
    def is_active_user(self):
        """检查用户是否激活（避免与 is_active 列名冲突）"""
        return self.is_active
    
    def is_anonymous(self):
        return False
    
    def get_id(self):
        return str(self.id)
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'avatar_url': self.avatar_url,
            'is_active': self.is_active,
            'last_login_at': self.last_login_at.strftime('%Y-%m-%d %H:%M:%S') if self.last_login_at else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class Dataset(db.Model):
    """数据集模型"""
    __tablename__ = 'datasets'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    upload_time = db.Column(db.DateTime, default=datetime.utcnow)
    records_count = db.Column(db.Integer)
    is_processed = db.Column(db.Boolean, default=False)
    
    user = db.relationship('User', backref=db.backref('datasets', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'file_path': self.file_path,
            'user_id': self.user_id,
            'upload_time': self.upload_time.strftime('%Y-%m-%d %H:%M:%S') if self.upload_time else None,
            'records_count': self.records_count,
            'is_processed': self.is_processed
        }


class PredictionRecord(db.Model):
    """预测记录模型"""
    __tablename__ = 'prediction_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    input_data = db.Column(db.Text, nullable=False)  # JSON format
    predicted_class = db.Column(db.String(50), nullable=False)
    confidence = db.Column(db.Float)
    model_used = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('predictions', lazy=True))
    
    def to_dict(self):
        import json
        # 确保 input_data 是字符串而不是 bytes
        input_data_str = self.input_data
        if isinstance(input_data_str, bytes):
            input_data_str = input_data_str.decode('utf-8')
        
        return {
            'id': self.id,
            'user_id': self.user_id,
            'input_data': input_data_str,
            'predicted_class': self.predicted_class,
            'confidence': self.confidence,
            'model_used': self.model_used,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class ModelInfo(db.Model):
    """模型信息模型 - 存储模型性能和配置"""
    __tablename__ = 'model_infos'
    
    id = db.Column(db.Integer, primary_key=True)
    model_name = db.Column(db.String(100), nullable=False)
    model_type = db.Column(db.String(50))  # random_forest, xgboost, etc.
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    accuracy = db.Column(db.Float)
    precision = db.Column(db.Float)
    recall = db.Column(db.Float)
    f1_score = db.Column(db.Float)
    cv_scores = db.Column(db.Text)  # JSON string
    training_samples = db.Column(db.Integer)
    features = db.Column(db.Text)  # JSON string, feature names
    hyperparameters = db.Column(db.Text)  # JSON string
    file_path = db.Column(db.String(500))
    is_active = db.Column(db.Boolean, default=True)
    trained_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('models', lazy=True))
    
    def to_dict(self):
        import json
        return {
            'id': self.id,
            'model_name': self.model_name,
            'model_type': self.model_type,
            'user_id': self.user_id,
            'accuracy': self.accuracy,
            'precision': self.precision,
            'recall': self.recall,
            'f1_score': self.f1_score,
            'cv_scores': json.loads(self.cv_scores) if self.cv_scores else [],
            'training_samples': self.training_samples,
            'features': json.loads(self.features) if self.features else [],
            'hyperparameters': json.loads(self.hyperparameters) if self.hyperparameters else {},
            'file_path': self.file_path,
            'is_active': self.is_active,
            'trained_at': self.trained_at.strftime('%Y-%m-%d %H:%M:%S') if self.trained_at else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class SystemLog(db.Model):
    """系统日志模型 - 记录用户操作和系统事件"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)  # login, upload, predict, etc.
    module = db.Column(db.String(50))  # user, data, prediction, system
    status = db.Column(db.String(20), default='success')  # success, error
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('logs', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'module': self.module,
            'status': self.status,
            'description': self.description,
            'ip_address': self.ip_address,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class DataBackup(db.Model):
    """数据备份模型 - 记录数据备份信息"""
    __tablename__ = 'data_backups'
    
    id = db.Column(db.Integer, primary_key=True)
    backup_name = db.Column(db.String(200), nullable=False)
    backup_type = db.Column(db.String(50))  # dataset, model, system
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer)  # in bytes
    description = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    creator = db.relationship('User', backref=db.backref('backups', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'backup_name': self.backup_name,
            'backup_type': self.backup_type,
            'file_path': self.file_path,
            'file_size': self.file_size,
            'description': self.description,
            'created_by': self.created_by,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class DatasetVersion(db.Model):
    """数据集版本模型 - 保存历史版本"""
    __tablename__ = 'dataset_versions'
    
    id = db.Column(db.Integer, primary_key=True)
    dataset_id = db.Column(db.Integer, db.ForeignKey('datasets.id'), nullable=False)
    version_number = db.Column(db.Integer, nullable=False)  # 版本号
    file_path = db.Column(db.String(500), nullable=False)  # 版本文件路径
    description = db.Column(db.Text)  # 版本描述
    records_count = db.Column(db.Integer)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    dataset = db.relationship('Dataset', backref=db.backref('versions', lazy=True))
    creator = db.relationship('User', backref=db.backref('dataset_versions', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'dataset_id': self.dataset_id,
            'version_number': self.version_number,
            'file_path': self.file_path,
            'description': self.description,
            'records_count': self.records_count,
            'created_by': self.created_by,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class PasswordResetToken(db.Model):
    """密码重置令牌模型"""
    __tablename__ = 'password_reset_tokens'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    token = db.Column(db.String(100), unique=True, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    is_used = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('reset_tokens', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'token': self.token,
            'expires_at': self.expires_at.strftime('%Y-%m-%d %H:%M:%S') if self.expires_at else None,
            'is_used': self.is_used,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
