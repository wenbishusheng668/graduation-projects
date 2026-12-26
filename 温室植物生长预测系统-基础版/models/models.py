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
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Flask-Login 所需的方法
    def is_authenticated(self):
        return True
    
    def is_active(self):
        return True
    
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
