"""
数据预处理模块
包含缺失值处理、异常值处理、特征筛选、标准化等功能
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import json


class DataPreprocessor:
    """数据预处理器"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.preprocessing_report = {}
        
    def load_data(self, file_path):
        """加载 CSV 数据"""
        try:
            df = pd.read_csv(file_path, encoding='utf-8')
            print(f"成功加载数据，共 {len(df)} 行，{len(df.columns)} 列")
            return df
        except Exception as e:
            print(f"加载数据失败：{str(e)}")
            return None
    
    def check_missing_values(self, df):
        """检查缺失值"""
        missing_info = df.isnull().sum()
        missing_rate = (df.isnull().sum() / len(df) * 100).round(2)
        
        report = {
            'missing_count': missing_info.to_dict(),
            'missing_rate': missing_rate.to_dict(),
            'total_missing_rows': df[df.isnull().any(axis=1)].shape[0]
        }
        
        print("\n=== 缺失值统计 ===")
        print(f"总缺失行数：{report['total_missing_rows']}")
        for col in df.columns:
            if missing_info[col] > 0:
                print(f"{col}: 缺失 {missing_info[col]} 个 ({missing_rate[col]}%)")
        
        return report
    
    def handle_missing_values(self, df, strategy='mean'):
        """
        处理缺失值
        strategy: 'mean'(均值), 'median'(中位数), 'mode'(众数), 'drop'(删除)
        """
        df_copy = df.copy()
        numeric_cols = df_copy.select_dtypes(include=[np.number]).columns
        categorical_cols = df_copy.select_dtypes(include=['object']).columns
        
        if strategy == 'drop':
            df_copy = df_copy.dropna()
        else:
            # 数值型列填充
            for col in numeric_cols:
                if df_copy[col].isnull().sum() > 0:
                    if strategy == 'mean':
                        df_copy[col].fillna(df_copy[col].mean(), inplace=True)
                    elif strategy == 'median':
                        df_copy[col].fillna(df_copy[col].median(), inplace=True)
                    elif strategy == 'mode':
                        df_copy[col].fillna(df_copy[col].mode()[0], inplace=True)
            
            # 类别型列填充
            for col in categorical_cols:
                if df_copy[col].isnull().sum() > 0:
                    df_copy[col].fillna(df_copy[col].mode()[0], inplace=True)
        
        print(f"\n缺失值处理完成，剩余 {len(df_copy)} 行")
        return df_copy
    
    def detect_outliers(self, df, method='iqr', threshold=1.5):
        """
        检测异常值
        method: 'iqr'(四分位距), 'zscore'(Z 分数)
        """
        outlier_info = {}
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            if method == 'iqr':
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                
            elif method == 'zscore':
                mean = df[col].mean()
                std = df[col].std()
                z_scores = np.abs((df[col] - mean) / std)
                outliers = df[z_scores > threshold]
            
            outlier_info[col] = {
                'count': len(outliers),
                'rate': round(len(outliers) / len(df) * 100, 2),
                'outlier_indices': outliers.index.tolist()
            }
        
        total_outlier_rows = len(set([idx for info in outlier_info.values() 
                                       for idx in info['outlier_indices']]))
        
        print("\n=== 异常值统计 ===")
        print(f"总异常行数：{total_outlier_rows}")
        for col, info in outlier_info.items():
            if info['count'] > 0:
                print(f"{col}: 检测到 {info['count']} 个异常值 ({info['rate']}%)")
        
        return outlier_info, total_outlier_rows
    
    def remove_outliers(self, df, method='iqr', threshold=1.5):
        """移除异常值"""
        df_copy = df.copy()
        numeric_cols = df_copy.select_dtypes(include=[np.number]).columns
        
        mask = np.ones(len(df_copy), dtype=bool)
        
        for col in numeric_cols:
            if method == 'iqr':
                Q1 = df_copy[col].quantile(0.25)
                Q3 = df_copy[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                col_mask = (df_copy[col] >= lower_bound) & (df_copy[col] <= upper_bound)
            elif method == 'zscore':
                mean = df_copy[col].mean()
                std = df_copy[col].std()
                z_scores = np.abs((df_copy[col] - mean) / std)
                col_mask = z_scores <= threshold
            
            mask &= col_mask
        
        df_cleaned = df_copy[mask]
        print(f"\n异常值移除完成，剩余 {len(df_cleaned)} 行")
        
        return df_cleaned
    
    def remove_duplicates(self, df):
        """移除重复值"""
        initial_rows = len(df)
        df_cleaned = df.drop_duplicates()
        removed_rows = initial_rows - len(df_cleaned)
        
        print(f"\n=== 重复值处理 ===")
        print(f"移除 {removed_rows} 行重复数据，剩余 {len(df_cleaned)} 行")
        
        return df_cleaned
    
    def encode_categorical(self, df, columns=None):
        """编码类别型变量"""
        df_copy = df.copy()
        
        if columns is None:
            columns = df_copy.select_dtypes(include=['object']).columns.tolist()
        
        # 排除目标变量 'Class'，避免重复编码
        if 'Class' in columns:
            columns.remove('Class')
        
        encoded_cols = {}
        for col in columns:
            if col in df_copy.columns:
                le = LabelEncoder()
                df_copy[col] = le.fit_transform(df_copy[col].astype(str))
                encoded_cols[col] = le.classes_.tolist()
                print(f"列 '{col}' 编码完成，类别：{encoded_cols[col]}")
        
        return df_copy, encoded_cols
    
    def standardize(self, df, columns=None):
        """标准化数值型数据"""
        df_copy = df.copy()
        
        if columns is None:
            columns = df_copy.select_dtypes(include=[np.number]).columns.tolist()
        
        # 排除目标列（通常是类别型）
        target_col = 'Class' if 'Class' in columns else None
        if target_col:
            columns.remove(target_col)
        
        df_copy[columns] = self.scaler.fit_transform(df_copy[columns])
        print(f"\n标准化完成，处理列数：{len(columns)}")
        
        return df_copy
    
    def feature_engineering(self, df):
        """
        特征工程
        生成新特征和特征组合
        """
        df_copy = df.copy()
        
        # 获取数值型列
        numeric_cols = df_copy.select_dtypes(include=[np.number]).columns.tolist()
        if 'Class' in numeric_cols:
            numeric_cols.remove('Class')
        
        print("\n=== 特征工程 ===")
        
        # 1. 温度和湿度的交互特征
        if 'Temperature' in df_copy.columns and 'Humidity' in df_copy.columns:
            df_copy['Temp_Humidity_Interaction'] = df_copy['Temperature'] * df_copy['Humidity']
            print("✓ 添加温度-湿度交互特征")
        
        # 2. 特征的平方
        for col in numeric_cols:
            df_copy[f'{col}_Squared'] = df_copy[col] ** 2
        print(f"✓ 添加平方特征，处理列数：{len(numeric_cols)}")
        
        # 3. 特征之间的比率（仅前5个特征）
        if len(numeric_cols) >= 2:
            for i in range(min(5, len(numeric_cols))):
                for j in range(i + 1, min(5, len(numeric_cols))):
                    col1 = numeric_cols[i]
                    col2 = numeric_cols[j]
                    # 避免除零错误
                    df_copy[f'{col1}_over_{col2}'] = df_copy[col1] / (df_copy[col2] + 1e-8)
            print("✓ 添加特征比率（前5个特征）")
        
        # 4. 特征的统计信息
        if len(numeric_cols) > 0:
            df_copy['Numeric_Mean'] = df_copy[numeric_cols].mean(axis=1)
            df_copy['Numeric_Std'] = df_copy[numeric_cols].std(axis=1)
            print("✓ 添加数值特征统计信息")
        
        print(f"\n特征工程完成，新特征数量：{len(df_copy.columns) - len(df.columns)}")
        return df_copy
    
    def feature_selection(self, df, target_col='Class', threshold=0.1):
        """
        特征选择
        基于与目标变量的相关性选择特征
        """
        df_copy = df.copy()
        
        # 分离数值型列和类别型列
        numeric_cols = df_copy.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df_copy.select_dtypes(include=['object']).columns.tolist()
        
        # 检查目标变量是否为字符串类型，如果是则临时编码
        if target_col in categorical_cols:
            le = LabelEncoder()
            df_copy[f'{target_col}_encoded'] = le.fit_transform(df_copy[target_col])
            temp_target_col = f'{target_col}_encoded'
            # 将临时编码列添加到数值型列列表
            numeric_cols.append(temp_target_col)
        else:
            temp_target_col = target_col
        
        # 只使用数值型列计算相关性
        numeric_df = df_copy[numeric_cols]
        corr_matrix = numeric_df.corr()
        target_corr = corr_matrix[temp_target_col].abs()
        
        # 选择相关性大于阈值的特征
        selected_features = target_corr[target_corr > threshold].index.tolist()
        
        # 处理临时编码列
        if temp_target_col != target_col:
            # 移除临时编码列
            selected_features = [f for f in selected_features if f != temp_target_col]
            # 确保原始目标变量列被包含
            if target_col not in selected_features:
                selected_features.append(target_col)
        elif target_col not in selected_features:
            selected_features.append(target_col)
        
        # 确保选择的特征存在于原始数据中
        selected_features = [f for f in selected_features if f in df_copy.columns]
        
        df_selected = df_copy[selected_features]
        
        print("\n=== 特征选择 ===")
        print(f"原始特征数量：{len(df_copy.columns)}")
        print(f"选择后特征数量：{len(selected_features)}")
        print(f"选择的特征：{selected_features}")
        
        return df_selected
    
    def generate_report(self, df_original, df_processed, missing_info, outlier_info):
        """生成预处理报告"""
        report = {
            'original_shape': list(df_original.shape),
            'processed_shape': list(df_processed.shape),
            'rows_processed': df_original.shape[0] - df_processed.shape[0],
            'missing_value_info': missing_info,
            'outlier_info': outlier_info,
            'features': list(df_processed.columns),
            'feature_count': len(df_processed.columns)
        }
        
        self.preprocessing_report = report
        return report
    
    def full_pipeline(self, file_path, outlier_method='iqr', missing_strategy='mean'):
        """完整的数据预处理流程"""
        print("=" * 60)
        print("开始数据预处理...")
        print("=" * 60)
        
        # 1. 加载数据
        df_original = self.load_data(file_path)
        if df_original is None:
            return None
        
        # 2. 检查缺失值
        missing_info = self.check_missing_values(df_original)
        
        # 3. 检测异常值
        outlier_info, _ = self.detect_outliers(df_original, method=outlier_method)
        
        # 4. 处理缺失值
        df = self.handle_missing_values(df_original, strategy=missing_strategy)
        
        # 5. 移除异常值
        df = self.remove_outliers(df, method=outlier_method)
        
        # 6. 移除重复值
        df = self.remove_duplicates(df)
        
        # 7. 编码类别型变量
        df, encoded_info = self.encode_categorical(df)
        
        # 8. 特征工程
        df = self.feature_engineering(df)
        
        # 9. 特征选择
        df = self.feature_selection(df)
        
        # 10. 生成报告
        report = self.generate_report(df_original, df, missing_info, outlier_info)
        
        print("\n" + "=" * 60)
        print("数据预处理完成！")
        print("=" * 60)
        print(f"\n最终数据形状：{df.shape}")
        print(f"\n预处理报告:")
        print(json.dumps(report, indent=2, ensure_ascii=False))
        
        return df, report, encoded_info
    
    def full_pipeline_with_save(self, file_path, output_path, outlier_method='iqr', missing_strategy='mean'):
        """完整的数据预处理流程并保存结果"""
        # 执行预处理
        result = self.full_pipeline(file_path, outlier_method, missing_strategy)
        
        if result is None:
            return None
        
        df, report, encoded_info = result
        
        # 确保输出目录存在
        import os
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 保存处理后的数据
        df.to_csv(output_path, index=False)
        print(f"\n✓ 已保存处理后的数据：{output_path}")
        
        # 保存预处理报告
        report_path = output_path.replace('.csv', '_report.json')
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"✓ 已保存预处理报告：{report_path}")
        
        return df, report, encoded_info


# 测试代码
if __name__ == "__main__":
    preprocessor = DataPreprocessor()
    df, report, encoded_info = preprocessor.full_pipeline('../Greenhouse.csv')
    
    if df is not None:
        print("\n前 5 行数据预览:")
        print(df.head())
        print(f"\n类别编码信息:")
        print(encoded_info)
