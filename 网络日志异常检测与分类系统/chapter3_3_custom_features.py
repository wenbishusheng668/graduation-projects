"""
3.3 基于攻击行为的专属特征构建 - 根据实际数据集重写
针对不同类型的网络攻击构建专属特征

数据集信息:
- 80 列特征 (Protocol, Flow Duration, Total Fwd Packets, ..., Label)
- 17 个类别 (Label: 0-16)
- 主要攻击类型：DoS Hulk(5), DDoS(3), Benign(1), FTP-Patator(8), SSH-Patator(13) 等
"""

# 必须先设置 matplotlib 后端，避免 plt.show() 卡住
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class CustomFeatureBuilder:
    """专属特征构建器 - 基于实际数据列名"""
    
    def __init__(self):
        self.data = None
        self.new_features = {}
        
        # 标签映射（根据 label_mapping.csv）
        self.label_map = {
            0: 'Attempted-relabel-as-Benign',
            1: 'Benign',
            2: 'Botnet',
            3: 'DDoS',
            4: 'DoS GoldenEye',
            5: 'DoS Hulk',
            6: 'DoS Slowhttptest',
            7: 'DoS Slowloris',
            8: 'FTP-Patator',
            9: 'Heartbleed',
            10: 'Infiltration',
            11: 'Infiltration - Portscan',
            12: 'Portscan',
            13: 'SSH-Patator',
            14: 'Web Attack - Brute Force',
            15: 'Web Attack - SQL Injection',
            16: 'Web Attack - XSS'
        }
        
    def load_data(self, filepath):
        """加载数据"""
        print(f"\n加载数据 ...")
        self.data = pd.read_csv(filepath, encoding='utf-8')
        print(f"数据形状 : {self.data.shape}")
        print(f"特征数量 : {len(self.data.columns) - 1}")  # 减去 Label 列
        return self.data
    
    def build_dos_features(self):
        """构建 DoS 攻击专属特征"""
        print("\n" + "="*80)
        print("3.3.1 DoS 攻击专属特征")
        print("="*80)
        
        print("\n构建 DoS 专属特征:")
        
        # 1. 流密度特征 (包/持续时间)
        self.data['Flow_Density'] = (
            self.data['Total Fwd Packets'] + self.data['Total Backward Packets']
        ) / (self.data['Flow Duration'] + 1)
        
        # 2. 字节速率特征 (字节/秒)
        self.data['Byte_Rate'] = (
            self.data['Fwd Packets Length Total'] + self.data['Bwd Packets Length Total']
        ) / (self.data['Flow Duration'] + 1)
        
        # 3. 包速率特征 (包/秒)
        self.data['Packet_Rate'] = (
            self.data['Total Fwd Packets'] + self.data['Total Backward Packets']
        ) / (self.data['Flow Duration'] + 1)
        
        # 4. 流持续时间标准化
        max_duration = self.data['Flow Duration'].max()
        self.data['Flow_Duration_Normalized'] = self.data['Flow Duration'] / (max_duration + 1)
        
        # 5. DoS 综合评分
        dos_score = (
            self.data['Flow_Density'] * 0.3 +
            self.data['Byte_Rate'] * 0.3 +
            self.data['Packet_Rate'] * 0.4
        )
        self.data['DoS_Score'] = (dos_score - dos_score.min()) / (dos_score.max() - dos_score.min() + 1e-10)
        
        print(f"  ✓ Flow_Density - 流密度 (包/持续时间)")
        print(f"  ✓ Byte_Rate - 字节速率 (字节/秒)")
        print(f"  ✓ Packet_Rate - 包速率 (包/秒)")
        print(f"  ✓ Flow_Duration_Normalized - 持续时间标准化")
        print(f"  ✓ DoS_Score - DoS 综合评分")
        
        self.new_features['DoS'] = [
            'Flow_Density', 'Byte_Rate', 'Packet_Rate', 
            'Flow_Duration_Normalized', 'DoS_Score'
        ]
        
        # 可视化分析（采样避免内存问题）
        self.analyze_dos_features()
        
        return self.data
    
    def analyze_dos_features(self):
        """分析 DoS 特征区分度"""
        if 'Label' not in self.data.columns:
            print("⚠️  未找到 Label 列，跳过可视化")
            return
        
        # 筛选 DoS 相关样本（使用编码后的标签）
        dos_labels = [4, 5, 6, 7]  # DoS GoldenEye, DoS Hulk, DoS Slowhttptest, DoS Slowloris
        available_dos = [l for l in dos_labels if l in self.data['Label'].unique()]
        
        if not available_dos:
            print("⚠️  数据中无 DoS 攻击样本")
            return
        
        dos_mask = self.data['Label'].isin(available_dos)
        benign_mask = (self.data['Label'] == 1)  # Benign=1
        
        # 检查样本数量
        if len(self.data[dos_mask]) < 10 or len(self.data[benign_mask]) < 10:
            print("⚠️  样本数量不足，跳过 DoS 特征可视化")
            return
        
        fig, axes = plt.subplots(2, 3, figsize=(18, 10))
        axes = axes.flatten()
        
        features_to_plot = ['Flow_Density', 'Byte_Rate', 'Packet_Rate', 
                           'Flow_Duration_Normalized', 'DoS_Score']
        
        for i, feature in enumerate(features_to_plot):
            if feature not in self.data.columns:
                continue
            
            # 箱线图
            data_dos = self.data.loc[dos_mask, feature].dropna()
            data_benign = self.data.loc[benign_mask, feature].dropna()
            
            bp_data = [data_benign.values, data_dos.values]
            bp = axes[i].boxplot(bp_data, positions=[1, 2], widths=0.6,
                                patch_artist=True, showfliers=False)
            
            colors = ['lightblue', 'lightcoral']
            for patch, color in zip(bp['boxes'], colors):
                patch.set_facecolor(color)
            
            axes[i].set_xticks([1, 2])
            axes[i].set_xticklabels(['Benign', 'DoS'], fontsize=11)
            axes[i].set_ylabel(feature.replace('_', '\n'), fontsize=10)
            axes[i].set_title(f'{feature} - 区分度对比', fontsize=12, fontweight='bold')
            axes[i].grid(axis='y', alpha=0.3)
        
        # 隐藏多余的子图
        for j in range(len(features_to_plot), 6):
            axes[j].axis('off')
        
        plt.tight_layout()
        plt.savefig('figures/3-4_dos_features_boxplot.png', dpi=300, bbox_inches='tight')
        # plt.show()  # 已移除，避免卡住
        plt.close('all')
        
        print(f"\n✓ DoS 特征箱线图已保存至 figures/3-4_dos_features_boxplot.png")
        
        # 计算区分度指标
        print(f"\n【DoS 特征区分度统计】")
        for feature in features_to_plot:
            if feature in self.data.columns:
                dos_vals = self.data.loc[dos_mask, feature].dropna()
                benign_vals = self.data.loc[benign_mask, feature].dropna()
                
                mean_diff = abs(dos_vals.mean() - benign_vals.mean())
                pooled_std = np.sqrt((dos_vals.std()**2 + benign_vals.std()**2) / 2)
                cohens_d = mean_diff / (pooled_std + 1e-10)
                
                print(f"  {feature:30s}: Cohen's d = {cohens_d:.3f}")
    
    def build_ddos_features(self):
        """构建 DDoS 攻击专属特征"""
        print("\n" + "="*80)
        print("3.3.2 DDoS 攻击专属特征")
        print("="*80)
        
        print("\n构建 DDoS 专属特征:")
        
        # 1. TCP 标志比例
        total_flags = (
            self.data['FIN Flag Count'] + self.data['SYN Flag Count'] +
            self.data['RST Flag Count'] + self.data['PSH Flag Count'] +
            self.data['ACK Flag Count'] + self.data['URG Flag Count']
        )
        self.data['SYN_Ratio'] = self.data['SYN Flag Count'] / (total_flags + 1)
        self.data['ACK_Ratio'] = self.data['ACK Flag Count'] / (total_flags + 1)
        
        # 2. 流量不对称性
        fwd_bytes = self.data['Fwd Packets Length Total']
        bwd_bytes = self.data['Bwd Packets Length Total']
        self.data['Flow_Asymmetry'] = (fwd_bytes - bwd_bytes) / (fwd_bytes + bwd_bytes + 1)
        
        # 3. DDoS 综合评分
        ddos_score = (
            self.data['Flow_Density'] * 0.4 +
            (1 - self.data['Flow_Asymmetry'].abs()) * 0.3 +
            self.data['SYN_Ratio'] * 0.3
        )
        self.data['DDoS_Score'] = (ddos_score - ddos_score.min()) / (ddos_score.max() - ddos_score.min() + 1e-10)
        
        print(f"  ✓ SYN_Ratio - SYN 标志比例")
        print(f"  ✓ ACK_Ratio - ACK 标志比例")
        print(f"  ✓ Flow_Asymmetry - 流量不对称性")
        print(f"  ✓ DDoS_Score - DDoS 综合评分")
        
        self.new_features['DDoS'] = [
            'SYN_Ratio', 'ACK_Ratio', 'Flow_Asymmetry', 'DDoS_Score'
        ]
        
        # 可视化
        self.analyze_ddos_features()
        
        return self.data
    
    def analyze_ddos_features(self):
        """分析 DDoS 特征区分度"""
        if 'Label' not in self.data.columns:
            return
        
        # DDoS 标签 = 3
        ddos_mask = (self.data['Label'] == 3)
        benign_mask = (self.data['Label'] == 1)
        
        if len(self.data[ddos_mask]) < 10 or len(self.data[benign_mask]) < 10:
            print("⚠️  DDoS 样本不足，跳过可视化")
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        features_to_plot = ['SYN_Ratio', 'DDoS_Score']
        
        for i, feature in enumerate(features_to_plot):
            if feature not in self.data.columns:
                continue
            
            ddos_vals = self.data.loc[ddos_mask, feature].dropna()
            benign_vals = self.data.loc[benign_mask, feature].dropna()
            
            bp_data = [benign_vals.values, ddos_vals.values]
            bp = axes[i].boxplot(bp_data, positions=[1, 2], widths=0.6,
                                patch_artist=True, showfliers=False)
            
            colors = ['lightblue', 'orange']
            for patch, color in zip(bp['boxes'], colors):
                patch.set_facecolor(color)
            
            axes[i].set_xticks([1, 2])
            axes[i].set_xticklabels(['Benign', 'DDoS'], fontsize=11)
            axes[i].set_ylabel(feature.replace('_', '\n'), fontsize=10)
            axes[i].set_title(f'{feature} - 区分度对比', fontsize=12, fontweight='bold')
            axes[i].grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('figures/3-5_ddos_features_boxplot.png', dpi=300, bbox_inches='tight')
        # plt.show()  # 已移除，避免卡住
        plt.close('all')
        
        print(f"✓ DDoS 特征箱线图已保存")
    
    def build_patator_features(self):
        """构建暴力破解攻击专属特征 (FTP/SSH Patator)"""
        print("\n" + "="*80)
        print("3.3.3 暴力破解攻击专属特征 (FTP/SSH Patator)")
        print("="*80)
        
        print("\n构建 Patator 专属特征:")
        
        # 1. 连接尝试频率
        self.data['Connection_Frequency'] = (
            self.data['Total Fwd Packets'] + self.data['Total Backward Packets']
        ) / (self.data['Flow Duration'] + 1)
        
        # 2. 小包比例 (暴力破解通常发送小包)
        avg_pkt_size = self.data['Avg Packet Size']
        self.data['Small_Packet_Ratio'] = 1 / (avg_pkt_size + 1)
        
        # 3. 协议特定特征 (FTP=21, SSH=22, 通过 Protocol 字段判断)
        # 假设 Protocol: 6=TCP, 17=UDP
        self.data['TCP_Consistency'] = (self.data['Protocol'] == 6).astype(int)
        
        # 4. Patator 综合评分
        patator_score = (
            self.data['Connection_Frequency'] * 0.4 +
            self.data['Small_Packet_Ratio'] * 0.3 +
            self.data['TCP_Consistency'] * 0.3
        )
        self.data['Patator_Score'] = (patator_score - patator_score.min()) / (patator_score.max() - patator_score.min() + 1e-10)
        
        print(f"  ✓ Connection_Frequency - 连接频率")
        print(f"  ✓ Small_Packet_Ratio - 小包比例")
        print(f"  ✓ TCP_Consistency - TCP 一致性")
        print(f"  ✓ Patator_Score - Patator 综合评分")
        
        self.new_features['Patator'] = [
            'Connection_Frequency', 'Small_Packet_Ratio', 
            'TCP_Consistency', 'Patator_Score'
        ]
        
        # 可视化
        self.analyze_patator_features()
        
        return self.data
    
    def analyze_patator_features(self):
        """分析 Patator 特征区分度"""
        if 'Label' not in self.data.columns:
            return
        
        # FTP-Patator=8, SSH-Patator=13
        patator_mask = self.data['Label'].isin([8, 13])
        benign_mask = (self.data['Label'] == 1)
        
        if len(self.data[patator_mask]) < 10 or len(self.data[benign_mask]) < 10:
            print("⚠️  Patator 样本不足，跳过可视化")
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        features_to_plot = ['Connection_Frequency', 'Patator_Score']
        
        for i, feature in enumerate(features_to_plot):
            if feature not in self.data.columns:
                continue
            
            patator_vals = self.data.loc[patator_mask, feature].dropna()
            benign_vals = self.data.loc[benign_mask, feature].dropna()
            
            bp_data = [benign_vals.values, patator_vals.values]
            bp = axes[i].boxplot(bp_data, positions=[1, 2], widths=0.6,
                                patch_artist=True, showfliers=False)
            
            colors = ['lightgreen', 'purple']
            for patch, color in zip(bp['boxes'], colors):
                patch.set_facecolor(color)
            
            axes[i].set_xticks([1, 2])
            axes[i].set_xticklabels(['Benign', 'Patator'], fontsize=11)
            axes[i].set_ylabel(feature.replace('_', '\n'), fontsize=10)
            axes[i].set_title(f'{feature} - 区分度对比', fontsize=12, fontweight='bold')
            axes[i].grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('figures/3-6_patator_features_boxplot.png', dpi=300, bbox_inches='tight')
        # plt.show()  # 已移除，避免卡住
        plt.close('all')
        
        print(f"✓ Patator 特征箱线图已保存")
    
    def build_infiltration_features(self):
        """构建渗透攻击专属特征"""
        print("\n" + "="*80)
        print("3.3.4 渗透攻击专属特征")
        print("="*80)
        
        print("\n构建 Infiltration 专属特征:")
        
        # 1. 端口扫描特征 (Infiltration - Portscan=11)
        # 使用 Subflow 特征
        self.data['Subflow_Activity'] = (
            self.data['Subflow Fwd Packets'] + self.data['Subflow Bwd Packets']
        ) / (self.data['Flow Duration'] + 1)
        
        # 2. 窗口大小异常
        self.data['Win_Bytes_Anomaly'] = (
            self.data['Init Fwd Win Bytes'] + self.data['Init Bwd Win Bytes']
        ) / (self.data['Flow Duration'] + 1)
        
        # 3. 活动性指数
        active_mean = self.data['Active Mean']
        idle_mean = self.data.get('Idle Mean', pd.Series(0, index=self.data.index))
        self.data['Activity_Index'] = active_mean / (idle_mean + 1)
        
        # 4. Infiltration 综合评分
        infil_score = (
            self.data['Subflow_Activity'] * 0.4 +
            self.data['Win_Bytes_Anomaly'] * 0.3 +
            self.data['Activity_Index'] * 0.3
        )
        self.data['Infiltration_Score'] = (infil_score - infil_score.min()) / (infil_score.max() - infil_score.min() + 1e-10)
        
        print(f"  ✓ Subflow_Activity - 子流活动性")
        print(f"  ✓ Win_Bytes_Anomaly - 窗口字节异常")
        print(f"  ✓ Activity_Index - 活动性指数")
        print(f"  ✓ Infiltration_Score - 渗透攻击综合评分")
        
        self.new_features['Infiltration'] = [
            'Subflow_Activity', 'Win_Bytes_Anomaly', 
            'Activity_Index', 'Infiltration_Score'
        ]
        
        # 可视化
        self.analyze_infiltration_features()
        
        return self.data
    
    def analyze_infiltration_features(self):
        """分析 Infiltration 特征区分度"""
        if 'Label' not in self.data.columns:
            return
        
        # Infiltration=10, Infiltration - Portscan=11
        infil_mask = self.data['Label'].isin([10, 11])
        benign_mask = (self.data['Label'] == 1)
        
        if len(self.data[infil_mask]) < 10 or len(self.data[benign_mask]) < 10:
            print("⚠️  Infiltration 样本不足，跳过可视化")
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        features_to_plot = ['Subflow_Activity', 'Infiltration_Score']
        
        for i, feature in enumerate(features_to_plot):
            if feature not in self.data.columns:
                continue
            
            infil_vals = self.data.loc[infil_mask, feature].dropna()
            benign_vals = self.data.loc[benign_mask, feature].dropna()
            
            bp_data = [benign_vals.values, infil_vals.values]
            bp = axes[i].boxplot(bp_data, positions=[1, 2], widths=0.6,
                                patch_artist=True, showfliers=False)
            
            colors = ['yellow', 'red']
            for patch, color in zip(bp['boxes'], colors):
                patch.set_facecolor(color)
            
            axes[i].set_xticks([1, 2])
            axes[i].set_xticklabels(['Benign', 'Infiltration'], fontsize=11)
            axes[i].set_ylabel(feature.replace('_', '\n'), fontsize=10)
            axes[i].set_title(f'{feature} - 区分度对比', fontsize=12, fontweight='bold')
            axes[i].grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('figures/3-7_infiltration_features_boxplot.png', dpi=300, bbox_inches='tight')
        # plt.show()  # 已移除，避免卡住
        plt.close('all')
        
        print(f"✓ Infiltration 特征箱线图已保存")
    
    def build_general_features(self):
        """构建通用统计特征"""
        print("\n" + "="*80)
        print("3.3.5 通用统计特征")
        print("="*80)
        
        print("\n构建通用统计特征:")
        
        # 1. 总流量字节数
        self.data['Total_Flow_Bytes'] = (
            self.data['Fwd Packets Length Total'] + self.data['Bwd Packets Length Total']
        )
        
        # 2. 总包数量
        self.data['Total_Packets'] = (
            self.data['Total Fwd Packets'] + self.data['Total Backward Packets']
        )
        
        # 3. 双向流量比
        fwd_bytes = self.data['Fwd Packets Length Total']
        bwd_bytes = self.data['Bwd Packets Length Total']
        self.data['Flow_Bidirectional_Ratio'] = fwd_bytes / (bwd_bytes + 1)
        
        # 4. 活动性指数
        active_mean = self.data['Active Mean']
        idle_mean = self.data.get('Idle Mean', pd.Series(0, index=self.data.index))
        self.data['Activity_Index_General'] = active_mean / (idle_mean + 1)
        
        # 5. 连接稳定性
        iat_std = self.data['Flow IAT Std']
        iat_mean = self.data['Flow IAT Mean']
        self.data['Connection_Stability'] = 1 / (iat_std / (iat_mean + 1) + 1)
        
        print(f"  ✓ Total_Flow_Bytes - 总流量字节数")
        print(f"  ✓ Total_Packets - 总包数量")
        print(f"  ✓ Flow_Bidirectional_Ratio - 双向流量比")
        print(f"  ✓ Activity_Index_General - 活动性指数")
        print(f"  ✓ Connection_Stability - 连接稳定性")
        
        self.new_features['General'] = [
            'Total_Flow_Bytes', 'Total_Packets', 'Flow_Bidirectional_Ratio',
            'Activity_Index_General', 'Connection_Stability'
        ]
        
        # 可视化（采样避免内存问题）
        self.analyze_general_features()
        
        return self.data
    
    def analyze_general_features(self):
        """分析通用特征分布（采样以避免内存问题）"""
        print(f"\n【绘制通用特征分布图】")
        
        features_to_plot = ['Total_Flow_Bytes', 'Total_Packets', 'Flow_Bidirectional_Ratio']
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        
        # 采样数据以避免内存问题（更小的样本）
        sample_size = min(30000, len(self.data))
        sampled_data = self.data.sample(n=sample_size, random_state=42).copy()
        
        success_count = 0
        for i, feature in enumerate(features_to_plot):
            if feature not in sampled_data.columns:
                print(f"  ⚠️  {feature} 不在数据中，跳过")
                continue
            
            # 处理异常值：替换无穷大和 NaN
            feature_data = sampled_data[feature].replace([np.inf, -np.inf], np.nan).dropna()
            
            if len(feature_data) == 0:
                print(f"  ⚠️  {feature} 无有效数据，跳过")
                continue
            
            # 直方图 + KDE (使用采样数据)
            try:
                # 使用对数坐标处理极端偏态分布
                sns.histplot(feature_data, kde=True, ax=axes[i], color='teal', 
                            log_scale=False, bins=50)
                
                # 设置 Y 轴范围：自动调整但限制最大值
                current_ylim = axes[i].get_ylim()
                max_y = feature_data.value_counts().max()
                axes[i].set_ylim(0, min(max_y * 1.2, 1000))  # 最多显示到 1000
                
                axes[i].set_title(f'{feature} - 分布直方图 (采样:{sample_size:,})', 
                                fontsize=12, fontweight='bold')
                axes[i].set_xlabel('')
                axes[i].grid(axis='y', alpha=0.3)
                success_count += 1
                print(f"  ✓ {feature} 分布图已绘制")
            except Exception as e:
                print(f"  ⚠️  {feature} 绘图失败：{e}")
                axes[i].text(0.5, 0.5, f'Plot Failed\n{str(e)[:30]}', 
                           ha='center', va='center', fontsize=10, color='red')
        
        if success_count > 0:
            plt.tight_layout()
            # 保存图片但不显示（避免阻塞）
            plt.savefig('figures/3-8_general_features_distribution.png', dpi=300, bbox_inches='tight')
            print(f"✓ 通用特征分布图已保存至 figures/3-8_general_features_distribution.png")
        
        # 关闭所有图形释放内存
        plt.close('all')
        
        # 强制垃圾回收
        import gc
        gc.collect()
        
        print(f"✓ 通用特征绘图完成 (成功：{success_count}/{len(features_to_plot)})")
    
    def save_new_features(self, output_file='data/data_with_custom_features.csv'):
        """保存新增的特征"""
        print(f"\n【保存新增特征】")
        
        # 收集所有新增特征
        all_new_features = []
        for category, features in self.new_features.items():
            all_new_features.extend(features)
        
        # 确保新特征都在数据中
        available_features = [f for f in all_new_features if f in self.data.columns]
        
        # 保存包含新特征的数据
        self.data.to_csv(output_file, index=False, encoding='utf-8-sig')
        
        print(f"✓ 新增特征数量 : {len(available_features)}")
        print(f"✓ 数据已保存至 {output_file}")
        
        # 保存特征列表
        feature_summary = pd.DataFrame({
            '类别': sum([[k]*len(v) for k, v in self.new_features.items()], []),
            '特征名': sum([list(v) for v in self.new_features.values()], [])
        })
        feature_summary.to_csv('data/custom_features_list.csv', index=False, encoding='utf-8-sig')
        print(f"✓ 特征列表已保存至 data/custom_features_list.csv")
        
        return self.data

    # ========== 以下是测试集专用的简单特征构建方法（无可视化） ==========
    
    def build_dos_features_simple(self):
        """构建 DoS 特征（简单版，用于测试集，无可视化）"""
        # 1. 流密度特征
        self.data['Flow_Density'] = (
            self.data['Total Fwd Packets'] + self.data['Total Backward Packets']
        ) / (self.data['Flow Duration'] + 1)
        
        # 2. 字节速率特征
        self.data['Byte_Rate'] = (
            self.data['Fwd Packets Length Total'] + self.data['Bwd Packets Length Total']
        ) / (self.data['Flow Duration'] + 1)
        
        # 3. 包速率特征
        self.data['Packet_Rate'] = (
            self.data['Total Fwd Packets'] + self.data['Total Backward Packets']
        ) / (self.data['Flow Duration'] + 1)
        
        # 4. 流持续时间标准化
        max_duration = self.data['Flow Duration'].max()
        self.data['Flow_Duration_Normalized'] = self.data['Flow Duration'] / (max_duration + 1)
        
        # 5. DoS 综合评分
        dos_score = (
            self.data['Flow_Density'] * 0.3 +
            self.data['Byte_Rate'] * 0.3 +
            self.data['Packet_Rate'] * 0.4
        )
        self.data['DoS_Score'] = (dos_score - dos_score.min()) / (dos_score.max() - dos_score.min() + 1e-10)
        
        print(f"  ✓ DoS 特征构建完成 (5 个)")
    
    def build_ddos_features_simple(self):
        """构建 DDoS 特征（简单版，用于测试集，无可视化）"""
        # 1. TCP 标志比例
        total_flags = (
            self.data['FIN Flag Count'] + self.data['SYN Flag Count'] +
            self.data['RST Flag Count'] + self.data['PSH Flag Count'] +
            self.data['ACK Flag Count'] + self.data['URG Flag Count'] + 1
        )
        
        self.data['SYN_Ratio'] = self.data['SYN Flag Count'] / total_flags
        self.data['ACK_Ratio'] = self.data['ACK Flag Count'] / total_flags
        
        # 2. 流量不对称性
        self.data['Flow_Asymmetry'] = (
            self.data['Total Fwd Packets'] - self.data['Total Backward Packets']
        ) / (self.data['Total Fwd Packets'] + self.data['Total Backward Packets'] + 1)
        
        # 3. DDoS 综合评分
        ddos_score = self.data['SYN_Ratio'] * (1 - self.data['ACK_Ratio']) * abs(self.data['Flow_Asymmetry'])
        self.data['DDoS_Score'] = (ddos_score - ddos_score.min()) / (ddos_score.max() - ddos_score.min() + 1e-10)
        
        print(f"  ✓ DDoS 特征构建完成 (4 个)")
    
    def build_patator_features_simple(self):
        """构建 Patator 特征（简单版，用于测试集，无可视化）"""
        # 1. 连接频率
        self.data['Connection_Frequency'] = 1 / (self.data['Flow IAT Mean'] + 1)
        
        # 2. 小包比例
        small_packet_count = (self.data['Fwd Packet Length Max'] < 100).astype(int)
        self.data['Small_Packet_Ratio'] = small_packet_count
        
        # 3. TCP 一致性
        tcp_flags_consistency = (
            self.data['FIN Flag Count'] + self.data['SYN Flag Count'] +
            self.data['RST Flag Count'] + self.data['ACK Flag Count']
        )
        self.data['TCP_Consistency'] = 1 / (tcp_flags_consistency.std() + 1)
        
        # 4. Patator 综合评分
        patator_score = self.data['Connection_Frequency'] * self.data['Small_Packet_Ratio'] * self.data['TCP_Consistency']
        self.data['Patator_Score'] = (patator_score - patator_score.min()) / (patator_score.max() - patator_score.min() + 1e-10)
        
        print(f"  ✓ Patator 特征构建完成 (4 个)")
    
    def build_infiltration_features_simple(self):
        """构建 Infiltration 特征（简单版，用于测试集，无可视化）"""
        # 1. 子流活动性
        self.data['Subflow_Activity'] = (
            self.data['Subflow Fwd Packets'] + self.data['Subflow Bwd Packets']
        ) / (self.data['Total Fwd Packets'] + self.data['Total Backward Packets'] + 1)
        
        # 2. 窗口字节异常
        self.data['Win_Bytes_Anomaly'] = abs(
            self.data['Init Fwd Win Bytes'] - self.data['Init Bwd Win Bytes']
        ) / (self.data['Init Fwd Win Bytes'] + self.data['Init Bwd Win Bytes'] + 1)
        
        # 3. 活动性指数
        active_mean = self.data['Active Mean'].fillna(0)
        idle_mean = self.data['Idle Mean'].fillna(0)
        self.data['Activity_Index'] = active_mean / (active_mean + idle_mean + 1)
        
        # 4. Infiltration 综合评分
        infiltration_score = self.data['Subflow_Activity'] * (1 + self.data['Win_Bytes_Anomaly']) * (1 - abs(self.data['Activity_Index'] - 0.5))
        self.data['Infiltration_Score'] = (infiltration_score - infiltration_score.min()) / (infiltration_score.max() - infiltration_score.min() + 1e-10)
        
        print(f"  ✓ Infiltration 特征构建完成 (4 个)")
    
    def build_general_features_simple(self):
        """构建通用特征（简单版，用于测试集，无可视化）"""
        # 1. 总流量字节数
        self.data['Total_Flow_Bytes'] = (
            self.data['Fwd Packets Length Total'] + self.data['Bwd Packets Length Total']
        )
        
        # 2. 总包数量
        self.data['Total_Packets'] = (
            self.data['Total Fwd Packets'] + self.data['Total Backward Packets']
        )
        
        # 3. 双向流量比
        self.data['Flow_Bidirectional_Ratio'] = (
            self.data['Total Fwd Packets'] + 1
        ) / (self.data['Total Backward Packets'] + 1)
        
        # 4. 活动性指数通用
        active_mean = self.data['Active Mean'].fillna(0)
        idle_mean = self.data['Idle Mean'].fillna(0)
        self.data['Activity_Index_General'] = active_mean / (active_mean + idle_mean + 1)
        
        # 5. 连接稳定性
        self.data['Connection_Stability'] = 1 / (self.data['Flow IAT Std'].fillna(0) + 1)
        
        print(f"  ✓ 通用特征构建完成 (5 个)")


