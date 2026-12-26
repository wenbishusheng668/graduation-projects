"""
生长等级预测模型模块
支持多种机器学习模型：随机森林、XGBoost、LightGBM 等
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
import lightgbm as lgb
import joblib
import json
import os


class GrowthPredictor:
    """生长等级预测器"""
    
    def __init__(self):
        self.models = {
            'random_forest': RandomForestClassifier(
                n_estimators=20,  # 减少树的数量
                max_depth=5,       # 限制树的深度
                min_samples_split=10,  # 增加最小样本分割数
                min_samples_leaf=5,   # 增加最小叶节点样本数
                random_state=42
            ),
            'xgboost': xgb.XGBClassifier(
                n_estimators=20,  # 减少树的数量
                max_depth=5,       # 限制树的深度
                learning_rate=0.3,  # 增加学习率，增加随机性
                subsample=0.7,     # 减少样本采样比例
                random_state=42
            ),
            'lightgbm': lgb.LGBMClassifier(
                n_estimators=20,  # 减少树的数量
                max_depth=5,       # 限制树的深度
                learning_rate=0.3,  # 增加学习率，增加随机性
                subsample=0.7,     # 减少样本采样比例
                random_state=42
            )
        }
        self.current_model = None
        self.model_name = None
        self.class_labels = None
        self.feature_names = None
        # 不再使用标准化器
        
    def prepare_data(self, df, target_col='Class'):
        """准备训练数据"""
        # 排除非数值列（如 Random）和目标列
        exclude_cols = ['Random', target_col]
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        X = df[feature_cols]
        y = df[target_col]
        
        self.feature_names = feature_cols
        self.class_labels = sorted(y.unique())
        
        print(f"特征数量：{len(self.feature_names)}")
        print(f"类别标签：{self.class_labels}")
        print(f"数据形状：X={X.shape}, y={y.shape}")
        
        return X, y
    
    def train_model(self, X, y, model_name='random_forest', test_size=0.2, use_cv=True):
        """训练模型"""
        from sklearn.model_selection import train_test_split
        
        # 划分训练集和测试集
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        print(f"\n=== 训练 {model_name} 模型 ===")
        print(f"训练集大小：{len(X_train)}, 测试集大小：{len(X_test)}")
        
        # 获取模型
        if model_name not in self.models:
            raise ValueError(f"不支持的模型：{model_name}")
        
        model = self.models[model_name]
        
        # 不再进行标准化，直接使用原始数据训练
        print("使用原始数据训练（不进行标准化）...")
        
        # 训练
        print("开始训练...")
        model.fit(X_train, y_train)
        print("训练完成！")
        
        # 评估
        y_pred = model.predict(X_test)
        metrics = self.evaluate_model(y_test, y_pred)
        
        # 交叉验证（可选）
        cv_scores = np.array([1.0])  # 默认值
        if use_cv:
            print(f"\n正在进行 5 折交叉验证...")
            try:
                cv_scores = cross_val_score(model, X_train, y_train, cv=5)
                print(f"交叉验证得分：{cv_scores}")
                print(f"平均 CV 得分：{cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
            except KeyboardInterrupt:
                print("\n⚠️  交叉验证被中断，跳过此步骤")
                cv_scores = np.array([1.0])
        else:
            print("⚠️  跳过交叉验证（根据配置）")
        
        # 保存当前模型
        self.current_model = model
        self.model_name = model_name
        
        return {
            'model': model,
            'metrics': metrics,
            'cv_scores': cv_scores.tolist(),
            'X_test': X_test,
            'y_test': y_test,
            'y_pred': y_pred
        }
    
    def evaluate_model(self, y_true, y_pred):
        """评估模型性能"""
        metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, average='weighted'),
            'recall': recall_score(y_true, y_pred, average='weighted'),
            'f1': f1_score(y_true, y_pred, average='weighted')
        }
        
        print("\n=== 模型评估 ===")
        print(f"准确率 (Accuracy): {metrics['accuracy']:.4f}")
        print(f"精确率 (Precision): {metrics['precision']:.4f}")
        print(f"召回率 (Recall): {metrics['recall']:.4f}")
        print(f"F1 分数：{metrics['f1']:.4f}")
        
        print("\n详细分类报告:")
        print(classification_report(y_true, y_pred))
        
        return metrics
    
    def compare_models(self, X, y):
        """对比所有模型"""
        print("\n" + "=" * 60)
        print("模型对比分析")
        print("=" * 60)
        
        results = {}
        
        for model_name in self.models.keys():
            try:
                result = self.train_model(X, y, model_name=model_name)
                results[model_name] = {
                    'metrics': result['metrics'],
                    'cv_scores': result['cv_scores']
                }
            except Exception as e:
                print(f"{model_name} 训练失败：{str(e)}")
                results[model_name] = None
        
        # 找出最佳模型
        best_model = None
        best_accuracy = 0
        
        print("\n" + "=" * 60)
        print("模型性能对比")
        print("=" * 60)
        
        for model_name, result in results.items():
            if result is not None:
                acc = result['metrics']['accuracy']
                cv_mean = np.mean(result['cv_scores'])
                print(f"{model_name:25s} | 准确率：{acc:.4f} | CV 得分：{cv_mean:.4f}")
                
                if acc > best_accuracy:
                    best_accuracy = acc
                    best_model = model_name
        
        print(f"\n推荐最优模型：{best_model} (准确率：{best_accuracy:.4f})")
        
        return results, best_model
    
    def predict_single(self, input_data, model_name=None):
        """单样本预测"""
        # 验证模型是否已加载
        if self.current_model is None:
            raise ValueError("请先训练或选择一个模型")
        
        # 转换为 DataFrame
        if isinstance(input_data, dict):
            input_df = pd.DataFrame([input_data])
        elif isinstance(input_data, list):
            input_df = pd.DataFrame([input_data], columns=self.feature_names)
        else:
            input_df = input_data
        
        # 确保所有必要的列都存在
        for col in self.feature_names:
            if col not in input_df.columns:
                # 对于特征工程生成的列，尝试计算
                if '_Squared' in col:
                    base_col = col.replace('_Squared', '')
                    if base_col in input_df.columns:
                        input_df[col] = input_df[base_col] ** 2
                    else:
                        input_df[col] = 0
                elif '_over_' in col:
                    cols = col.split('_over_')
                    if len(cols) == 2 and cols[0] in input_df.columns and cols[1] in input_df.columns:
                        input_df[col] = input_df[cols[0]] / (input_df[cols[1]] + 1e-8)
                    else:
                        input_df[col] = 0
                elif col == 'Numeric_Mean':
                    # 计算数值列的均值
                    numeric_cols = [c for c in input_df.columns if c not in ['Random', 'Class']]
                    input_df[col] = input_df[numeric_cols].mean(axis=1)
                elif col == 'Numeric_Std':
                    # 计算数值列的标准差
                    numeric_cols = [c for c in input_df.columns if c not in ['Random', 'Class']]
                    input_df[col] = input_df[numeric_cols].std(axis=1)
                else:
                    # 其他缺失列设为0
                    input_df[col] = 0
        
        # 确保列顺序一致
        input_df = input_df[self.feature_names]
        
        # 不再标准化，直接预测
        prediction = self.current_model.predict(input_df)[0]
        probabilities = self.current_model.predict_proba(input_df)[0]
        
        # 将 NumPy 类型转换为 Python 原生类型
        if hasattr(prediction, 'item'):
            prediction = prediction.item()
        
        result = {
            'predicted_class': int(prediction) if isinstance(prediction, (int, np.integer)) else prediction,
            'confidence': float(max(probabilities)),
            'probabilities': {str(k): float(v) for k, v in zip(self.class_labels, probabilities.tolist())}
        }
        
        print(f"\n预测结果：{prediction}")
        print(f"置信度：{result['confidence']:.4f}")
        print(f"各类别概率：{result['probabilities']}")
        
        return result
    
    def predict_batch(self, data, model_name=None):
        """批量预测"""
        # 验证模型是否已加载
        if self.current_model is None:
            raise ValueError("请先训练或选择一个模型")
        
        # 转换为 DataFrame
        if isinstance(data, pd.DataFrame):
            input_df = data
        elif isinstance(data, dict):
            input_df = pd.DataFrame(data)
        else:
            input_df = pd.DataFrame(data, columns=self.feature_names)
        
        # 确保所有必要的列都存在
        for col in self.feature_names:
            if col not in input_df.columns:
                # 对于特征工程生成的列，尝试计算
                if '_Squared' in col:
                    base_col = col.replace('_Squared', '')
                    if base_col in input_df.columns:
                        input_df[col] = input_df[base_col] ** 2
                    else:
                        input_df[col] = 0
                elif '_over_' in col:
                    cols = col.split('_over_')
                    if len(cols) == 2 and cols[0] in input_df.columns and cols[1] in input_df.columns:
                        input_df[col] = input_df[cols[0]] / (input_df[cols[1]] + 1e-8)
                    else:
                        input_df[col] = 0
                elif col == 'Numeric_Mean':
                    # 计算数值列的均值
                    numeric_cols = [c for c in input_df.columns if c not in ['Random', 'Class']]
                    input_df[col] = input_df[numeric_cols].mean(axis=1)
                elif col == 'Numeric_Std':
                    # 计算数值列的标准差
                    numeric_cols = [c for c in input_df.columns if c not in ['Random', 'Class']]
                    input_df[col] = input_df[numeric_cols].std(axis=1)
                else:
                    # 其他缺失列设为0
                    input_df[col] = 0
        
        # 确保列顺序一致
        input_df = input_df[self.feature_names]
        
        # 不再标准化，直接预测
        predictions = self.current_model.predict(input_df)
        probabilities = self.current_model.predict_proba(input_df)
        
        results = []
        for i, pred in enumerate(predictions):
            result = {
                'index': i,
                'predicted_class': pred,
                'confidence': float(max(probabilities[i])),
                'probabilities': dict(zip(self.class_labels, probabilities[i].tolist()))
            }
            results.append(result)
        
        print(f"\n批量预测完成，共 {len(results)} 条记录")
        
        return results
    
    def save_model(self, model_name=None, save_path='models/saved_models/', user_id=None):
        """保存模型"""
        if self.current_model is None:
            raise ValueError("没有可保存的模型")
        
        os.makedirs(save_path, exist_ok=True)
        
        if model_name is None:
            model_name = self.model_name or 'growth_predictor'
        
        # 添加用户ID到文件名，避免不同用户的模型互相覆盖
        if user_id is not None:
            model_name_with_user = f'{model_name}_user{user_id}'
        else:
            model_name_with_user = model_name
        
        # 保存模型
        file_path = os.path.join(save_path, f'{model_name_with_user}_model.pkl')
        joblib.dump(self.current_model, file_path)
        
        # 保存特征名称和类别标签
        model_info_path = os.path.join(save_path, f'{model_name_with_user}_model_info.json')
        import json
        # 确保所有值都是 Python 原生类型
        model_info = {
            'feature_names': self.feature_names,
            'class_labels': [int(label) if isinstance(label, (np.integer, np.int32, np.int64)) else label for label in self.class_labels],
            'model_name': self.model_name,
            'user_id': user_id
        }
        with open(model_info_path, 'w', encoding='utf-8') as f:
            json.dump(model_info, f, ensure_ascii=False, indent=2)
        
        # 不再保存标准化器
        print(f"\n模型已保存到：{file_path}")
        print(f"模型信息已保存到：{model_info_path}")
        
        return file_path
    
    def load_model(self, model_path):
        """加载模型"""
        self.current_model = joblib.load(model_path)
        
        # 从文件名提取模型名称
        model_name = os.path.basename(model_path).replace('_model.pkl', '')
        # 移除用户ID后缀，恢复原始模型名称
        if '_user' in model_name:
            model_name = model_name.split('_user')[0]
        self.model_name = model_name
        
        # 加载模型信息
        model_info_path = model_path.replace('_model.pkl', '_model_info.json')
        import json
        if os.path.exists(model_info_path):
            with open(model_info_path, 'r', encoding='utf-8') as f:
                model_info = json.load(f)
            self.feature_names = model_info.get('feature_names', [])
            self.class_labels = model_info.get('class_labels', [])
            print(f"从 {model_info_path} 加载模型信息")
        else:
            # 设置默认特征名称
            self.feature_names = [
                'ACHP', 'PHR', 'AWWGV', 'ALAP', 'ANPL', 'ARD',
                'ADWR', 'PDMVG', 'ARL', 'AWWR', 'ADWV', 'PDMRG'
            ]
            # 设置默认类别标签
            self.class_labels = [0, 1, 2, 3, 4, 5]
            print("未找到模型信息文件，使用默认特征名称")
        
        # 不再加载标准化器
        print(f"模型已从 {model_path} 加载")
        print(f"模型名称：{model_name}")
        print(f"特征数量：{len(self.feature_names)}")
        print(f"特征名称：{self.feature_names}")
        
        return self.current_model
    
    def get_feature_importance(self, model_name=None, top_n=10):
        """获取特征重要性"""
        if self.current_model is None:
            raise ValueError("请先加载或训练模型")
        
        # 使用指定的模型或当前模型
        model = self.models.get(model_name, self.current_model) if model_name else self.current_model
        model_name_to_use = model_name or self.model_name
        
        if hasattr(model, 'feature_importances_'):
            importance = model.feature_importances_
            feature_importance = list(zip(self.feature_names, importance))
            feature_importance.sort(key=lambda x: x[1], reverse=True)
            
            print(f"\nTop {top_n} 重要特征 ({model_name_to_use}):")
            for i, (feature, score) in enumerate(feature_importance[:top_n]):
                print(f"{i+1}. {feature}: {score:.4f}")
            
            # 返回完整数据
            return {
                'model_name': model_name_to_use,
                'feature_names': self.feature_names,
                'importance': {feat: float(imp) for feat, imp in feature_importance},
                'importance_list': [{'feature': feat, 'importance': float(imp)} 
                                   for feat, imp in feature_importance]
            }
        elif hasattr(model, 'coef_'):
            # 对于逻辑回归等线性模型，使用系数绝对值作为重要性
            importance = np.abs(model.coef_).mean(axis=0)
            feature_importance = list(zip(self.feature_names, importance))
            feature_importance.sort(key=lambda x: x[1], reverse=True)
            
            return {
                'model_name': model_name_to_use,
                'feature_names': self.feature_names,
                'importance': {feat: float(imp) for feat, imp in feature_importance},
                'importance_list': [{'feature': feat, 'importance': float(imp)} 
                                   for feat, imp in feature_importance]
            }
        else:
            print(f"该模型 ({type(model).__name__}) 不支持特征重要性分析")
            return None
    
    def get_confusion_matrix(self, X_test, y_test, model_name=None):
        """获取混淆矩阵"""
        if self.current_model is None:
            raise ValueError("请先加载或训练模型")
        
        # 使用指定的模型或当前模型
        model = self.models.get(model_name, self.current_model) if model_name else self.current_model
        model_name_to_use = model_name or self.model_name
        
        # 预测
        y_pred = model.predict(X_test)
        
        # 计算混淆矩阵
        cm = confusion_matrix(y_test, y_pred, labels=self.class_labels)
        
        print(f"\n混淆矩阵 ({model_name_to_use}):")
        print(cm)
        
        return {
            'model_name': model_name_to_use,
            'matrix': cm.tolist(),
            'labels': self.class_labels,
            'feature_names': self.feature_names
        }


# 测试代码
if __name__ == "__main__":
    # 示例用法
    predictor = GrowthPredictor()
    
    # 这里需要先有预处理后的数据才能训练
    print("生长等级预测器已初始化")
    print(f"支持的模型：{list(predictor.models.keys())}")
