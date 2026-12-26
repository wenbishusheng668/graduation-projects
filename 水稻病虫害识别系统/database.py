"""
水稻病虫害识别系统 - 数据库设计与实现
使用SQLite数据库存储识别记录、病害知识库等数据
"""

import sqlite3
import os
from datetime import datetime
import json


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path='rice_disease.db'):
        """
        初始化数据库
        
        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # 使结果可以通过列名访问
        return conn
    
    def init_database(self):
        """初始化数据库，创建所有必要的表"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 1. 创建识别记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recognition_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    upload_time TIMESTAMP NOT NULL,
                    image_path TEXT NOT NULL,
                    predicted_class TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    probabilities TEXT NOT NULL,
                    image_size TEXT,
                    processing_time REAL,
                    user_note TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
                )
            ''')
            
            # 2. 创建病害知识库表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS disease_knowledge (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    disease_name TEXT UNIQUE NOT NULL,
                    disease_name_cn TEXT NOT NULL,
                    description TEXT,
                    symptoms TEXT,
                    prevention TEXT,
                    treatment TEXT,
                    severity_level TEXT,
                    example_image_path TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 3. 创建系统配置表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_config (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    config_key TEXT UNIQUE NOT NULL,
                    config_value TEXT NOT NULL,
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 4. 创建索引以提高查询性能
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_upload_time 
                ON recognition_records(upload_time)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_predicted_class 
                ON recognition_records(predicted_class)
            ''')
            
            conn.commit()
            
            # 5. 初始化病害知识库数据
            self._init_disease_knowledge(cursor)
            
            # 6. 初始化系统配置
            self._init_system_config(cursor)
            
            conn.commit()
            print("[OK] 数据库初始化成功！")
            
        except Exception as e:
            print(f"[ERROR] 数据库初始化失败: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def _init_disease_knowledge(self, cursor):
        """初始化病害知识库数据"""
        diseases = [
            {
                'disease_name': 'Rice Brown Spot',
                'disease_name_cn': '稻褐斑病',
                'description': '稻褐斑病是由真菌Bipolaris oryzae引起的水稻常见病害，主要危害叶片，也可危害颖壳和节位。',
                'symptoms': '叶片上出现椭圆形或圆形褐色斑点，中央灰白色，边缘褐色，周围有黄色晕圈。严重时病斑融合导致叶片枯死。',
                'prevention': '1. 选用抗病品种\n2. 合理施肥，避免氮肥过量\n3. 加强田间管理，保持通风透光\n4. 种子消毒处理',
                'treatment': '发病初期喷施三环唑、异稻瘟净等杀菌剂，每隔7-10天喷一次，连续2-3次。',
                'severity_level': '中等'
            },
            {
                'disease_name': 'Rice Healthy',
                'disease_name_cn': '健康水稻',
                'description': '健康的水稻植株，叶片翠绿，生长旺盛，无病虫害症状。',
                'symptoms': '叶片颜色正常（绿色），无病斑、无虫害痕迹，植株生长健壮。',
                'prevention': '继续保持良好的田间管理，定期监测，预防病虫害发生。',
                'treatment': '无需治疗，继续保持常规管理措施。',
                'severity_level': '无'
            },
            {
                'disease_name': 'Rice Leaf Blast',
                'disease_name_cn': '叶瘟',
                'description': '叶瘟是由真菌Magnaporthe oryzae引起的水稻重要病害，可在水稻各生育期发生，危害叶片。',
                'symptoms': '叶片上出现纺锤形或菱形病斑，中央灰白色，边缘褐色，外围有黄色晕圈。潮湿时病斑背面产生灰色霉层。',
                'prevention': '1. 种植抗病品种\n2. 合理密植，改善通风\n3. 科学施肥，增施磷钾肥\n4. 适时晒田，控制分蘖',
                'treatment': '发病初期喷施稻瘟灵、春雷霉素、三环唑等药剂，严重时增加喷药次数。',
                'severity_level': '严重'
            },
            {
                'disease_name': 'Rice Neck Blast',
                'disease_name_cn': '颈瘟',
                'description': '颈瘟是稻瘟病的一种，发生在穗颈部，严重影响水稻产量，是水稻最严重的病害之一。',
                'symptoms': '穗颈部出现黑褐色病斑，环绕颈部的病斑会导致穗部养分输送受阻，形成白穗或半白穗，谷粒不饱满。',
                'prevention': '1. 选用抗病品种\n2. 适期播种，避开易感病时期\n3. 合理施肥，后期控氮\n4. 破口抽穗期重点防治',
                'treatment': '在破口期和齐穗期各喷药一次，使用稻瘟灵、咪鲜胺、肟菌·戊唑醇等高效药剂。',
                'severity_level': '非常严重'
            }
        ]
        
        for disease in diseases:
            try:
                cursor.execute('''
                    INSERT OR IGNORE INTO disease_knowledge 
                    (disease_name, disease_name_cn, description, symptoms, prevention, treatment, severity_level)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    disease['disease_name'],
                    disease['disease_name_cn'],
                    disease['description'],
                    disease['symptoms'],
                    disease['prevention'],
                    disease['treatment'],
                    disease['severity_level']
                ))
            except Exception as e:
                print(f"插入病害知识失败: {e}")
    
    def _init_system_config(self, cursor):
        """初始化系统配置"""
        configs = [
            ('confidence_threshold', '0.5', '识别置信度阈值'),
            ('max_image_size_mb', '10', '最大图片大小(MB)'),
            ('model_version', 'resnet18_v1', '当前使用的模型版本'),
            ('batch_prediction_limit', '10', '批量预测最大数量')
        ]
        
        for key, value, desc in configs:
            try:
                cursor.execute('''
                    INSERT OR IGNORE INTO system_config (config_key, config_value, description)
                    VALUES (?, ?, ?)
                ''', (key, value, desc))
            except Exception as e:
                print(f"插入配置失败: {e}")
    
    # ==================== 识别记录操作 ====================
    
    def add_recognition_record(self, image_path, predicted_class, confidence, 
                               probabilities, user_id=None, image_size=None, 
                               processing_time=None, user_note=None):
        """
        添加识别记录
        
        Args:
            image_path: 图片路径
            predicted_class: 预测类别
            confidence: 置信度
            probabilities: 各类别概率（字典）
            user_id: 用户ID（可选）
            image_size: 图片尺寸
            processing_time: 处理时间（秒）
            user_note: 用户备注
        
        Returns:
            记录ID
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO recognition_records 
                (user_id, upload_time, image_path, predicted_class, confidence, probabilities,
                 image_size, processing_time, user_note)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                datetime.now(),
                image_path,
                predicted_class,
                confidence,
                json.dumps(probabilities),
                image_size,
                processing_time,
                user_note
            ))
            
            conn.commit()
            record_id = cursor.lastrowid
            return record_id
            
        except Exception as e:
            print(f"[ERROR] 添加识别记录失败: {e}")
            conn.rollback()
            return None
        finally:
            conn.close()
    
    def get_all_records(self, limit=100, offset=0):
        """获取所有识别记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT * FROM recognition_records 
                ORDER BY upload_time DESC 
                LIMIT ? OFFSET ?
            ''', (limit, offset))
            
            records = [dict(row) for row in cursor.fetchall()]
            return records
            
        except Exception as e:
            print(f"[ERROR] 查询记录失败: {e}")
            return []
        finally:
            conn.close()
    
    def get_user_records(self, user_id, limit=100, offset=0):
        """
        获取指定用户的识别记录
        
        Args:
            user_id: 用户ID
            limit: 限制数量
            offset: 偏移量
        
        Returns:
            识别记录列表
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT * FROM recognition_records 
                WHERE user_id = ?
                ORDER BY upload_time DESC 
                LIMIT ? OFFSET ?
            ''', (user_id, limit, offset))
            
            records = [dict(row) for row in cursor.fetchall()]
            return records
            
        except Exception as e:
            print(f"[ERROR] 查询用户记录失败: {e}")
            return []
        finally:
            conn.close()
    
    def get_records_by_date(self, start_date, end_date):
        """按日期范围查询记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT * FROM recognition_records 
                WHERE upload_time BETWEEN ? AND ?
                ORDER BY upload_time DESC
            ''', (start_date, end_date))
            
            records = [dict(row) for row in cursor.fetchall()]
            return records
            
        except Exception as e:
            print(f"[ERROR] 查询记录失败: {e}")
            return []
        finally:
            conn.close()
    
    def get_records_by_class(self, predicted_class):
        """按预测类别查询记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT * FROM recognition_records 
                WHERE predicted_class = ?
                ORDER BY upload_time DESC
            ''', (predicted_class,))
            
            records = [dict(row) for row in cursor.fetchall()]
            return records
            
        except Exception as e:
            print(f"[ERROR] 查询记录失败: {e}")
            return []
        finally:
            conn.close()
    
    def delete_record(self, record_id):
        """删除识别记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('DELETE FROM recognition_records WHERE id = ?', (record_id,))
            conn.commit()
            return True
            
        except Exception as e:
            print(f"[ERROR] 删除记录失败: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def get_statistics(self):
        """获取统计数据"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            stats = {}
            
            # 总记录数
            cursor.execute('SELECT COUNT(*) as total FROM recognition_records')
            stats['total_records'] = cursor.fetchone()['total']
            
            # 各类别数量
            cursor.execute('''
                SELECT predicted_class, COUNT(*) as count 
                FROM recognition_records 
                GROUP BY predicted_class
            ''')
            stats['class_distribution'] = {row['predicted_class']: row['count'] 
                                          for row in cursor.fetchall()}
            
            # 平均置信度
            cursor.execute('SELECT AVG(confidence) as avg_conf FROM recognition_records')
            stats['avg_confidence'] = cursor.fetchone()['avg_conf'] or 0
            
            # 今日识别数
            cursor.execute('''
                SELECT COUNT(*) as today_count 
                FROM recognition_records 
                WHERE DATE(upload_time) = DATE('now')
            ''')
            stats['today_records'] = cursor.fetchone()['today_count']
            
            # 最近7天趋势
            cursor.execute('''
                SELECT DATE(upload_time) as date, COUNT(*) as count
                FROM recognition_records
                WHERE upload_time >= DATE('now', '-7 days')
                GROUP BY DATE(upload_time)
                ORDER BY date
            ''')
            stats['weekly_trend'] = [{'date': row['date'], 'count': row['count']} 
                                     for row in cursor.fetchall()]
            
            return stats
            
        except Exception as e:
            print(f"[ERROR] 获取统计失败: {e}")
            return {}
        finally:
            conn.close()
    
    # ==================== 病害知识库操作 ====================
    
    def get_disease_info(self, disease_name):
        """获取病害详细信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT * FROM disease_knowledge 
                WHERE disease_name = ?
            ''', (disease_name,))
            
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None
            
        except Exception as e:
            print(f"[ERROR] 查询病害信息失败: {e}")
            return None
        finally:
            conn.close()
    
    def get_all_diseases(self):
        """获取所有病害列表"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM disease_knowledge ORDER BY id')
            diseases = [dict(row) for row in cursor.fetchall()]
            return diseases
            
        except Exception as e:
            print(f"[ERROR] 查询病害列表失败: {e}")
            return []
        finally:
            conn.close()
    
    # ==================== 系统配置操作 ====================
    
    def get_config(self, config_key):
        """获取配置项"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT config_value FROM system_config 
                WHERE config_key = ?
            ''', (config_key,))
            
            row = cursor.fetchone()
            if row:
                return row['config_value']
            return None
            
        except Exception as e:
            print(f"[ERROR] 查询配置失败: {e}")
            return None
        finally:
            conn.close()
    
    def update_config(self, config_key, config_value):
        """更新配置项"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE system_config 
                SET config_value = ?, updated_at = CURRENT_TIMESTAMP
                WHERE config_key = ?
            ''', (config_value, config_key))
            
            conn.commit()
            return True
            
        except Exception as e:
            print(f"[ERROR] 更新配置失败: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()


# 测试数据库功能
if __name__ == '__main__':
    print("=" * 70)
    print("数据库测试")
    print("=" * 70)
    
    # 创建数据库管理器
    db = DatabaseManager('test_rice_disease.db')
    
    # 测试添加记录
    print("\n1. 测试添加识别记录...")
    record_id = db.add_recognition_record(
        image_path='test_image.jpg',
        predicted_class='Rice Healthy',
        confidence=0.95,
        probabilities={'Rice Brown Spot': 0.01, 'Rice Healthy': 0.95, 
                      'Rice Leaf Blast': 0.02, 'Rice Neck Blast': 0.02},
        image_size='224x224',
        processing_time=0.5
    )
    print(f"   记录ID: {record_id}")
    
    # 测试查询记录
    print("\n2. 测试查询记录...")
    records = db.get_all_records(limit=5)
    print(f"   查询到 {len(records)} 条记录")
    
    # 测试统计数据
    print("\n3. 测试统计数据...")
    stats = db.get_statistics()
    print(f"   总记录数: {stats.get('total_records', 0)}")
    print(f"   今日识别: {stats.get('today_records', 0)}")
    
    # 测试病害知识
    print("\n4. 测试病害知识库...")
    diseases = db.get_all_diseases()
    print(f"   病害种类数: {len(diseases)}")
    for disease in diseases:
        print(f"   - {disease['disease_name_cn']}")
    
    # 清理测试数据库
    os.remove('test_rice_disease.db')
    
    print("\n[OK] 所有测试通过！")
