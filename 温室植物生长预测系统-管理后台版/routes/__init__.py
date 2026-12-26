"""
路由模块包
"""
from .user_routes import user_bp, init_user_routes
from .data_routes import data_bp, init_data_routes
from .predict_routes import predict_bp, init_predict_routes
from .visualize_routes import visualize_bp, init_visualize_routes
from .admin_routes import admin_bp, init_admin_routes

__all__ = [
    'user_bp',
    'data_bp', 
    'predict_bp',
    'visualize_bp',
    'admin_bp',
    'init_user_routes',
    'init_data_routes',
    'init_predict_routes',
    'init_visualize_routes',
    'init_admin_routes'
]
