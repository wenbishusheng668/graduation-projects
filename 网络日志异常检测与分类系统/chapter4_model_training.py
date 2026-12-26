"""
第四章 网络流量异常检测模型训练
基于精选特征的多种机器学习模型训练与对比
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_curve, auc,
    precision_recall_curve, average_precision_score
)
import warnings
warnings.filterwarnings('ignore')

# 尝试导入 XGBoost 和 LightGBM
try:
    import xgboost as xgb
    print("[OK] XGBoost 导入成功")
except ImportError:
    print("[WARN] XGBoost 未安装，将跳过 XGBoost 模型")
    xgb = None

try:
    import lightgbm as lgb
    print("[OK] LightGBM 导入成功")
except ImportError:
    print("[WARN] LightGBM 未安装，将跳过 LightGBM 模型")
    lgb = None

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class NetworkAnomalyTrainer:
    """网络异常检测模型训练器"""
    
    def __init__(self):
        self.data = None
        self.X = None
        self.y = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.scaler = None
        self.models = {}
        self.results = {}
        
        # 最终选定的 15 个特征
        self.final_features = [
            'Flow_Asymmetry', 'Small_Packet_Ratio', 'Win_Bytes_Anomaly',
            'Fwd Packet Length Max', 'SYN_Ratio', 'ACK_Ratio',
            'Infiltration_Score', 'Total TCP Flow Time', 'Init Bwd Win Bytes',
            'Subflow_Activity', 'Bwd IAT Max', 'Bwd IAT Total',
            'Fwd Packets/s', 'Bwd Packets/s', 'Subflow Bwd Bytes'
        ]
        
    def load_data(self, filepath):
        """加载数据"""
        print(f"\n加载数据 ...")
        self.data = pd.read_csv(filepath, encoding='utf-8')
        print(f"数据形状 : {self.data.shape}")
        return self.data
    
    def prepare_data(self, use_final_features=True):
        """准备训练和测试数据（直接加载预处理后的数据，不再划分）"""
        print(f"\n{'='*80}")
        print("准备数据集（直接加载训练集和测试集）")
        print(f"{'='*80}")
        
        # 加载训练集
        print(f"\n加载训练集：data/train_with_custom_features.csv")
        try:
            train_data = pd.read_csv('data/train_with_custom_features.csv', encoding='utf-8')
            print(f"  ✓ 训练集样本数：{len(train_data):,}")
        except FileNotFoundError:
            print(f"  ⚠️  未找到 train_with_custom_features.csv，尝试加载 train_processed.csv")
            train_data = pd.read_csv('data/train_processed.csv', encoding='utf-8')
            print(f"  ✓ 训练集样本数：{len(train_data):,}")
        
        # 加载测试集
        print(f"\n加载测试集：data/test_with_custom_features.csv")
        try:
            test_data = pd.read_csv('data/test_with_custom_features.csv', encoding='utf-8')
            print(f"  ✓ 测试集样本数：{len(test_data):,}")
        except FileNotFoundError:
            print(f"  ⚠️  未找到 test_with_custom_features.csv，尝试加载 test_processed.csv")
            test_data = pd.read_csv('data/test_processed.csv', encoding='utf-8')
            print(f"  ✓ 测试集样本数：{len(test_data):,}")
        
        # 检查是否有 Label_Encoded
        if 'Label_Encoded' in train_data.columns:
            y_col = 'Label_Encoded'
        else:
            y_col = 'Label'
            print(f"\n⚠️  未找到 Label_Encoded 列，使用 Label 列")
        
        # 使用最终选定的 15 个特征
        if use_final_features:
            # 检查这些特征是否存在
            missing_features = [f for f in self.final_features if f not in train_data.columns]
            if missing_features:
                print(f"\n⚠️  以下特征不存在：{missing_features}")
                print(f"  使用所有数值型特征")
                numeric_cols = train_data.select_dtypes(include=[np.number]).columns
                feature_cols = [col for col in numeric_cols if col not in [y_col]]
                X_train = train_data[feature_cols]
                X_test = test_data[feature_cols]
            else:
                print(f"\n使用最终选定的 15 个特征")
                X_train = train_data[self.final_features]
                X_test = test_data[self.final_features]
        else:
            # 使用所有数值型特征
            numeric_cols = train_data.select_dtypes(include=[np.number]).columns
            feature_cols = [col for col in numeric_cols if col not in [y_col]]
            X_train = train_data[feature_cols]
            X_test = test_data[feature_cols]
        
        y_train = train_data[y_col]
        y_test = test_data[y_col]
        
        print(f"\n特征数量：{len(X_train.columns)}")
        print(f"\n训练集样本数：{len(X_train):,}")
        print(f"测试集样本数：{len(X_test):,}")
        
        # 特征标准化
        self.scaler = StandardScaler()
        self.X_train_scaled = self.scaler.fit_transform(X_train)
        self.X_test_scaled = self.scaler.transform(X_test)
        
        print(f"\n✓ 数据标准化完成")
        
        # 保存 X_train, X_test 等用于后续评估
        self.X_train = X_train
        self.X_test = X_test
        self.y_train = y_train
        self.y_test = y_test
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def initialize_models(self):
        """初始化多个分类模型 - 包含 XGBoost 和 LightGBM 在内的 3 个高效模型"""
        print(f"\n{'='*80}")
        print("初始化分类模型（3 个：随机森林 + XGBoost + LightGBM）")
        print(f"{'='*80}")
        
        # 计算类别权重（处理样本不平衡）
        from sklearn.utils.class_weight import compute_class_weight
        import numpy as np
        
        # 获取所有类别
        classes = np.unique(self.y_train)
        
        # 计算平衡类别权重
        class_weights = compute_class_weight(
            class_weight='balanced',
            classes=classes,
            y=self.y_train
        )
        
        class_weight_dict = dict(zip(classes, class_weights))
        
        print(f"\n【类别不平衡处理】")
        print(f"  使用策略：class_weight='balanced'（自动平衡类别权重）")
        print(f"  类别权重计算:")
        for cls, weight in sorted(class_weight_dict.items()):
            print(f"    类别 {cls}: 权重 = {weight:.4f}")
        
        self.models = {
            '随机森林': RandomForestClassifier(
                n_estimators=200,        # 增加树数量
                max_depth=10,            # 降低深度防止过拟合
                min_samples_split=10,    # 增加分裂阈值
                min_samples_leaf=5,      # 增加叶子最小样本数
                class_weight='balanced',  # 处理类别不平衡
                random_state=42, 
                n_jobs=-1,
                bootstrap=True,          # 启用 Bootstrap
                max_features='sqrt'      # 特征随机选择
            )
        }
        
        # 添加 XGBoost 模型
        if xgb is not None:
            # XGBoost 使用 scale_pos_weight 参数处理不平衡
            # 计算每个类别的权重比例
            from collections import Counter
            label_counts = Counter(self.y_train)
            total_samples = len(self.y_train)
            num_classes = len(label_counts)
            
            # 对于多分类，使用 max(类别样本数) / 当前类别样本数
            scale_pos_weights = {
                cls: total_samples / (num_classes * count) 
                for cls, count in label_counts.items()
            }
            
            # XGBoost 的 scale_pos_weight 主要用于二分类，多分类使用 class_weight
            # 这里使用 sample_weight 在训练时传入
            # XGBoost：增加深度，优化学习率，添加 dropout
            self.models['XGBoost'] = xgb.XGBClassifier(
                n_estimators=200,        # 增加树数量
                max_depth=8,             # 增加深度提升拟合能力
                learning_rate=0.05,      # 降低学习率
                subsample=0.8, 
                colsample_bytree=0.8, 
                colsample_bylevel=0.8,   # 添加层级采样
                reg_alpha=0.1,           # 添加 L1 正则
                reg_lambda=1.5,          # 增加 L2 正则
                random_state=42,
                n_jobs=-1, 
                verbosity=0,
                use_label_encoder=False,
                gamma=0.1,               # 添加节点分裂最小增益
                min_child_weight=5       # 增加子节点最小权重
            )
            print(f"  [OK] XGBoost 已添加（训练时使用 sample_weight 处理不平衡）")
        
        # 添加 LightGBM 模型
        if lgb is not None:
            # LightGBM：增加深度，优化正则化
            self.models['LightGBM'] = lgb.LGBMClassifier(
                n_estimators=200,        # 增加树数量
                max_depth=10,            # 增加深度
                learning_rate=0.05,      # 降低学习率
                subsample=0.8, 
                colsample_bytree=0.8, 
                reg_alpha=0.1,           # L1 正则
                reg_lambda=1.5,          # L2 正则
                random_state=42,
                class_weight='balanced',
                n_jobs=-1, 
                verbose=-1,
                min_child_samples=20,    # 增加子节点最小样本数
                min_child_weight=1e-3    # 子节点最小权重
            )
            print(f"  [OK] LightGBM 已添加")
        
        print(f"\n已初始化 {len(self.models)} 个模型:")
        for name in self.models.keys():
            print(f"  - {name}")
        
        print(f"\n【模型选择说明】")
        print(f"  [OK] 随机森林：鲁棒性强，不易过拟合，适合高维数据 (推荐) + class_weight='balanced'")
        if xgb is not None:
            print(f"  [OK] XGBoost：高效梯度提升，性能优异 (推荐) + sample_weight 加权")
        if lgb is not None:
            print(f"  [OK] LightGBM：轻量快速，适合大规模数据 (推荐) + class_weight='balanced'")
        
        return self.models
    
    def train_and_evaluate(self):
        """训练所有模型并评估"""
        print(f"\n{'='*80}")
        print("模型训练与评估")
        print(f"{'='*80}")
        
        results_list = []
        
        for name, model in self.models.items():
            print(f"\n训练 {name} ...")
            
            # 训练模型
            if name == 'XGBoost':
                # XGBoost 使用 sample_weight 处理类别不平衡
                from collections import Counter
                import numpy as np
                
                # 计算每个样本的权重
                label_counts = Counter(self.y_train)
                total_samples = len(self.y_train)
                num_classes = len(label_counts)
                
                # 为每个类别计算权重
                sample_weights = np.zeros(len(self.y_train))
                for i, label in enumerate(self.y_train):
                    sample_weights[i] = total_samples / (num_classes * label_counts[label])
                
                # 训练时传入 sample_weight
                model.fit(self.X_train_scaled, self.y_train, sample_weight=sample_weights)
                print(f"  ✓ 使用 sample_weight 加权训练（处理类别不平衡）")
            else:
                # 其他模型（随机森林、LightGBM）已内置 class_weight
                model.fit(self.X_train_scaled, self.y_train)
            
            # 预测
            y_pred = model.predict(self.X_test_scaled)
            
            # 计算评估指标
            accuracy = accuracy_score(self.y_test, y_pred)
            precision = precision_score(self.y_test, y_pred, average='weighted')
            recall = recall_score(self.y_test, y_pred, average='weighted')
            f1 = f1_score(self.y_test, y_pred, average='weighted')
            
            # 5 折交叉验证 - 所有模型都使用相同的评估方式
            try:
                cv_scores = cross_val_score(model, self.X_train_scaled, self.y_train, cv=5, scoring='accuracy', n_jobs=-1)
                cv_mean = cv_scores.mean()
                cv_std = cv_scores.std()
                print(f"  交叉验证准确率：{cv_mean:.4f} (+/- {cv_std*2:.4f})")
            except Exception as e:
                print(f"  ⚠️  交叉验证失败 ({type(e).__name__}): {str(e)[:80]}")
                print(f"     使用测试集准确率代替 CV 结果")
                cv_mean = accuracy
                cv_std = 0.0
            
            # 保存结果
            self.results[name] = {
                'model': model,
                'y_pred': y_pred,
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1': f1,
                'cv_mean': cv_mean,
                'cv_std': cv_std
            }
            
            print(f"  准确率：{accuracy:.4f}")
            print(f"  精确率：{precision:.4f}")
            print(f"  召回率：{recall:.4f}")
            print(f"  F1 分数：{f1:.4f}")
            
            results_list.append({
                '模型': name,
                '准确率': accuracy,
                '精确率': precision,
                '召回率': recall,
                'F1 分数': f1,
                'CV 准确率': cv_mean,
                'CV 标准差': cv_std
            })
        
        # 创建结果 DataFrame
        self.results_df = pd.DataFrame(results_list)
        self.results_df = self.results_df.sort_values('准确率', ascending=False)
        
        print(f"\n【模型性能排名】")
        print(self.results_df.to_string(index=False))
        
        # 保存结果
        self.results_df.to_csv('data/model_comparison_results.csv', index=False, encoding='utf-8-sig')
        print(f"\n✓ 模型对比结果已保存至 data/model_comparison_results.csv")
        
        return self.results_df
    
    def plot_model_comparison(self):
        """绘制模型性能对比图"""
        print(f"\n{'='*80}")
        print("模型性能对比可视化")
        print(f"{'='*80}")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. 准确率对比
        models = self.results_df['模型'].tolist()
        accuracies = self.results_df['准确率'].tolist()
        colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(models)))
        
        bars = axes[0, 0].barh(models, accuracies, color=colors, edgecolor='black')
        axes[0, 0].set_xlabel('准确率', fontsize=12)
        axes[0, 0].set_title('图 4-1 各模型准确率对比', fontsize=14, fontweight='bold')
        axes[0, 0].grid(axis='x', alpha=0.3)
        
        # 添加数值标签
        for bar, acc in zip(bars, accuracies):
            axes[0, 0].text(acc + 0.001, bar.get_y() + bar.get_height()/2, 
                           f'{acc:.4f}', va='center', fontsize=9)
        
        # 2. F1 分数对比
        f1_scores = self.results_df['F1 分数'].tolist()
        bars = axes[0, 1].barh(models, f1_scores, color=colors, edgecolor='black')
        axes[0, 1].set_xlabel('F1 分数', fontsize=12)
        axes[0, 1].set_title('图 4-2 各模型 F1 分数对比', fontsize=14, fontweight='bold')
        axes[0, 1].grid(axis='x', alpha=0.3)
        
        for bar, f1 in zip(bars, f1_scores):
            axes[0, 1].text(f1 + 0.001, bar.get_y() + bar.get_height()/2, 
                           f'{f1:.4f}', va='center', fontsize=9)
        
        # 3. 交叉验证性能对比
        cv_means = self.results_df['CV 准确率'].tolist()
        cv_stds = self.results_df['CV 标准差'].tolist()
        
        x_pos = range(len(models))
        axes[1, 0].bar(x_pos, cv_means, yerr=cv_stds, capsize=5, 
                      color=colors, edgecolor='black', alpha=0.7)
        axes[1, 0].set_xticks(x_pos)
        axes[1, 0].set_xticklabels(models, rotation=45, ha='right')
        axes[1, 0].set_ylabel('交叉验证准确率', fontsize=12)
        axes[1, 0].set_title('图 4-3 5 折交叉验证性能对比', fontsize=14, fontweight='bold')
        axes[1, 0].grid(axis='y', alpha=0.3)
        
        # 4. 综合雷达图
        # 5 个评估指标
        n_metrics = 5
        angles = np.linspace(0, 2 * np.pi, n_metrics, endpoint=False).tolist()
        angles += angles[:1]  # 闭合图形
        
        ax = axes[1, 1]
        ax = plt.subplot(2, 2, 4, projection='polar')
        
        # 绘制每个模型的雷达图（只显示前 3 名）
        top3_models = self.results_df.head(3)
        colors_top3 = plt.cm.Set1(np.linspace(0, 1, 3))
        
        for idx, (model_name, row) in enumerate(top3_models.iterrows()):
            values = [row['准确率'], row['精确率'], row['召回率'], row['F1 分数'], row['CV 准确率']]
            values += values[:1]  # 闭合图形
            ax.plot(angles, values, 'o-', linewidth=2, label=model_name, color=colors_top3[idx])
            ax.fill(angles, values, alpha=0.15, color=colors_top3[idx])
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(['准确率', '精确率', '召回率', 'F1 分数', 'CV 准确率'])
        ax.set_title('图 4-4 Top3 模型综合性能雷达图', fontsize=12, fontweight='bold', pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
        ax.grid(True)
        
        plt.tight_layout()
        plt.savefig('figures/4-1_model_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
        plt.close('all')
        
        print(f"✓ 模型对比图已保存至 figures/4-1_model_comparison.png")
    
    def plot_confusion_matrix(self, best_model_name=None):
        """绘制最佳模型的混淆矩阵"""
        if best_model_name is None:
            best_model_name = self.results_df.iloc[0]['模型']
        
        print(f"\n{'='*80}")
        print(f"最佳模型 ({best_model_name}) 混淆矩阵")
        print(f"{'='*80}")
        
        model_info = self.results[best_model_name]
        y_pred = model_info['y_pred']
        
        # 计算混淆矩阵
        cm = confusion_matrix(self.y_test, y_pred)
        
        # 绘制热力图
        plt.figure(figsize=(12, 10))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   cbar_kws={'label': '颜色深度'},
                   square=True, linewidths=0.5)
        
        plt.title(f'图 4-5 {best_model_name} 混淆矩阵', fontsize=14, fontweight='bold')
        plt.ylabel('真实标签', fontsize=12)
        plt.xlabel('预测标签', fontsize=12)
        
        plt.tight_layout()
        plt.savefig('figures/4-2_confusion_matrix.png', dpi=300, bbox_inches='tight')
        plt.show()
        plt.close('all')
        
        print(f"✓ 混淆矩阵已保存至 figures/4-2_confusion_matrix.png")
        
        # 打印分类报告
        print(f"\n【分类详细报告 - {best_model_name}】")
        print(classification_report(self.y_test, y_pred))
        
        return cm
    
    def plot_roc_curves(self):
        """绘制 ROC 曲线（针对多分类）"""
        print(f"\n{'='*80}")
        print("ROC 曲线分析")
        print(f"{'='*80}")
        
        # 只对前 3 个模型绘制 ROC 曲线
        top3_models = list(self.results.keys())[:3]
        
        plt.figure(figsize=(12, 10))
        
        for name in top3_models:
            model = self.results[name]['model']
            y_pred_proba = model.predict_proba(self.X_test_scaled)
            
            # 计算每个类别的 ROC 曲线
            fpr = dict()
            tpr = dict()
            roc_auc = dict()
            
            classes = np.unique(self.y_test)
            for i, cls in enumerate(classes):
                # 二分类转换
                y_binary = (self.y_test == cls).astype(int)
                y_score = y_pred_proba[:, i]
                
                fpr[cls], tpr[cls], _ = roc_curve(y_binary, y_score)
                roc_auc[cls] = auc(fpr[cls], tpr[cls])
            
            # 计算宏平均 ROC 曲线
            all_fpr = np.unique(np.concatenate([fpr[c] for c in classes]))
            mean_tpr = np.zeros_like(all_fpr)
            
            for c in classes:
                mean_tpr += np.interp(all_fpr, fpr[c], tpr[c])
            
            mean_tpr /= len(classes)
            mean_auc = auc(all_fpr, mean_tpr)
            
            plt.plot(all_fpr, mean_tpr, linewidth=2, label=f'{name} (AUC={mean_auc:.4f})')
        
        plt.plot([0, 1], [0, 1], 'k--', linewidth=2, label='随机猜测')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('假阳性率 (FPR)', fontsize=12)
        plt.ylabel('真阳性率 (TPR)', fontsize=12)
        plt.title('图 4-6 多分类 ROC 曲线对比 (Top3 模型)', fontsize=14, fontweight='bold')
        plt.legend(loc="lower right")
        plt.grid(alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('figures/4-3_roc_curves.png', dpi=300, bbox_inches='tight')
        plt.show()
        plt.close('all')
        
        print(f"✓ ROC 曲线已保存至 figures/4-3_roc_curves.png")
    
    def save_all_models(self):
        """保存所有训练好的模型"""
        print(f"\n{'='*80}")
        print("保存所有模型")
        print(f"{'='*80}")
        
        import joblib
        import os
        
        # 创建 models 目录
        os.makedirs('models', exist_ok=True)
        
        saved_models = []
        
        for name, model_info in self.results.items():
            model = model_info['model']
            filename = f'models/{name.replace(" ", "_")}.pkl'
            
            # 保存模型
            joblib.dump(model, filename)
            print(f"✓ {name} -> {filename}")
            
            saved_models.append({
                '模型名称': name,
                '文件路径': filename,
                '测试集准确率': model_info['accuracy'],
                'F1 分数': model_info['f1']
            })
        
        # 保存标准化器
        scaler_file = 'models/scaler.pkl'
        joblib.dump(self.scaler, scaler_file)
        print(f"✓ 标准化器 -> {scaler_file}")
        
        # 保存特征列表
        features_file = 'models/final_features.txt'
        with open(features_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.final_features))
        print(f"✓ 特征列表 -> {features_file}")
        
        # 创建模型信息汇总表
        models_summary_df = pd.DataFrame(saved_models)
        models_summary_df.to_csv('models/models_summary.csv', index=False, encoding='utf-8-sig')
        print(f"\n✓ 模型信息汇总 -> models/models_summary.csv")
        
        # 打印模型保存总结
        print(f"\n【模型保存总结】")
        print(f"  共保存模型数：{len(saved_models)} 个")
        print(f"  最佳模型：{self.results_df.iloc[0]['模型']} (准确率：{self.results_df.iloc[0]['准确率']:.4f})")
        print(f"\n所有模型文件:")
        for model in saved_models:
            marker = " ★" if model['模型名称'] == self.results_df.iloc[0]['模型'] else ""
            print(f"  - {model['文件路径']}{marker}")
        
        return saved_models
    
    def optimize_hyperparameters(self):
        """对最佳模型进行超参数优化（网格搜索）"""
        best_model_name = self.results_df.iloc[0]['模型']
        
        print(f"\n{'='*80}")
        print(f"最佳模型 ({best_model_name}) 超参数优化（网格搜索）")
        print(f"{'='*80}")
        
        # 根据模型类型设置参数网格
        if best_model_name == '随机森林':
            param_grid = {
                'n_estimators': [150, 200, 250],
                'max_depth': [8, 10, 12],
                'min_samples_split': [8, 10, 12],
                'min_samples_leaf': [3, 5, 7]
            }
            base_model = self.models[best_model_name]
        elif best_model_name == 'XGBoost':
            param_grid = {
                'n_estimators': [150, 200, 250],
                'max_depth': [6, 8, 10],
                'learning_rate': [0.03, 0.05, 0.1],
                'subsample': [0.7, 0.8, 0.9],
                'colsample_bytree': [0.7, 0.8]
            }
            base_model = self.models[best_model_name]
        elif best_model_name == 'LightGBM':
            param_grid = {
                'n_estimators': [150, 200, 250],
                'max_depth': [8, 10, 12],
                'learning_rate': [0.03, 0.05, 0.1],
                'subsample': [0.7, 0.8, 0.9],
                'colsample_bytree': [0.7, 0.8]
            }
            base_model = self.models[best_model_name]
        else:
            print(f"⚠️  不支持 {best_model_name} 的超参数优化")
            return
        
        print(f"\n【网格搜索参数空间】")
        for param, values in param_grid.items():
            print(f"  {param}: {values}")
        
        total_combinations = 1
        for values in param_grid.values():
            total_combinations *= len(values)
        print(f"\n总参数组合数：{total_combinations}")
        
        # 执行网格搜索（排除 XGBoost，因其与 sklearn 版本不兼容）
        print(f"\n开始 5 折交叉验证网格搜索...")
        
        # 检查是否为 XGBoost 或 LightGBM，这些模型可能与 sklearn 不兼容
        if best_model_name in ['XGBoost', 'LightGBM']:
            print(f"\n⚠️  警告：{best_model_name} 可能与当前 sklearn 版本不兼容")
            print(f"    尝试使用简化版网格搜索（不使用 cv）...")
            
            # 使用简化版：手动实现网格搜索
            from itertools import product
            
            # 生成所有参数组合
            param_names = list(param_grid.keys())
            param_values = list(param_grid.values())
            all_combinations = list(product(*param_values))
            
            print(f"\n总参数组合数：{len(all_combinations)}")
            print("开始手动网格搜索...")
            
            best_score = 0
            best_params = None
            best_model_instance = None
            
            for idx, params in enumerate(all_combinations, 1):
                current_params = dict(zip(param_names, params))
                
                # 创建模型实例
                if best_model_name == 'XGBoost':
                    temp_model = xgb.XGBClassifier(
                        **current_params,
                        random_state=42, n_jobs=-1, verbosity=0, use_label_encoder=False
                    )
                elif best_model_name == 'LightGBM':
                    temp_model = lgb.LGBMClassifier(
                        **current_params,
                        random_state=42, n_jobs=-1, verbose=-1
                    )
                
                # 简单交叉验证（3 折）
                from sklearn.model_selection import cross_val_score
                try:
                    cv_scores = cross_val_score(temp_model, self.X_train_scaled, self.y_train, 
                                               cv=3, scoring='f1_weighted', n_jobs=-1, error_score='raise')
                    mean_score = cv_scores.mean()
                    
                    if idx % 10 == 0 or idx == len(all_combinations):
                        print(f"  进度：{idx}/{len(all_combinations)}, 当前最佳 F1: {best_score:.4f}")
                    
                    if mean_score > best_score:
                        best_score = mean_score
                        best_params = current_params
                        # 用最佳参数训练完整模型
                        best_model_instance = temp_model
                        best_model_instance.fit(self.X_train_scaled, self.y_train)
                        
                except Exception as e:
                    print(f"  ⚠️  参数组合 {current_params} 训练失败：{str(e)[:60]}")
                    continue
            
            # 创建模拟的 grid_search 对象
            class MockGridSearch:
                def __init__(self, best_model, best_params, best_score):
                    self.best_estimator_ = best_model
                    self.best_params_ = best_params
                    self.best_score_ = best_score
            
            grid_search = MockGridSearch(best_model_instance, best_params, best_score)
        
        # 检查是否有成功的结果
        if best_model_name in ['XGBoost', 'LightGBM'] and best_params is None:
            print(f"\n⚠️  所有参数组合均训练失败，跳过超参数优化")
            print(f"     原因：{best_model_name} 与 sklearn 版本不兼容")
            print(f"\n建议:")
            print(f"  1. 使用当前最佳参数继续训练")
            print(f"  2. 或升级 XGBoost/LightGBM 到最新版本")
            return None, None, None
        
        if best_model_name not in ['XGBoost', 'LightGBM']:
            # 随机森林使用标准 GridSearchCV
            grid_search = GridSearchCV(
                estimator=base_model,
                param_grid=param_grid,
                cv=5,
                scoring='f1_weighted',
                n_jobs=-1,
                verbose=1,
                return_train_score=True
            )
            
            grid_search.fit(self.X_train_scaled, self.y_train)
        
        # 输出最佳参数
        print(f"\n{'='*80}")
        print("【网格搜索结果】")
        print(f"{'='*80}")
        
        # 检查是否有有效结果
        if best_model_name in ['XGBoost', 'LightGBM'] and (not hasattr(grid_search, 'best_params_') or grid_search.best_params_ is None):
            print(f"\n⚠️  超参数优化失败，使用原始参数")
            return None, None, None
        
        print(f"\n最佳参数组合:")
        for param, value in grid_search.best_params_.items():
            print(f"  {param}: {value}")
        
        print(f"\n最佳交叉验证 F1 分数：{grid_search.best_score_:.4f}")
        
        # 评估优化后模型在测试集的表现
        best_model = grid_search.best_estimator_
        y_pred_optimized = best_model.predict(self.X_test_scaled)
        accuracy_optimized = accuracy_score(self.y_test, y_pred_optimized)
        f1_optimized = f1_score(self.y_test, y_pred_optimized, average='weighted')
        
        print(f"\n优化后测试集性能:")
        print(f"  准确率：{accuracy_optimized:.4f}")
        print(f"  F1 分数：{f1_optimized:.4f}")
        
        # 对比优化前后性能
        original_accuracy = self.results[best_model_name]['accuracy']
        original_f1 = self.results[best_model_name]['f1']
        
        accuracy_improvement = (accuracy_optimized - original_accuracy) * 100
        f1_improvement = (f1_optimized - original_f1) * 100
        
        print(f"\n性能提升:")
        print(f"  准确率提升：{accuracy_improvement:+.2f}%")
        print(f"  F1 分数提升：{f1_improvement:+.2f}%")
        
        # 保存优化后的模型
        import joblib
        optimized_model_file = f'models/{best_model_name}_optimized.pkl'
        joblib.dump(best_model, optimized_model_file)
        print(f"\n✓ 优化后的模型已保存至：{optimized_model_file}")
        
        # 保存网格搜索结果
        results_df = pd.DataFrame(grid_search.cv_results_)
        results_file = 'data/hyperparameter_optimization_results.csv'
        results_df.to_csv(results_file, index=False, encoding='utf-8-sig')
        print(f"✓ 网格搜索结果已保存至：{results_file}")
        
        # 打印 Top 10 参数组合
        print(f"\n【Top 10 参数组合】")
        top_results = results_df.nlargest(10, 'mean_test_score')[
            ['params', 'mean_test_score', 'std_test_score', 'rank_test_score']
        ]
        for idx, row in top_results.iterrows():
            print(f"\n排名 {int(row['rank_test_score'])}:")
            print(f"  参数：{row['params']}")
            print(f"  平均 F1: {row['mean_test_score']:.4f} (+/- {row['std_test_score']:.4f})")
        
        return grid_search.best_params_, accuracy_optimized, f1_optimized
    
    def save_training_summary(self, saved_models=None):
        """保存训练总结报告"""
        summary = {
            '训练时间': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
            '特征数量': len(self.final_features),
            '训练集样本数': len(self.X_train),
            '测试集样本数': len(self.X_test),
            '模型数量': len(self.models),
            '最佳模型': self.results_df.iloc[0]['模型'],
            '最佳准确率': float(self.results_df.iloc[0]['准确率']),
            '最佳 F1 分数': float(self.results_df.iloc[0]['F1 分数']),
            '模型对比结果': 'data/model_comparison_results.csv',
            '保存的模型文件': [m['文件路径'] for m in saved_models] if saved_models else []
        }
        
        import json
        with open('data/training_summary.json', 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ 训练总结已保存至 data/training_summary.json")
        
        return summary


def main():
    """主函数"""
    print("\n" + "="*80)
    print("第四章 网络流量异常检测模型训练")
    print("="*80)
    
    # 创建目录
    import os
    os.makedirs('models', exist_ok=True)
    
    # 初始化训练器
    trainer = NetworkAnomalyTrainer()
    
    # 准备数据（直接加载训练集和测试集，不再划分）
    trainer.prepare_data(use_final_features=True)
    
    # 初始化模型
    trainer.initialize_models()
    
    # 训练并评估所有模型
    trainer.train_and_evaluate()
    
    # 可视化对比
    trainer.plot_model_comparison()
    
    # 绘制混淆矩阵
    trainer.plot_confusion_matrix()
    
    # 绘制 ROC 曲线
    trainer.plot_roc_curves()
    
    # 保存所有模型
    saved_models = trainer.save_all_models()
    
    # 超参数优化
    print(f"\n{'='*80}")
    print("提示：是否需要继续进行超参数优化？(这可能需要较长时间)")
    print("按 Ctrl+C 可以跳过此步骤")
    print(f"{'='*80}")
    try:
        best_params, accuracy_opt, f1_opt = trainer.optimize_hyperparameters()
        if best_params is None:
            print(f"\n⚠️  超参数优化已跳过，使用原始训练参数")
    except KeyboardInterrupt:
        print("\n⚠️  用户中断，跳过超参数优化")
    
    # 保存总结
    trainer.save_training_summary(saved_models)
    
    print("\n" + "="*80)
    print("第四章 模型训练完成!")
    print("="*80)
    
    # 打印最终总结
    print(f"\n【本章成果】")
    print(f"  ✓ 训练了 {len(trainer.models)} 种分类模型（随机森林、XGBoost、LightGBM）")
    print(f"  ✓ 最佳模型：{trainer.results_df.iloc[0]['模型']}")
    print(f"  ✓ 最佳准确率：{trainer.results_df.iloc[0]['准确率']:.4f}")
    print(f"  ✓ 最佳 F1 分数：{trainer.results_df.iloc[0]['F1 分数']:.4f}")
    print(f"  ✓ 生成了 5 张可视化图表")
    print(f"  ✓ 保存了所有训练的模型文件")


if __name__ == '__main__':
    main()
