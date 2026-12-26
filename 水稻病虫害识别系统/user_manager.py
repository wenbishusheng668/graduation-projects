"""
水稻病虫害识别系统 - 用户管理模块
实现用户注册、登录、会话管理和角色控制
"""

import hashlib
import os
import sqlite3
from datetime import datetime, timedelta


class UserManager:
    """用户管理器"""
    
    def __init__(self, db_path='rice_disease.db'):
        self.db_path = db_path
        self.init_user_tables()
    
    def get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_user_tables(self):
        """初始化用户相关表"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 创建用户表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    email TEXT,
                    real_name TEXT,
                    organization TEXT,
                    phone TEXT,
                    role TEXT DEFAULT 'user',
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 创建会话表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    session_token TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP NOT NULL,
                    is_valid BOOLEAN DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')
            
            # 创建索引
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_username ON users(username)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_session_token ON user_sessions(session_token)')
            
            conn.commit()
            
            # 创建默认管理员账户
            self._create_default_admin(cursor)
            conn.commit()
            
            print("[OK] 用户表初始化成功！")
            
        except Exception as e:
            print(f"[ERROR] 用户表初始化失败: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def _create_default_admin(self, cursor):
        """创建默认管理员账户"""
        try:
            cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ('admin',))
            if cursor.fetchone()[0] == 0:
                password_hash = self._hash_password(__import__('os').environ['INITIAL_ADMIN_PASSWORD'])
                cursor.execute('''
                    INSERT INTO users (username, password_hash, real_name, role)
                    VALUES (?, ?, ?, ?)
                ''', ('admin', password_hash, '系统管理员', 'admin'))
                print("[OK] 默认管理员账户已创建 (admin/请在本地配置初始密码)")
        except Exception as e:
            print(f"创建默认管理员失败: {e}")
    
    def _hash_password(self, password):
        """密码哈希 - SHA-256 + Salt"""
        salt = os.urandom(32).hex()
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return f"{salt}:{password_hash}"
    
    def _verify_password(self, password, password_hash):
        """验证密码"""
        salt, hash_value = password_hash.split(':')
        return hashlib.sha256((password + salt).encode()).hexdigest() == hash_value
    
    def register_user(self, username, password, email=None, real_name=None, 
                     organization=None, phone=None, role='user'):
        """注册用户"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 检查用户名是否存在
            cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', (username,))
            if cursor.fetchone()[0] > 0:
                return {'success': False, 'message': '用户名已存在'}
            
            # 哈希密码
            password_hash = self._hash_password(password)
            
            # 插入新用户
            cursor.execute('''
                INSERT INTO users (username, password_hash, email, real_name, organization, phone, role)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (username, password_hash, email, real_name, organization, phone, role))
            
            conn.commit()
            return {'success': True, 'message': '注册成功'}
            
        except Exception as e:
            conn.rollback()
            return {'success': False, 'message': f'注册失败: {str(e)}'}
        finally:
            conn.close()
    
    def login_user(self, username, password):
        """用户登录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 查找用户
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
            user = cursor.fetchone()
            
            if not user:
                return {'success': False, 'message': '用户名或密码错误'}
            
            if not user['is_active']:
                return {'success': False, 'message': '账户已被禁用'}
            
            # 验证密码
            if not self._verify_password(password, user['password_hash']):
                return {'success': False, 'message': '用户名或密码错误'}
            
            # 更新最后登录时间
            cursor.execute('UPDATE users SET last_login = ? WHERE id = ?', 
                          (datetime.now(), user['id']))
            
            # 创建会话令牌
            session_token = hashlib.sha256(os.urandom(64)).hexdigest()
            expires_at = datetime.now() + timedelta(days=7)
            
            cursor.execute('''
                INSERT INTO user_sessions (user_id, session_token, expires_at)
                VALUES (?, ?, ?)
            ''', (user['id'], session_token, expires_at))
            
            conn.commit()
            
            # 返回用户信息（不包含密码）
            user_info = {
                'id': user['id'],
                'username': user['username'],
                'email': user['email'],
                'real_name': user['real_name'],
                'organization': user['organization'],
                'phone': user['phone'],
                'role': user['role']
            }
            
            return {
                'success': True,
                'message': '登录成功',
                'user': user_info,
                'session_token': session_token
            }
            
        except Exception as e:
            conn.rollback()
            return {'success': False, 'message': f'登录失败: {str(e)}'}
        finally:
            conn.close()
    
    def verify_session(self, session_token):
        """验证会话令牌"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT us.*, u.* FROM user_sessions us
                JOIN users u ON us.user_id = u.id
                WHERE us.session_token = ? AND us.is_valid = 1 AND us.expires_at > ?
            ''', (session_token, datetime.now()))
            
            session = cursor.fetchone()
            
            if session:
                user_info = {
                    'id': session['id'],
                    'username': session['username'],
                    'email': session['email'],
                    'real_name': session['real_name'],
                    'organization': session['organization'],
                    'phone': session['phone'],
                    'role': session['role']
                }
                return {'valid': True, 'user': user_info}
            else:
                return {'valid': False, 'user': None}
                
        except Exception as e:
            return {'valid': False, 'user': None}
        finally:
            conn.close()
    
    def logout_user(self, session_token):
        """用户登出"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('UPDATE user_sessions SET is_valid = 0 WHERE session_token = ?', 
                          (session_token,))
            conn.commit()
            return {'success': True, 'message': '登出成功'}
        except Exception as e:
            conn.rollback()
            return {'success': False, 'message': f'登出失败: {str(e)}'}
        finally:
            conn.close()
    
    def get_all_users(self):
        """获取所有用户"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, username, email, real_name, organization, phone, 
                       role, is_active, created_at, last_login
                FROM users ORDER BY created_at DESC
            ''')
            
            users = [dict(row) for row in cursor.fetchall()]
            return users
            
        except Exception as e:
            return []
        finally:
            conn.close()
    
    def update_user_role(self, user_id, new_role, admin_id):
        """更新用户角色（仅管理员）"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 检查操作者是否为管理员
            cursor.execute('SELECT role FROM users WHERE id = ?', (admin_id,))
            admin = cursor.fetchone()
            
            if not admin or admin['role'] != 'admin':
                return {'success': False, 'message': '权限不足'}
            
            # 不能修改自己的角色
            if user_id == admin_id:
                return {'success': False, 'message': '不能修改自己的角色'}
            
            cursor.execute('UPDATE users SET role = ?, updated_at = ? WHERE id = ?', 
                          (new_role, datetime.now(), user_id))
            conn.commit()
            
            return {'success': True, 'message': '角色更新成功'}
            
        except Exception as e:
            conn.rollback()
            return {'success': False, 'message': f'更新失败: {str(e)}'}
        finally:
            conn.close()
    
    def delete_user(self, user_id, admin_id):
        """删除用户（仅管理员）"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 检查操作者是否为管理员
            cursor.execute('SELECT role FROM users WHERE id = ?', (admin_id,))
            admin = cursor.fetchone()
            
            if not admin or admin['role'] != 'admin':
                return {'success': False, 'message': '权限不足'}
            
            # 不能删除自己
            if user_id == admin_id:
                return {'success': False, 'message': '不能删除自己的账户'}
            
            cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
            conn.commit()
            
            return {'success': True, 'message': '用户删除成功'}
            
        except Exception as e:
            conn.rollback()
            return {'success': False, 'message': f'删除失败: {str(e)}'}
        finally:
            conn.close()


if __name__ == '__main__':
    # 测试用户管理
    um = UserManager('test_users.db')
    
    print("\n测试注册:")
    result = um.register_user('testuser', 'password123', 'example@example.org', '测试用户')
    print(result)
    
    print("\n测试登录:")
    result = um.login_user('testuser', 'password123')
    print(result)
    
    if result['success']:
        print("\n测试会话验证:")
        verification = um.verify_session(result['session_token'])
        print(verification)
        
        print("\n测试登出:")
        logout_result = um.logout_user(result['session_token'])
        print(logout_result)
    
    # 清理测试数据库
    if os.path.exists('test_users.db'):
        os.remove('test_users.db')
    
    print("\n✓ 用户管理模块测试完成")