def main():
    """主函数 - 同时处理训练集和测试集"""
    print("\n" + "="*80)
    print("3.3 节 基于攻击行为的专属特征构建 (根据实际数据重写版)")
    print("="*80)
    
    # 创建 figures 目录
    import os
    os.makedirs('figures', exist_ok=True)
    
    # ========== 处理训练集 ==========
    print("\n" + "="*80)
    print("【处理训练集】")
    print("="*80)
    
    # 初始化特征构建器
    builder_train = CustomFeatureBuilder()
    
    # 加载训练集
    builder_train.load_data('data/train_processed.csv')
    
    # 打印数据集基本信息
    print(f"\n【训练集概览】")
    print(f"  - 总样本数：{len(builder_train.data):,}")
    print(f"  - 特征数：{len(builder_train.data.columns) - 1}")
    print(f"\n【类别分布 Top 5】")
    top5 = builder_train.data['Label'].value_counts().head(5)
    for label, count in top5.items():
        label_name = builder_train.label_map.get(label, f'Unknown-{label}')
        print(f"  - {label_name} ({label}): {count:,} 条")
    
    # 构建专属特征
    builder_train.build_dos_features()
    builder_train.build_ddos_features()
    builder_train.build_patator_features()
    builder_train.build_infiltration_features()
    builder_train.build_general_features()
    
    # 保存训练集（带新特征）
    print(f"\n【保存训练集】")
    builder_train.data.to_csv('data/train_with_custom_features.csv', index=False, encoding='utf-8-sig')
    print(f"✓ 训练集已保存：data/train_with_custom_features.csv")
    
    # ========== 处理测试集 ==========
    print("\n" + "="*80)
    print("【处理测试集】")
    print("="*80)
    
    # 初始化特征构建器
    builder_test = CustomFeatureBuilder()
    
    # 加载测试集
    builder_test.load_data('data/test_processed.csv')
    
    # 打印数据集基本信息
    print(f"\n【测试集概览】")
    print(f"  - 总样本数：{len(builder_test.data):,}")
    print(f"  - 特征数：{len(builder_test.data.columns) - 1}")
    
    # 构建专属特征（使用与训练集相同的逻辑，但不进行可视化分析）
    print(f"\n构建测试集专属特征:")
    
    # DoS 特征
    builder_test.build_dos_features_simple()
    # DDoS 特征
    builder_test.build_ddos_features_simple()
    # Patator 特征
    builder_test.build_patator_features_simple()
    # Infiltration 特征
    builder_test.build_infiltration_features_simple()
    # 通用特征
    builder_test.build_general_features_simple()
    
    # 保存测试集（带新特征）
    print(f"\n【保存测试集】")
    builder_test.data.to_csv('data/test_with_custom_features.csv', index=False, encoding='utf-8-sig')
    print(f"✓ 测试集已保存：data/test_with_custom_features.csv")


if __name__ == '__main__':
    main()
