# -*- coding: utf-8 -*-
"""
用户认证模块 - 处理登录、注册和用户管理
"""

import sqlite3
import hashlib
import streamlit as st

# 数据库文件路径
DB_PATH = 'users.db'

def init_db():
    """初始化数据库，创建用户表"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # 创建用户表
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def hash_password(password):
    """对密码进行 SHA256 哈希加密"""
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password, email=None):
    """
    注册新用户
    
    Args:
        username: 用户名
        password: 密码
        email: 邮箱（可选）
    
    Returns:
        tuple: (success: bool, message: str)
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # 检查用户名是否已存在
        c.execute('SELECT username FROM users WHERE username = ?', (username,))
        if c.fetchone():
            return False, "用户名已存在"
        
        # 插入新用户
        password_hash = hash_password(password)
        c.execute('''
            INSERT INTO users (username, password_hash, email)
            VALUES (?, ?, ?)
        ''', (username, password_hash, email))
        
        conn.commit()
        conn.close()
        
        return True, "注册成功"
    except Exception as e:
        return False, f"注册失败：{str(e)}"

def login_user(username, password):
    """
    用户登录验证
    
    Args:
        username: 用户名
        password: 密码
    
    Returns:
        tuple: (success: bool, message: str)
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # 查询用户
        password_hash = hash_password(password)
        c.execute('''
            SELECT username FROM users 
            WHERE username = ? AND password_hash = ?
        ''', (username, password_hash))
        
        user = c.fetchone()
        conn.close()
        
        if user:
            return True, f"欢迎回来，{user[0]}!"
        else:
            return False, "用户名或密码错误"
    except Exception as e:
        return False, f"登录失败：{str(e)}"

def check_username_exists(username):
    """检查用户名是否存在"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT username FROM users WHERE username = ?', (username,))
    exists = c.fetchone() is not None
    conn.close()
    return exists

def get_all_users():
    """获取所有用户列表（用于管理）"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id, username, email, created_at FROM users')
    users = c.fetchall()
    conn.close()
    return users

def delete_user(user_id):
    """删除指定用户"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('DELETE FROM users WHERE id = ?', (user_id,))
        conn.commit()
        conn.close()
        return True, "删除成功"
    except Exception as e:
        return False, f"删除失败：{str(e)}"
