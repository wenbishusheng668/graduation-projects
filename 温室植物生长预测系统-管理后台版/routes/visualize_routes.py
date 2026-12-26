"""
数据可视化模块 API 路由
"""
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

visualize_bp = Blueprint('visualize', __name__, url_prefix='/api/visualize')


def init_visualize_routes(app, db, Dataset, PredictionRecord, SystemLog, log_action):
    """初始化可视化路由"""
    
    @visualize_bp.route('/distribution', methods=['POST'])
    @login_required
    def visualize_distribution():
        """类别分布可视化 - 从数据库查询预测记录"""
        try:
            # 从数据库查询该用户的所有预测记录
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
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='visualize_distribution',
                module='visualization',
                status='success',
                description='查看类别分布图',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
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
    
    @visualize_bp.route('/correlation', methods=['POST'])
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
            feature_names = ['ACHP', 'PHR', 'AWWGV', 'ALAP', 'ANPL', 'ARD', 
                           'ADWR', 'PDMVG', 'ARL', 'AWWR', 'ADWV', 'PDMRG']
            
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
            correlation_matrix = {}
            
            for feat1 in feature_names:
                correlation_matrix[feat1] = {}
                for feat2 in feature_names:
                    if feat1 in features_data and feat2 in features_data:
                        data1 = features_data[feat1]
                        data2 = features_data[feat2]
                        
                        if len(data1) > 1 and len(data2) > 1:
                            # 计算皮尔逊相关系数
                            mean1 = sum(data1) / len(data1)
                            mean2 = sum(data2) / len(data2)
                            
                            numerator = sum((d1 - mean1) * (d2 - mean2) 
                                          for d1, d2 in zip(data1, data2))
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
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='visualize_correlation',
                module='visualization',
                status='success',
                description='查看特征相关性热力图',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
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
    
    @visualize_bp.route('/trend', methods=['POST'])
    @login_required
    def visualize_trend():
        """数据趋势分析 - 从数据库查询预测记录中的特征数据"""
        try:
            data = request.json
            feature = data.get('feature')
            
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
            
            # 计算统计信息
            mean_val = sum(sample_data) / len(sample_data)
            std_val = (sum((x - mean_val) ** 2 for x in sample_data) / len(sample_data)) ** 0.5
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='visualize_trend',
                module='visualization',
                status='success',
                description=f'查看特征 {feature} 趋势图',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'feature': feature,
                'labels': labels,
                'data': sample_data,
                'min': float(min(sample_data)),
                'max': float(max(sample_data)),
                'mean': float(mean_val),
                'std': float(std_val),
                'total_records': len(records)
            })
            
        except Exception as e:
            print(f"[错误] 趋势可视化失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @visualize_bp.route('/scatter', methods=['POST'])
    @login_required
    def visualize_scatter():
        """散点图分析 - 支持从文件或数据库查询"""
        try:
            data = request.json
            file_path = data.get('file_path')
            x_feature = data.get('x_feature')
            y_feature = data.get('y_feature')
            color_by = data.get('color_by', 'predicted_class')
            
            scatter_data = []
            
            # 如果提供了文件路径，从文件读取
            if file_path and os.path.exists(file_path):
                df = pd.read_csv(file_path)
                
                # 采样避免数据量过大
                if len(df) > 500:
                    df = df.sample(n=500, random_state=42)
                
                for cls in df[color_by].unique():
                    cls_data = df[df[color_by] == cls]
                    scatter_data.append({
                        'class': str(cls),
                        'x': cls_data[x_feature].tolist() if x_feature else [],
                        'y': cls_data[y_feature].tolist() if y_feature else []
                    })
            else:
                # 从数据库查询预测记录
                records = PredictionRecord.query.filter_by(user_id=current_user.id).all()
                
                if not records:
                    return jsonify({
                        'error': '暂无预测记录',
                        'data': []
                    }), 404
                
                import json
                x_values = []
                y_values = []
                classes = []
                
                for record in records:
                    try:
                        input_data = json.loads(record.input_data)
                        if x_feature in input_data and y_feature in input_data:
                            x_values.append(float(input_data[x_feature]))
                            y_values.append(float(input_data[y_feature]))
                            classes.append(str(record.predicted_class))
                    except:
                        continue
                
                # 按类别分组
                unique_classes = list(set(classes))
                for cls in unique_classes:
                    indices = [i for i, c in enumerate(classes) if c == cls]
                    scatter_data.append({
                        'class': cls,
                        'x': [x_values[i] for i in indices],
                        'y': [y_values[i] for i in indices]
                    })
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='visualize_scatter',
                module='visualization',
                status='success',
                description=f'查看散点图 ({x_feature} vs {y_feature})',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'x_feature': x_feature,
                'y_feature': y_feature,
                'color_by': color_by,
                'data': scatter_data
            })
            
        except Exception as e:
            print(f"[错误] 散点图失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @visualize_bp.route('/boxplot', methods=['POST'])
    @login_required
    def visualize_boxplot():
        """箱线图分析 - 支持从文件或数据库查询"""
        try:
            data = request.json
            file_path = data.get('file_path')
            feature = data.get('feature')
            group_by = data.get('group_by', 'predicted_class')
            
            boxplot_data = []
            
            # 如果提供了文件路径，从文件读取
            if file_path and os.path.exists(file_path):
                df = pd.read_csv(file_path)
                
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
            else:
                # 从数据库查询预测记录
                records = PredictionRecord.query.filter_by(user_id=current_user.id).all()
                
                if not records:
                    return jsonify({
                        'error': '暂无预测记录',
                        'data': []
                    }), 404
                
                import json
                groups_data = {}
                
                for record in records:
                    try:
                        input_data = json.loads(record.input_data)
                        if feature in input_data:
                            group_key = str(record.predicted_class)
                            if group_key not in groups_data:
                                groups_data[group_key] = []
                            groups_data[group_key].append(float(input_data[feature]))
                    except:
                        continue
                
                for group in sorted(groups_data.keys()):
                    values = groups_data[group]
                    if values:
                        arr = np.array(values)
                        boxplot_data.append({
                            'group': group,
                            'values': values,
                            'min': float(np.min(arr)),
                            'q1': float(np.percentile(arr, 25)),
                            'median': float(np.median(arr)),
                            'q3': float(np.percentile(arr, 75)),
                            'max': float(np.max(arr)),
                            'mean': float(np.mean(arr))
                        })
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='visualize_boxplot',
                module='visualization',
                status='success',
                description=f'查看箱线图 ({feature})',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'feature': feature,
                'group_by': group_by,
                'data': boxplot_data
            })
            
        except Exception as e:
            print(f"[错误] 箱线图失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @visualize_bp.route('/dashboard-metrics', methods=['GET'])
    @login_required
    def get_dashboard_metrics():
        """获取仪表板核心指标"""
        try:
            # 总预测次数
            total_predictions = PredictionRecord.query.filter_by(
                user_id=current_user.id
            ).count()
            
            # 总数据集数
            if current_user.role == 'admin':
                total_datasets = Dataset.query.count()
            else:
                total_datasets = Dataset.query.filter_by(
                    user_id=current_user.id
                ).count()
            
            # 最近 7 天预测趋势
            seven_days_ago = datetime.utcnow() - timedelta(days=7)
            trend_query = PredictionRecord.query.filter(
                PredictionRecord.user_id == current_user.id,
                PredictionRecord.created_at >= seven_days_ago
            )
            
            trend_data = []
            for i in range(7):
                date = seven_days_ago + timedelta(days=i)
                date_str = date.strftime('%Y-%m-%d')
                count = trend_query.filter(
                    PredictionRecord.created_at >= date,
                    PredictionRecord.created_at < date + timedelta(days=1)
                ).count()
                trend_data.append({
                    'date': date_str,
                    'count': count
                })
            
            # 模型使用统计
            model_stats = db.session.query(
                PredictionRecord.model_used,
                db.func.count(PredictionRecord.id)
            ).filter_by(user_id=current_user.id).group_by(
                PredictionRecord.model_used
            ).all()
            
            # 类别分布
            class_stats = db.session.query(
                PredictionRecord.predicted_class,
                db.func.count(PredictionRecord.id)
            ).filter_by(user_id=current_user.id).group_by(
                PredictionRecord.predicted_class
            ).all()
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='get_dashboard_metrics',
                module='visualization',
                status='success',
                description='查看仪表板核心指标',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'total_predictions': total_predictions,
                'total_datasets': total_datasets,
                'recent_trend': trend_data,
                'model_usage': [{'model': m, 'count': c} for m, c in model_stats],
                'class_distribution': [{'class': c, 'count': cnt} for c, cnt in class_stats]
            })
            
        except Exception as e:
            print(f"[错误] 获取仪表板指标失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @visualize_bp.route('/environment-compliance', methods=['GET'])
    @login_required
    def get_environment_compliance():
        """获取环境因子达标率"""
        try:
            # 这里可以定义环境因子的标准范围
            # 示例：假设的标准值（需要根据实际情况调整）
            standards = {
                'ACHP': {'min': 30, 'max': 50},
                'PHR': {'min': 40, 'max': 70},
                'ALAP': {'min': 600, 'max': 1200},
                'ARD': {'min': 10, 'max': 20}
            }
            
            # 从数据库查询预测记录
            records = PredictionRecord.query.filter_by(user_id=current_user.id).all()
            
            if not records:
                return jsonify({
                    'error': '暂无数据',
                    'compliance_rates': {}
                }), 404
            
            import json
            feature_values = {feat: [] for feat in standards.keys()}
            
            for record in records:
                try:
                    input_data = json.loads(record.input_data)
                    for feat in standards.keys():
                        if feat in input_data:
                            feature_values[feat].append(float(input_data[feat]))
                except:
                    continue
            
            # 计算达标率
            compliance_rates = {}
            for feat, values in feature_values.items():
                if values:
                    compliant = sum(1 for v in values 
                                  if standards[feat]['min'] <= v <= standards[feat]['max'])
                    rate = (compliant / len(values)) * 100
                    compliance_rates[feat] = {
                        'total': len(values),
                        'compliant': compliant,
                        'rate': round(rate, 2)
                    }
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='get_environment_compliance',
                module='visualization',
                status='success',
                description='查看环境因子达标率',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'standards': standards,
                'compliance_rates': compliance_rates
            })
            
        except Exception as e:
            print(f"[错误] 获取环境达标率失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @visualize_bp.route('/comparison', methods=['POST'])
    @login_required
    def visualize_comparison():
        """多特征对比分析"""
        try:
            data = request.json
            features = data.get('features', [])
            
            if not features:
                return jsonify({'error': '请至少选择一个特征'}), 400
            
            # 从数据库查询预测记录
            records = PredictionRecord.query.filter_by(user_id=current_user.id).all()
            
            if not records:
                return jsonify({'error': '暂无预测记录'}), 404
            
            import json
            features_data = {feat: [] for feat in features}
            
            for record in records:
                try:
                    input_data = json.loads(record.input_data)
                    for feat in features:
                        if feat in input_data:
                            features_data[feat].append(float(input_data[feat]))
                except:
                    continue
            
            # 计算每个特征的统计信息
            comparison_data = {}
            for feat, values in features_data.items():
                if values:
                    arr = np.array(values)
                    comparison_data[feat] = {
                        'values': values,
                        'count': len(values),
                        'mean': float(np.mean(arr)),
                        'std': float(np.std(arr)),
                        'min': float(np.min(arr)),
                        'max': float(np.max(arr)),
                        'median': float(np.median(arr)),
                        'variance': float(np.var(arr))
                    }
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='visualize_comparison',
                module='visualization',
                status='success',
                description=f'多特征对比分析：{features}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'features': features,
                'data': comparison_data,
                'total_records': len(records)
            })
            
        except Exception as e:
            print(f"[错误] 对比分析失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @visualize_bp.route('/time-series', methods=['POST'])
    @login_required
    def visualize_time_series():
        """时间序列分析"""
        try:
            data = request.json
            feature = data.get('feature')
            time_range = data.get('time_range', 'all')  # 'day', 'week', 'month', 'all'
            
            # 从数据库查询预测记录
            query = PredictionRecord.query.filter_by(user_id=current_user.id)
            
            # 时间范围过滤
            now = datetime.utcnow()
            if time_range == 'day':
                start_time = now - timedelta(days=1)
            elif time_range == 'week':
                start_time = now - timedelta(weeks=1)
            elif time_range == 'month':
                start_time = now - timedelta(days=30)
            else:
                start_time = None
            
            if start_time:
                records = query.filter(PredictionRecord.created_at >= start_time).all()
            else:
                records = query.all()
            
            if not records:
                return jsonify({'error': '暂无数据'}), 404
            
            import json
            time_series_data = []
            
            for record in records:
                try:
                    input_data = json.loads(record.input_data)
                    if feature and feature in input_data:
                        time_series_data.append({
                            'timestamp': record.created_at.isoformat(),
                            'value': float(input_data[feature]),
                            'predicted_class': str(record.predicted_class)
                        })
                except:
                    continue
            
            # 按时间排序
            time_series_data.sort(key=lambda x: x['timestamp'])
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='visualize_time_series',
                module='visualization',
                status='success',
                description=f'时间序列分析：{feature}, 范围：{time_range}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'feature': feature,
                'time_range': time_range,
                'data': time_series_data,
                'total_records': len(time_series_data)
            })
            
        except Exception as e:
            print(f"[错误] 时间序列分析失败：{e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    @visualize_bp.route('/export-data', methods=['POST'])
    @login_required
    def export_visualization_data():
        """导出可视化数据"""
        try:
            data = request.json
            chart_type = data.get('chart_type')
            chart_data = data.get('data')
            
            if not chart_type or not chart_data:
                return jsonify({'error': '参数不完整'}), 400
            
            # 生成 CSV 格式
            import csv
            from io import StringIO
            
            output = StringIO()
            
            if chart_type == 'distribution':
                writer = csv.writer(output)
                writer.writerow(['类别', '数量'])
                for cls, count in chart_data.items():
                    writer.writerow([cls, count])
            
            elif chart_type == 'correlation':
                writer = csv.writer(output)
                features = list(chart_data.keys())
                writer.writerow([''] + features)
                for feat1 in features:
                    row = [feat1] + [chart_data[feat1][feat2] for feat2 in features]
                    writer.writerow(row)
            
            elif chart_type == 'trend':
                writer = csv.writer(output)
                writer.writerow(['序号', '数值'])
                for i, val in enumerate(chart_data.get('values', [])):
                    writer.writerow([i+1, val])
            
            else:
                return jsonify({'error': '不支持的图表类型'}), 400
            
            # 记录日志
            log = SystemLog(
                user_id=current_user.id,
                action='export_visualization_data',
                module='visualization',
                status='success',
                description=f'导出可视化数据：{chart_type}',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            output.seek(0)
            from flask import send_file
            return send_file(
                io.BytesIO(output.getvalue().encode('utf-8')),
                mimetype='text/csv',
                as_attachment=True,
                download_name=f'visualization_{chart_type}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            )
            
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
    
    # 注册蓝图
    app.register_blueprint(visualize_bp)


def count_csv_rows(filepath):
    """统计 CSV 文件行数"""
    try:
        df = pd.read_csv(filepath)
        return len(df)
    except:
        return 0
