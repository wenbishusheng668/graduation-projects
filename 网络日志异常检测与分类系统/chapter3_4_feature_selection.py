"""
3.4 特征选择与优化
3.5 特征有效性可视化验证
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端，避免 tkinter 错误
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.feature_selection import mutual_info_classif, SelectKBest
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class FeatureSelector:
    """特征选择器"""
    
    def __init__(self):
        self.data = None
        self.selected_features = []
        self.feature_importance = {}
        
    def load_data(self, filepath):
        """加载数据"""
        print(f"加载数据 ...")
        self.data = pd.read_csv(filepath, encoding='utf-8')
        print(f"数据形状 : {self.data.shape}")
        return self.data
    
    def remove_redundant_features(self, threshold=0.85):
        """基于相关系数剔除冗余特征"""
        print("\n" + "="*80)
        print("3.4.1 基于相关系数的冗余特征剔除")
        print("="*80)
        
        # 分离特征和标签
        feature_cols = [col for col in self.data.columns if col not in ['Label', 'Label_Encoded']]
        X = self.data[feature_cols]
        
        print(f"\n原始特征数量 : {len(feature_cols)}")
        
        # 计算相关系数矩阵
        corr_matrix = X.corr(method='pearson')
        
        # 找出高度相关的特征对
        redundant_features = set()
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                if abs(corr_matrix.iloc[i, j]) > threshold:
                    # 保留方差较大的那个
                    var_i = X[corr_matrix.columns[i]].var()
                    var_j = X[corr_matrix.columns[j]].var()
                    if var_i < var_j:
                        redundant_features.add(corr_matrix.columns[i])
                    else:
                        redundant_features.add(corr_matrix.columns[j])
        
        print(f"  高度相关阈值 : {threshold}")
        print(f"  识别出的冗余特征数 : {len(redundant_features)}")
        
        if redundant_features:
            print(f"\n冗余特征列表 (Top 10):")
            for feat in list(redundant_features)[:10]:
                print(f"    - {feat}")
            
            # 保存冗余特征列表到 CSV，用于论文表格
            redundant_features_list = sorted(list(redundant_features))
            redundant_df = pd.DataFrame({
                '序号': range(1, len(redundant_features_list) + 1),
                '被剔除的冗余特征': redundant_features_list
            })
            redundant_df.to_csv('data/redundant_features_removed.csv', index=False, encoding='utf-8-sig')
            print(f"\n✓ 冗余特征列表已保存至 data/redundant_features_removed.csv")
        
        # 保留的特征
        kept_features = [f for f in feature_cols if f not in redundant_features]
        print(f"\n保留的特征数量 : {len(kept_features)}")
        print(f"  冗余剔除比例 : {len(redundant_features)/len(feature_cols)*100:.2f}%")
        
        # 绘制对比图
        self.plot_feature_reduction(len(feature_cols), len(kept_features), 
                                   '冗余特征剔除', 'figures/3-10_feature_reduction_corr.png')
        
        self.selected_features = kept_features
        
        return kept_features, list(redundant_features)
    
    def evaluate_feature_importance(self, k=20):
        """基于互信息的特征重要性评估"""
        print("\n" + "="*80)
        print("3.4.2 基于互信息的特征重要性评估")
        print("="*80)
        
        if not self.selected_features:
            print("⚠️  请先执行冗余特征剔除")
            return
        
        # 使用选定的特征
        X = self.data[self.selected_features]
        y = self.data['Label_Encoded'] if 'Label_Encoded' in self.data.columns else self.data['Label']
        
        print(f"\n参与评估的特征数量 : {len(self.selected_features)}")
        
        # 计算互信息
        print(f"正在计算互信息 ...")
        mi_scores = mutual_info_classif(X, y, random_state=42)
        
        # 创建特征重要性 DataFrame
        importance_df = pd.DataFrame({
            '特征名': self.selected_features,
            '互信息得分': mi_scores
        }).sort_values('互信息得分', ascending=False)
        
        print(f"\n【Top 20 重要特征排名】")
        print(importance_df.head(k).to_string(index=False))
        
        # 保存结果
        importance_df.to_csv('data/feature_importance_mutual_info.csv', 
                           index=False, encoding='utf-8-sig')
        print(f"\n✓ 特征重要性评估已保存")
        
        # 可视化
        self.plot_feature_importance(importance_df, k)
        
        # 使用随机森林验证（传入互信息重要性数据）
        self.validate_with_random_forest(X, y, importance_df)
        
        return importance_df
    
    def plot_feature_importance(self, importance_df, top_k=20):
        """绘制特征重要性图"""
        plt.figure(figsize=(12, 10))
        
        top_features = importance_df.head(top_k)
        
        colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(top_features)))
        bars = plt.barh(range(len(top_features)), top_features['互信息得分'], color=colors)
        
        plt.yticks(range(len(top_features)), top_features['特征名'], fontsize=10)
        plt.xlabel('互信息得分', fontsize=12)
        plt.title(f'图 3-10 Top {top_k} 重要特征排名 (基于互信息)',
                 fontsize=14, fontweight='bold')
        plt.gca().invert_yaxis()
        
        # 添加数值标签
        for i, (score, bar) in enumerate(zip(top_features['互信息得分'], bars)):
            plt.text(score + 0.001, i, f'{score:.4f}', va='center', fontsize=9)
        
        plt.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        plt.savefig('figures/3-11_feature_importance_mi.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✓ 特征重要性图已保存至 figures/3-11_feature_importance_mi.png")
    
    def validate_with_random_forest(self, X, y, mi_importance_df=None):
        """使用随机森林验证特征重要性"""
        print(f"\n【随机森林验证】")
        
        rf = RandomForestClassifier(n_estimators=50, max_depth=10, random_state=42, n_jobs=-1)
        rf.fit(X, y)
        
        rf_importance = pd.DataFrame({
            '特征名': X.columns,
            'RF 重要性': rf.feature_importances_
        }).sort_values('RF 重要性', ascending=False)
        
        print(f"随机森林 Top 10 重要特征:")
        print(rf_importance.head(10).to_string(index=False))
        
        # 保存
        rf_importance.to_csv('data/feature_importance_rf.csv', index=False, encoding='utf-8-sig')
        print(f"✓ 随机森林特征重要性已保存")
        
        # 对比分析（如果提供了互信息重要性数据）
        if mi_importance_df is not None:
            self.compare_importance_methods(mi_importance_df, rf_importance)
        
        return rf_importance
    
    def compare_importance_methods(self, mi_df, rf_df):
        """对比两种方法的结果"""
        # 取两种方法的前 20
        mi_top20 = set(mi_df.head(20)['特征名'])
        rf_top20 = set(rf_df.head(20)['特征名'])
        
        overlap = mi_top20.intersection(rf_top20)
        
        print(f"\n【方法对比】")
        print(f"  互信息 Top 20 与随机森林 Top 20 重叠数 : {len(overlap)}")
        print(f"  重叠比例 : {len(overlap)/20*100:.1f}%")
        
        if len(overlap) > 0:
            print(f"\n共识重要特征 (Top 5):")
            for feat in list(overlap)[:5]:
                print(f"    - {feat}")
    
    def determine_final_features(self, mi_df, threshold_percentile=70):
        """确定最终特征子集"""
        print("\n" + "="*80)
        print("3.4.3 最终特征子集确定")
        print("="*80)
        
        # 选择互信息得分在前 percentile 的特征
        threshold_score = mi_df['互信息得分'].quantile(threshold_percentile/100)
        final_features = mi_df[mi_df['互信息得分'] >= threshold_score]['特征名'].tolist()
        
        print(f"\n【最终特征子集】")
        print(f"  百分位阈值 : {threshold_percentile}%")
        print(f"  阈值得分 : {threshold_score:.6f}")
        print(f"  入选特征数量 : {len(final_features)}")
        print(f"  特征筛选比例 : {len(final_features)/len(self.selected_features)*100:.2f}%")
        
        print(f"\n最终特征列表:")
        for i, feat in enumerate(final_features, 1):
            score = mi_df[mi_df['特征名'] == feat]['互信息得分'].values[0]
            print(f"  {i:2d}. {feat:30s} ({score:.4f})")
        
        # 保存最终特征列表
        final_df = pd.DataFrame({
            '特征名': final_features,
            '互信息得分': [mi_df[mi_df['特征名'] == f]['互信息得分'].values[0] for f in final_features],
            '排名': range(1, len(final_features) + 1)
        })
        final_df.to_csv('data/final_features.csv', index=False, encoding='utf-8-sig')
        print(f"\n✓ 最终特征列表已保存")
        
        # 绘制最终特征数量对比
        original_count = len([c for c in self.data.columns if c not in ['Label', 'Label_Encoded']])
        after_corr = len(self.selected_features)
        final_count = len(final_features)
        
        self.plot_final_feature_counts(original_count, after_corr, final_count)
        
        self.selected_features = final_features
        
        return final_features
    
    def plot_feature_reduction(self, before, after, method, filename):
        """绘制特征减少对比图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        bars = ax.bar(['剔除前', '剔除后'], [before, after],
                     color=['steelblue', 'lightcoral'], edgecolor='black')
        
        ax.set_ylabel('特征数量', fontsize=12)
        ax.set_title(f'{method} - 特征数量变化', fontsize=14, fontweight='bold')
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom', fontsize=12, fontweight='bold')
        
        # 添加减少比例
        reduction = (before - after) / before * 100
        ax.annotate(f'减少 {reduction:.1f}%', xy=(0.5, 0.7), xycoords='axes fraction',
                   ha='center', fontsize=11, style='italic',
                   bbox=dict(boxstyle="round,pad=0.3", facecolor='yellow', alpha=0.5))
        
        plt.tight_layout()
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✓ 特征数量对比图已保存至 {filename}")
    
    def plot_final_feature_counts(self, original, after_corr, final):
        """绘制最终特征数量对比（柱状图/饼图）"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # 左图：柱状图
        steps = ['原始特征', '去冗余后', '最终子集']
        counts = [original, after_corr, final]
        
        colors = ['#3498db', '#e74c3c', '#2ecc71']
        bars = axes[0].bar(steps, counts, color=colors, edgecolor='black', linewidth=2)
        
        axes[0].set_ylabel('特征数量', fontsize=12)
        axes[0].set_title('图 3-12 特征优化过程对比', fontsize=14, fontweight='bold')
        axes[0].grid(axis='y', alpha=0.3)
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            axes[0].text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}', ha='center', va='bottom', 
                        fontsize=12, fontweight='bold')
        
        # 右图：饼图
        reductions = [original - after_corr, after_corr - final, final]
        labels = ['冗余剔除', '重要性筛选', '保留特征']
        
        wedges, texts, autotexts = axes[1].pie(reductions, labels=labels, 
                                               autopct='%1.1f%%', startangle=90,
                                               colors=['#e74c3c', '#f39c12', '#2ecc71'])
        
        axes[1].set_title('特征构成占比', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('figures/3-12_feature_optimization_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✓ 特征优化对比图已保存")
    
    def verify_feature_effectiveness(self, final_features):
        """验证特征有效性"""
        print("\n" + "="*80)
        print("特征有效性验证")
        print("="*80)
        
        X_selected = self.data[final_features]
        y = self.data['Label_Encoded'] if 'Label_Encoded' in self.data.columns else self.data['Label']
        
        # 使用交叉验证评估
        from sklearn.model_selection import cross_val_score
        
        rf = RandomForestClassifier(n_estimators=50, max_depth=15, random_state=42, n_jobs=-1)
        
        print(f"使用 5 折交叉验证评估 ...")
        scores = cross_val_score(rf, X_selected, y, cv=5, scoring='accuracy')
        
        print(f"\n【模型性能】")
        print(f"  平均准确率 : {scores.mean():.4f}")
        print(f"  标准差 : {scores.std():.4f}")
        print(f"  最高准确率 : {scores.max():.4f}")
        print(f"  最低准确率 : {scores.min():.4f}")
        
        return scores


def main():
    """主函数"""
    print("\n" + "="*80)
    print("3.4-3.5 节 特征选择与优化、特征有效性验证")
    print("="*80)
    
    # 创建 figures 目录
    import os
    os.makedirs('figures', exist_ok=True)
    
    # 初始化特征选择器
    selector = FeatureSelector()
    
    # 加载包含自定义特征的数据
    selector.load_data('data/data_with_custom_features.csv')
    
    # 3.4.1 基于相关系数的冗余特征剔除
    kept_features, redundant_features = selector.remove_redundant_features(threshold=0.85)
    
    # 3.4.2 基于互信息的特征重要性评估
    importance_df = selector.evaluate_feature_importance(k=20)
    
    # 3.4.3 最终特征子集确定
    final_features = selector.determine_final_features(importance_df, threshold_percentile=70)
    
    # 验证特征有效性
    effectiveness_scores = selector.verify_feature_effectiveness(final_features)
    
    # 生成总结报告
    summary_report = {
        'original_features': len([c for c in selector.data.columns if c not in ['Label', 'Label_Encoded']]),
        'after_correlation_filter': len(kept_features),
        'final_features': len(final_features),
        'reduction_rate': (1 - len(final_features) / len([c for c in selector.data.columns if c not in ['Label', 'Label_Encoded']])) * 100,
        'cv_accuracy_mean': float(effectiveness_scores.mean()),
        'cv_accuracy_std': float(effectiveness_scores.std())
    }
    
    import json
    with open('data/feature_selection_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary_report, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ 特征选择总结报告已保存 : data/feature_selection_summary.json")
    
    print("\n" + "="*80)
    print("3.4-3.5 节 特征选择与优化 完成!")
    print("="*80)


if __name__ == '__main__':
    main()
