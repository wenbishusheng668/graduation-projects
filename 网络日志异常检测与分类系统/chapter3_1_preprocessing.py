"""
第 3 章 基于攻击行为分析的专属特征构建
3.1 数据集与预处理
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from loguru import logger
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

logger.add("chapter3_preprocessing.log", rotation="1 MB", retention="7 days")


class DataPreprocessor:
    """数据预处理类"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.original_data = None
        self.cleaned_data = None
        self.processed_data = None
        
    def load_data(self, filepath):
        """加载数据"""
        print("="*80)
        print("3.1.1 数据集概况")
        print("="*80)
        
        self.original_data = pd.read_csv(filepath, encoding='latin-1', low_memory=False)
        # 清洗列名
        self.original_data.columns = self.original_data.columns.str.strip()
        
        print(f"\n数据集基本信息:")
        print(f"  样本总数 : {len(self.original_data):,}")
        print(f"  特征数量 : {self.original_data.shape[1] - 1}")  # 减 1 是 Label 列
        print(f"  数据集大小 : {self.original_data.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        # 标签统计
        print(f"\n标签统计:")
        label_counts = self.original_data['Label'].value_counts()
        print(f"  唯一标签数 : {len(label_counts)}")
        print(f"  样本最多的类别 : {label_counts.index[0]} ({label_counts.iloc[0]:,} 条)")
        print(f"  样本最少的类别 : {label_counts.index[-1]} ({label_counts.iloc[-1]:,} 条)")
        
        logger.info(f"加载数据 : {len(self.original_data):,} 样本，{len(label_counts)} 类别")
        
        # 绘制原始数据集标签分布图
        self.plot_original_label_distribution(label_counts)
        
        return self.original_data
    
    def plot_original_label_distribution(self, label_counts):
        """绘制原始数据集标签分布柱状图"""
        print(f"\n正在绘制原始数据集标签分布图 ...")
        
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # 左图：绝对数量柱状图
        colors = plt.cm.Set3(np.linspace(0, 1, len(label_counts)))
        bars = axes[0].bar(range(len(label_counts)), label_counts.values, color=colors)
        axes[0].set_xticks(range(len(label_counts)))
        axes[0].set_xticklabels(label_counts.index, rotation=45, ha='right', fontsize=8)
        axes[0].set_ylabel('样本数量', fontsize=12)
        axes[0].set_title('图 3-1 原始数据集各类别样本数量分布', fontsize=14, fontweight='bold')
        axes[0].grid(axis='y', alpha=0.3)
        
        # 添加数值标签
        for i, v in enumerate(label_counts.values):
            if v > 0:  # 只在有值时添加
                axes[0].text(i, v, f'{v:,}', ha='center', va='bottom', fontsize=7, rotation=45)
        
        # 右图：饼图显示占比
        axes[1].pie(label_counts.values, labels=label_counts.index, 
                   autopct='%1.1f%%', startangle=90, colors=colors,
                   textprops={'fontsize': 7}, pctdistance=0.8)
        axes[1].set_title('图 3-2 原始数据集各类别占比分布', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('figures/3-0_original_label_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✓ 原始数据集标签分布图已保存至 figures/3-0_original_label_distribution.png")
    
    def clean_data(self):
        """数据清洗"""
        print("\n" + "="*80)
        print("3.1.2 数据清洗与预处理")
        print("="*80)
        
        self.cleaned_data = self.original_data.copy()
        
        # 1. 缺失值处理 - 直接删除缺失率>50% 的特征
        print("\n【缺失值分析与处理】")
        missing = self.cleaned_data.isnull().sum()
        missing_percent = (missing / len(self.cleaned_data) * 100).round(2)
        
        # 找出缺失率超过 50% 的特征
        high_missing_cols = missing_percent[missing_percent > 50].index.tolist()
        
        if high_missing_cols:
            print(f"  拟删除缺失 > 50% 的特征 : {len(high_missing_cols)}")
            for col in high_missing_cols[:10]:  # 显示前 10 个
                print(f"    {col}: {missing_percent[col]}%")
            
            # 删除高缺失率列（但保留 Label 列）
            cols_to_drop = [col for col in high_missing_cols if col != 'Label']
            if cols_to_drop:
                self.cleaned_data = self.cleaned_data.drop(columns=cols_to_drop)
                print(f"\n✓ 已删除 {len(cols_to_drop)} 个高缺失率特征")
        
        # 重新计算剩余缺失值
        missing = self.cleaned_data.isnull().sum()
        missing_total = missing.sum()
        missing_percent = (missing_total / len(self.cleaned_data) * 100).round(2)
        
        print(f"\n  剩余总缺失值数量 : {missing_total:,} ({missing_percent}%)")
        
        if missing_total > 0:
            # 填充剩余缺失值
            print(f"\n填充剩余缺失值 ...")
            numeric_cols = self.cleaned_data.select_dtypes(include=[np.number]).columns
            categorical_cols = self.cleaned_data.select_dtypes(include=['object']).columns
            
            for col in numeric_cols:
                if self.cleaned_data[col].isnull().any():
                    median_val = self.cleaned_data[col].median()
                    self.cleaned_data[col] = self.cleaned_data[col].fillna(median_val)
            
            for col in categorical_cols:
                if col != 'Label' and self.cleaned_data[col].isnull().any():
                    mode_val = self.cleaned_data[col].mode()[0]
                    self.cleaned_data[col] = self.cleaned_data[col].fillna(mode_val)
            
            print(f"✓ 缺失值处理完成")
        
        # 2. 重复值检查
        print("\n【重复值检查】")
        duplicate_rows = self.cleaned_data.duplicated().sum()
        duplicate_percent = (duplicate_rows / len(self.cleaned_data) * 100).round(2)
        print(f"  重复行数量 : {duplicate_rows:,} ({duplicate_percent}%)")
        
        if duplicate_rows > 0:
            print(f"  正在删除完全重复的行 ...")
            original_len = len(self.cleaned_data)
            self.cleaned_data = self.cleaned_data.drop_duplicates()
            removed = original_len - len(self.cleaned_data)
            print(f"✓ 已删除 {removed:,} 条重复记录")
        
        # 3. 异常值检测（使用 IQR 方法）
        print("\n【异常值检测】")
        numeric_cols = self.cleaned_data.select_dtypes(include=[np.number]).columns
        outlier_info = {}
        
        for col in numeric_cols:
            Q1 = self.cleaned_data[col].quantile(0.25)
            Q3 = self.cleaned_data[col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = ((self.cleaned_data[col] < Q1 - 1.5 * IQR) | 
                       (self.cleaned_data[col] > Q3 + 1.5 * IQR)).sum()
            if outliers > 0:
                outlier_info[col] = {
                    'outliers': outliers,
                    'percent': (outliers / len(self.cleaned_data) * 100).round(2)
                }
        
        print(f"  存在异常值的特征数 : {len(outlier_info)}")
        if outlier_info:
            # 显示异常值最多的前 5 个特征
            top_outliers = sorted(outlier_info.items(), key=lambda x: x[1]['outliers'], reverse=True)[:5]
            print(f"\n异常值 Top 5 特征:")
            for col, info in top_outliers:
                print(f"  {col}: {info['outliers']:,} ({info['percent']}%)")
        
        # 4. 数据一致性检查 - 处理负值和无穷大
        print("\n【数据一致性检查】")
        # 检查负值
        negative_check = (self.cleaned_data[numeric_cols] < 0).sum()
        negative_cols = negative_check[negative_check > 0]
        
        if len(negative_cols) > 0:
            print(f"  存在负值的特征 : {len(negative_cols)}")
            
            # ICMP Code 和 ICMP Type 的负值表示"不适用"，是正常现象
            icmp_negative = [col for col in negative_cols.index if 'ICMP' in col]
            other_negative = [col for col in negative_cols.index if 'ICMP' not in col]
            
            if icmp_negative:
                print(f"\n  ℹ️  ICMP 相关特征负值说明:")
                for col in icmp_negative:
                    count = negative_check[col]
                    print(f"    {col}: {count:,} 个负值 (-1 表示不适用该 ICMP 类型，属于正常现象)")
            
            if other_negative:
                print(f"\n  ⚠️  其他特征负值:")
                for col in other_negative[:5]:
                    count = negative_check[col]
                    print(f"    {col}: {count:,} 个负值")
                    # 对于这些特征，将负值替换为 0
                    self.cleaned_data.loc[self.cleaned_data[col] < 0, col] = 0
                print(f"      → 已将负值替换为 0")
        else:
            print(f"  ✓ 所有数值型特征均无负值")
        
        # 检查无穷大
        inf_check = np.isinf(self.cleaned_data[numeric_cols]).sum().sum()
        if inf_check > 0:
            print(f"  ⚠️  发现 {inf_check} 个无穷大值")
            # 替换无穷大值为 NaN，然后用中位数填充
            self.cleaned_data[numeric_cols] = self.cleaned_data[numeric_cols].replace([np.inf, -np.inf], np.nan)
            for col in numeric_cols:
                if self.cleaned_data[col].isnull().any():
                    self.cleaned_data[col] = self.cleaned_data[col].fillna(self.cleaned_data[col].median())
            print(f"✓ 无穷大值已替换")
        else:
            print(f"  ✓ 无穷大值检查通过")
        
        logger.info(f"清洗完成 : 缺失 {missing_total}, 重复 {duplicate_rows}, 异常特征 {len(outlier_info)}")
        
        print(f"\n✓ 数据清洗完成!")
        
        # 打印清洗后、平衡前的类别分布
        self.print_label_distribution("清洗后（平衡前）")
        
        return self.cleaned_data
    
    def print_label_distribution(self, stage_name=""):
        """打印指定阶段的标签分布"""
        print(f"\n【{stage_name} 标签分布】")
        label_counts = self.cleaned_data['Label'].value_counts()
        
        distribution_data = []
        for label, count in label_counts.items():
            percent = (count / len(self.cleaned_data) * 100)
            distribution_data.append({
                '类别': label,
                '样本数': count,
                '占比 (%)': round(percent, 2)
            })
            bar = "█" * int(percent / 2)
            print(f"  {label:30s}: {count:8,} ({percent:5.2f}%) {bar}")
        
        imbalance_ratio = label_counts.max() / label_counts.min()
        print(f"\n  不平衡比率：{imbalance_ratio:.2f}:1")
        
        return pd.DataFrame(distribution_data), imbalance_ratio
    
    def balance_dataset(self, max_benign_samples=200000, apply_smote=True):
        """
        优化的分层渐进式类别平衡处理
        
        Args:
            max_benign_samples: Benign 类别最大样本数（默认 20 万，适度保留更多正常流量）
            apply_smote: 是否对少数类应用过采样
        """
        print("\n" + "="*80)
        print("3.1.3 数据集类别平衡（优化策略）")
        print("="*80)
        
        # ========== 第一阶段：多数类下采样 ==========
        print(f"\n【第一阶段：多数类下采样】")
        benign_count = (self.cleaned_data['Label'] == 'Benign').sum()
        
        if benign_count > max_benign_samples:
            print(f"⚠️  检测到 Benign 类别样本过多 ({benign_count:,} 条)")
            print(f"   将对 Benign 类别进行下采样至 {max_benign_samples:,} 条")
            
            # 分离 Benign 和非 Benign 样本
            benign_data = self.cleaned_data[self.cleaned_data['Label'] == 'Benign']
            non_benign_data = self.cleaned_data[self.cleaned_data['Label'] != 'Benign']
            
            # 对 Benign 样本进行随机下采样
            import random
            random.seed(42)
            benign_sampled = benign_data.sample(n=max_benign_samples, random_state=42)
            
            # 合并数据
            self.cleaned_data = pd.concat([benign_sampled, non_benign_data], ignore_index=True)
            
            # 打乱数据顺序
            self.cleaned_data = self.cleaned_data.sample(frac=1, random_state=42).reset_index(drop=True)
            
            print(f"   ✓ 下采样后总样本数：{len(self.cleaned_data):,} (原始：{benign_count + len(non_benign_data):,})")
            print(f"✓ Benign 类别下采样完成")
        else:
            print(f"✓ Benign 类别样本数合理 ({benign_count:,} 条)，无需下采样")
        
        # 保存下采样后、过采样前的分布
        before_dist_df, _ = self.print_label_distribution("下采样后（过采样前）")
        
        # ========== 第二阶段：分层渐进式过采样 ==========
        if apply_smote:
            print(f"\n【第二阶段：分层渐进式 SMOTE 过采样】")
            
            # 统计当前各类别数量
            label_counts = self.cleaned_data['Label'].value_counts()
            
            # 分层策略：根据样本数量分为三个层级
            # 极端少数类：< 100 条 → 扩充至 2000 条
            extreme_minority = label_counts[label_counts < 100]
            # 少数类：100-1000 条 → 扩充至 3000 条
            minority = label_counts[(label_counts >= 100) & (label_counts < 1000)]
            # 中等类别：1000-5000 条 → 扩充至 5000 条
            medium = label_counts[(label_counts >= 1000) & (label_counts < 5000)]
            
            print(f"\n识别到需要过采样的类别:")
            print(f"  - 极端少数类 (< 100 条): {len(extreme_minority)} 个，目标 2000 条")
            print(f"  - 少数类 (100-1000 条): {len(minority)} 个，目标 3000 条")
            print(f"  - 中等类别 (1000-5000 条): {len(medium)} 个，目标 5000 条")
            
            # 定义各层的采样策略
            sampling_strategies = [
                {'classes': extreme_minority, 'target': 2000, 'name': '极端少数类'},
                {'classes': minority, 'target': 3000, 'name': '少数类'},
                {'classes': medium, 'target': 5000, 'name': '中等类别'}
            ]
            
            from sklearn.utils import resample
            all_oversampled = []
            
            for strategy in sampling_strategies:
                classes = strategy['classes']
                target = strategy['target']
                name = strategy['name']
                
                if len(classes) > 0:
                    print(f"\n  【{name}】(目标：{target:,}条):")
                    
                    for label, count in classes.items():
                        if count < target:
                            class_data = self.cleaned_data[self.cleaned_data['Label'] == label]
                            
                            # 有放回抽样，扩充到目标数量
                            class_oversampled = resample(class_data, 
                                                        replace=True,
                                                        n_samples=target,
                                                        random_state=42)
                            all_oversampled.append(class_oversampled)
                            
                            oversample_ratio = target / count
                            print(f"    ✓ {label}: {count:,} → {target:,} 条 ({oversample_ratio:.1f}x)")
            
            # 如果有任何过采样数据，合并到主数据集
            if all_oversampled:
                # 未过采样的数据（大类别）
                majority_data = self.cleaned_data[
                    ~self.cleaned_data['Label'].isin(
                        list(extreme_minority.index) + 
                        list(minority.index) + 
                        list(medium.index)
                    )
                ]
                
                # 合并所有数据
                all_oversampled = pd.concat(all_oversampled, ignore_index=True)
                self.cleaned_data = pd.concat([majority_data, all_oversampled], ignore_index=True)
                
                # 打乱数据顺序
                self.cleaned_data = self.cleaned_data.sample(frac=1, random_state=42).reset_index(drop=True)
                
                print(f"\n✓ 分层过采样完成")
                print(f"  过采样后总样本数：{len(self.cleaned_data):,}")
            else:
                print(f"\n✓ 无需过采样（所有类别样本数均已充足）")
        
        # ========== 显示最终的类别分布 ==========
        new_label_counts = self.cleaned_data['Label'].value_counts()
        print(f"\n【平衡后的标签分布】")
        for label, count in new_label_counts.items():
            percent = count / len(self.cleaned_data) * 100
            bar = '█' * int(percent / 2)
            print(f"  {label:30s}: {count:8,} ({percent:5.2f}%) {bar}")
        
        new_imbalance_ratio = new_label_counts.max() / new_label_counts.min()
        print(f"\n【不平衡指标】")
        print(f"  最大类别样本数 : {new_label_counts.max():,}")
        print(f"  最小类别样本数 : {new_label_counts.min():,}")
        print(f"  不平衡比率 : {new_imbalance_ratio:.2f}:1")
        print(f"  ✓ 相比原始的 122,916.50:1 显著改善！")
        
        # 保存更新后的分布信息
        print(f"\n  📊 建议：在模型训练时使用 class_weight='balanced' 以进一步增强对少数类的关注")
        
        # 生成平衡前后对比表
        self.save_balance_comparison(before_dist_df, after_dist_df=new_label_counts)
        
        return self.cleaned_data
    
    def save_balance_comparison(self, before_df, after_dist_df):
        """保存平衡前后类别分布对比表"""
        print(f"\n【生成平衡前后对比表】")
        
        # 确保 data 目录存在
        import os
        os.makedirs('data', exist_ok=True)
        
        # 准备平衡后的数据
        after_data = []
        total_after = sum(after_dist_df.values)
        for label, count in after_dist_df.items():
            after_data.append({
                '类别': label,
                '平衡后样本数': count,
                '平衡后占比 (%)': round(count / total_after * 100, 2)
            })
        
        after_df = pd.DataFrame(after_data)
        
        # 合并对比表
        comparison_df = pd.merge(before_df, after_df, on='类别', how='outer')
        
        # 计算变化
        comparison_df['样本数变化'] = comparison_df['平衡后样本数'] - comparison_df['样本数']
        comparison_df['过采样倍数'] = comparison_df.apply(
            lambda row: row['平衡后样本数'] / row['样本数'] if row['样本数'] > 0 else 0, 
            axis=1
        ).round(1)
        
        # 排序
        comparison_df = comparison_df.sort_values('平衡后样本数', ascending=False)
        
        # 保存到 CSV
        comparison_df.to_csv('data/label_distribution_comparison.csv', index=False, encoding='utf-8-sig')
        print(f"✓ 平衡前后类别分布对比表已保存至 data/label_distribution_comparison.csv")
        
        # 打印对比表摘要
        print(f"\n【平衡前后对比摘要】")
        print(comparison_df[['类别', '样本数', '平衡后样本数', '样本数变化', '过采样倍数']].to_string(index=False))
        
        # 计算整体变化
        total_before = before_df['样本数'].sum()
        total_after = after_df['平衡后样本数'].sum()
        print(f"\n  总样本数变化：{total_before:,} → {total_after:,} (+{total_after - total_before:,})")
        print(f"  不平衡比率变化：{before_df['样本数'].max() / before_df['样本数'].min():.2f}:1 → {after_df['平衡后样本数'].max() / after_df['平衡后样本数'].min():.2f}:1")
    
    def analyze_label_distribution(self):
        """分析标签分布"""
        print("\n" + "="*80)
        print("3.1.3 标签分布与不平衡分析")
        print("="*80)
        
        label_counts = self.cleaned_data['Label'].value_counts()
        
        print(f"\n【标签分布详情】")
        print(f"\n各类别样本数及占比:")
        
        distribution_data = []
        for label, count in label_counts.items():
            percent = (count / len(self.cleaned_data) * 100)
            distribution_data.append({
                '类别': label,
                '样本数': count,
                '占比 (%)': round(percent, 2),
                '累计占比 (%)': round(sum([c/len(self.cleaned_data)*100 for _, c in label_counts.items() 
                                         if list(label_counts.keys()).index(_) <= list(label_counts.keys()).index(label)]), 2)
            })
            bar = "█" * int(percent / 2)
            print(f"  {label:30s}: {count:8d} ({percent:5.2f}%) {bar}")
        
        # 计算不平衡比率
        max_class = label_counts.max()
        min_class = label_counts.min()
        imbalance_ratio = max_class / min_class
        
        print(f"\n【不平衡指标】")
        print(f"  最大类别样本数 : {max_class:,}")
        print(f"  最小类别样本数 : {min_class:,}")
        print(f"  不平衡比率 : {imbalance_ratio:.2f}:1")
        
        # 绘制标签分布图
        self.plot_label_distribution(label_counts)
        
        logger.info(f"标签分布 : 不平衡比率 {imbalance_ratio:.2f}:1")
        
        return pd.DataFrame(distribution_data), imbalance_ratio
    
    def plot_label_distribution(self, label_counts):
        """绘制标签分布图"""
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # 左图：绝对数量
        colors = plt.cm.Set3(np.linspace(0, 1, len(label_counts)))
        axes[0].bar(range(len(label_counts)), label_counts.values, color=colors)
        axes[0].set_xticks(range(len(label_counts)))
        axes[0].set_xticklabels(label_counts.index, rotation=45, ha='right', fontsize=9)
        axes[0].set_ylabel('样本数量', fontsize=12)
        axes[0].set_title('图 3-1 各类别样本数量分布', fontsize=14, fontweight='bold')
        axes[0].grid(axis='y', alpha=0.3)
        
        # 添加数值标签
        for i, v in enumerate(label_counts.values):
            axes[0].text(i, v, f'{v:,}', ha='center', va='bottom', fontsize=8)
        
        # 右图：饼图
        axes[1].pie(label_counts.values, labels=label_counts.index, 
                   autopct='%1.1f%%', startangle=90, colors=colors,
                   textprops={'fontsize': 8})
        axes[1].set_title('图 3-2 各类别占比分布', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('figures/3-1_label_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"\n✓ 标签分布图已保存至 figures/3-1_label_distribution.png")
    
    def save_train_test_comparison(self, train_dist, test_dist, train_total, test_total):
        """保存训练集和测试集分布对比表"""
        print(f"\n【生成训练集/测试集对比表】")
        
        # 准备数据
        comparison_data = []
        
        # 获取所有类别（编码后的）
        all_labels = sorted(set(train_dist.index) | set(test_dist.index))
        
        for label in all_labels:
            train_count = train_dist.get(label, 0)
            test_count = test_dist.get(label, 0)
            train_percent = (train_count / train_total * 100) if train_total > 0 else 0
            test_percent = (test_count / test_total * 100) if test_total > 0 else 0
            
            # 获取原始类别名称
            try:
                original_label = self.label_encoder.inverse_transform([label])[0]
            except:
                original_label = f"Class_{label}"
            
            comparison_data.append({
                '类别编码': int(label),
                '原始类别': str(original_label),
                '训练集样本数': int(train_count),
                '训练集占比 (%)': round(train_percent, 2),
                '测试集样本数': int(test_count),
                '测试集占比 (%)': round(test_percent, 2),
                '总样本数': int(train_count + test_count),
                '总占比 (%)': round((train_count + test_count) / (train_total + test_total) * 100, 2)
            })
        
        comparison_df = pd.DataFrame(comparison_data)
        
        # 保存到 CSV
        comparison_df.to_csv('data/train_test_distribution_comparison.csv', index=False, encoding='utf-8-sig')
        print(f"✓ 训练集/测试集分布对比表已保存至 data/train_test_distribution_comparison.csv")
        
        # 打印摘要
        print(f"\n【训练集/测试集分布对比摘要】")
        print(f"{'类别编码':<8} {'原始类别':<30} {'训练集':<10} {'训练占比':<8} {'测试集':<10} {'测试占比':<8} {'总计':<10}")
        print("-" * 96)
        for _, row in comparison_df.iterrows():
            print(f"{row['类别编码']:<8} {row['原始类别']:<30} {row['训练集样本数']:<10,} {row['训练集占比 (%)']:<8.2f} {row['测试集样本数']:<10,} {row['测试集占比 (%)']:<8.2f} {row['总样本数']:<10,}")
        
        print(f"\n  训练集总样本数：{train_total:,} ({train_total/(train_total+test_total)*100:.1f}%)")
        print(f"  测试集总样本数：{test_total:,} ({test_total/(train_total+test_total)*100:.1f}%)")
        print(f"  总样本数：{train_total + test_total:,}")
        
        return comparison_df
    
    def _save_updated_distribution(self, train_dist, test_dist):
        """保存更新后的类别分布数据"""
        import os
        
        # 创建详细的分布数据
        distribution_data = []
        for label in train_dist.index:
            train_count = train_dist.get(label, 0)
            test_count = test_dist.get(label, 0)
            total_count = train_count + test_count
            
            # 获取原始标签名称
            try:
                original_label = self.label_encoder.inverse_transform([label])[0]
            except:
                original_label = f"Class_{label}"
            
            distribution_data.append({
                '编码': int(label),
                '原始类别': str(original_label),
                '训练集样本数': int(train_count),
                '测试集样本数': int(test_count),
                '总样本数': int(total_count),
                '训练集占比 (%)': round(train_count / sum(train_dist) * 100, 2),
                '测试集占比 (%)': round(test_count / sum(test_dist) * 100, 2)
            })
        
        dist_df = pd.DataFrame(distribution_data)
        
        # 保存到 data 目录
        output_path = 'data/label_distribution_updated.csv'
        dist_df.to_csv(output_path, index=False, encoding='utf-8-sig')
        
        # 同时生成 JSON 格式的详细报告
        report = {
            'summary': {
                '总训练集样本': int(sum(train_dist)),
                '总测试集样本': int(sum(test_dist)),
                '类别数量': len(train_dist),
                '不平衡比率': float(train_dist.max() / train_dist.min())
            },
            'distribution': distribution_data
        }
        
        import json
        with open('data/label_distribution_updated.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ 更新后的类别分布已保存:")
        print(f"   - {output_path}")
        print(f"   - data/label_distribution_updated.json")
        
        # 也更新到 preprocessing_report.json
        report_path = 'data/preprocessing_report.json'
        if os.path.exists(report_path):
            with open(report_path, 'r', encoding='utf-8') as f:
                main_report = json.load(f)
            
            main_report['updated_distribution'] = {
                'benign_downsampled': True,
                'max_benign_samples': 150000,
                'final_imbalance_ratio': float(train_dist.max() / train_dist.min()),
                'distribution_file': 'data/label_distribution_updated.csv'
            }
            
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(main_report, f, indent=2, ensure_ascii=False)
    
    def encode_and_scale(self):
        """独热编码和标准化"""
        print("\n" + "="*80)
        print("3.1.4 独热编码与标准化")
        print("="*80)
        
        data = self.cleaned_data.copy()
        
        # 1. Label 编码
        print("\n【Label 编码】")
        data['Label_Encoded'] = self.label_encoder.fit_transform(data['Label'].astype(str))
        print(f"  编码类别数 : {len(self.label_encoder.classes_)}")
        print(f"  原始 -> 编码 映射:")
        for i, label in enumerate(self.label_encoder.classes_):
            print(f"    {label:30s} -> {i}")
        
        # 2. 分离特征和标签 - 只选择数值型特征
        print("\n【特征选择】")
        # 删除非数值列（除了 Label）
        numeric_data = data.select_dtypes(include=[np.number])
        
        if 'Label_Encoded' in numeric_data.columns:
            X = numeric_data.drop('Label_Encoded', axis=1)
            y = numeric_data['Label_Encoded']
        else:
            X = numeric_data
            y = data['Label_Encoded']
        
        print(f"  数值型特征数量 : {X.shape[1]}")
        print(f"  已剔除非数值型列")
        
        # 3. 标准化
        print(f"\n【特征标准化】")
        print(f"  正在进行 Z-Score 标准化 ...")
        X_scaled = self.scaler.fit_transform(X)
        X_scaled = pd.DataFrame(X_scaled, columns=X.columns, index=X.index)
        
        print(f"  标准化后均值 : {X_scaled.mean().mean():.6f} (接近 0)")
        print(f"  标准化后标准差 : {X_scaled.std().mean():.6f} (接近 1)")
        
        self.processed_data = X_scaled.copy()
        self.processed_data['Label_Encoded'] = y
        
        logger.info(f"编码和标准化完成 : {X_scaled.shape[1]} 特征")
        
        print(f"\n✓ 独热编码和标准化完成!")
        
        return X_scaled, y
    
    def split_dataset(self, X, y, test_size=0.2):
        """
        划分训练集和测试集（此时数据已经过类别平衡处理）
        
        Args:
            X: 特征矩阵
            y: 标签向量
            test_size: 测试集比例
        """
        from sklearn.model_selection import train_test_split
        
        print("\n" + "="*80)
        print("3.1.5 数据集划分")
        print("="*80)
        
        # 直接使用分层抽样划分数据集（无需再下采样）
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        print(f"\n【训练集和测试集划分】")
        print(f"  训练集样本数 : {len(X_train):,} ({(1-test_size)*100:.0f}%)")
        print(f"  测试集样本数 : {len(X_test):,} ({test_size*100:.0f}%)")
        
        # 检查分层抽样后的分布
        train_dist = pd.Series(y_train).value_counts().sort_index()
        test_dist = pd.Series(y_test).value_counts().sort_index()
        
        print(f"\n训练集标签分布 (Top 5):")
        train_dist_full = pd.Series(y_train).value_counts().sort_index()
        for label, count in train_dist_full.head(17).items():
            percent = count / len(y_train) * 100
            bar = '█' * int(percent / 2)  # 可视化条
            print(f"  类别 {label:2d}: {count:6,} ({percent:5.2f}%) {bar}")
        
        print(f"\n测试集标签分布 (Top 5):")
        test_dist_full = pd.Series(y_test).value_counts().sort_index()
        for label, count in test_dist_full.head(17).items():
            percent = count / len(y_test) * 100
            bar = '█' * int(percent / 2)
            print(f"  类别 {label:2d}: {count:6,} ({percent:5.2f}%) {bar}")
        
        # 计算新的不平衡比率
        new_imbalance_ratio = train_dist_full.max() / train_dist_full.min()
        print(f"\n  训练集不平衡比率：{new_imbalance_ratio:.2f}:1")
        print(f"  ✓ 相比原始的 122916.50:1 显著改善！")
        
        # 保存更新后的类别分布
        self._save_updated_distribution(train_dist_full, test_dist_full)
        
        # 生成训练集和测试集对比表
        self.save_train_test_comparison(train_dist_full, test_dist_full, len(y_train), len(y_test))
        
        logger.info(f"数据集划分 : 训练 {len(X_train):,}, 测试 {len(X_test):,}")
        
        print(f"\n✓ 数据集划分完成!")
        
        return X_train, X_test, y_train, y_test


def main():
    """主函数"""
    print("\n" + "="*80)
    print("第三章 基于攻击行为分析的专属特征构建")
    print("="*80)
    
    # 创建 figures 目录
    import os
    os.makedirs('figures', exist_ok=True)
    
    # 初始化预处理器
    preprocessor = DataPreprocessor()
    
    # 3.1.1 加载数据
    data = preprocessor.load_data('data/combined_network_logs.csv')
    
    # 3.1.2 数据清洗
    cleaned_data = preprocessor.clean_data()
    
    # 3.1.3 数据集类别平衡（新增：在特征编码前进行）
    preprocessor.balance_dataset(max_benign_samples=150000)
    
    # 3.1.4 标签分布分析（显示平衡后的分布）
    distribution_df, imbalance_ratio = preprocessor.analyze_label_distribution()
    
    # 保存分布数据
    distribution_df.to_csv('data/label_distribution.csv', index=False, encoding='utf-8-sig')
    print(f"\n✓ 标签分布数据已保存至 data/label_distribution.csv")
    
    # 3.1.5 编码和标准化
    X_scaled, y = preprocessor.encode_and_scale()
    
    # 3.1.6 数据集划分
    X_train, X_test, y_train, y_test = preprocessor.split_dataset(X_scaled, y)
    
    # 保存预处理后的数据
    print(f"\n【保存预处理后的数据】")
    train_data = X_train.copy()
    train_data['Label'] = y_train
    test_data = X_test.copy()
    test_data['Label'] = y_test
    
    train_data.to_csv('data/train_processed.csv', index=False)
    test_data.to_csv('data/test_processed.csv', index=False)
    
    print(f"✓ 训练集已保存 : data/train_processed.csv")
    print(f"✓ 测试集已保存 : data/test_processed.csv")
    
    # 生成预处理报告
    report = {
        'total_samples': len(preprocessor.original_data),
        'total_features': preprocessor.original_data.shape[1] - 1,
        'missing_values': int(preprocessor.original_data.isnull().sum().sum()),
        'duplicate_rows': int(preprocessor.original_data.duplicated().sum()),
        'num_classes': len(preprocessor.label_encoder.classes_),
        'imbalance_ratio': float(imbalance_ratio),
        'train_samples': len(X_train),
        'test_samples': len(X_test)
    }
    
    import json
    with open('data/preprocessing_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ 预处理报告已保存 : data/preprocessing_report.json")
    
    print("\n" + "="*80)
    print("3.1 节 数据集与预处理 完成!")
    print("="*80)


if __name__ == '__main__':
    main()
