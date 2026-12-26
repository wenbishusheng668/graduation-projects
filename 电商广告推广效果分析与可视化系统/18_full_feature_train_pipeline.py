"""
全量特征优化、增强、抽样划分与模型训练流程

设计目标：
1. 面向 2600 万行全量样本，分块处理，避免一次性读入超大 X.csv。
2. 基于全量数据生成增强特征 X_enhanced.csv。
3. 从全量增强特征中分层近似抽样，生成可训练的 train/val 数据。
4. 训练 XGBoost 基线模型并保存 AUC 指标。
"""

import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
import xgboost as xgb


if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')


class FullFeatureTrainPipeline:
    def __init__(
        self,
        data_dir='processed_data',
        models_dir='models',
        chunk_size=500000,
        train_sample_size=1000000,
        random_state=42
    ):
        self.data_dir = Path(data_dir)
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(exist_ok=True)
        self.split_dir = self.data_dir / 'split_data'
        self.split_dir.mkdir(exist_ok=True)

        self.x_path = self.data_dir / 'X.csv'
        self.y_path = self.data_dir / 'y.csv'
        self.enhanced_path = self.data_dir / 'X_enhanced.csv'
        self.chunk_size = chunk_size
        self.train_sample_size = train_sample_size
        self.random_state = random_state

        self.freq_cols = ['cate_id', 'campaign_id', 'customer', 'brand']
        self.feature_cols = None
        self.price_quantiles = None
        self.hour_counts = None
        self.min_timestamp = None
        self.total_rows = None

    @staticmethod
    def _reduce_memory_usage(df):
        for col in df.columns:
            if pd.api.types.is_integer_dtype(df[col]):
                df[col] = pd.to_numeric(df[col], downcast='integer')
            elif pd.api.types.is_float_dtype(df[col]):
                df[col] = pd.to_numeric(df[col], downcast='float')
        return df

    @staticmethod
    def _time_period(hour_series):
        conditions = [
            hour_series < 6,
            hour_series < 9,
            hour_series < 12,
            hour_series < 14,
            hour_series < 18,
            hour_series < 22,
        ]
        return np.select(conditions, [0, 1, 2, 3, 4, 5], default=6).astype('int8')

    def analyze_global_statistics(self):
        print("=" * 80)
        print("步骤 1: 扫描全量 X.csv，计算全局统计")
        print("=" * 80)

        freq_maps = {col: {} for col in self.freq_cols}
        hour_counts = {}
        prices = []
        min_timestamp = None
        total_rows = 0

        usecols = list(dict.fromkeys(self.freq_cols + ['time_stamp', 'price_winsor']))
        for chunk_idx, chunk in enumerate(pd.read_csv(self.x_path, usecols=usecols, chunksize=self.chunk_size), 1):
            total_rows += len(chunk)

            for col in self.freq_cols:
                if col in chunk.columns:
                    counts = chunk[col].value_counts()
                    target = freq_maps[col]
                    for key, value in counts.items():
                        target[key] = target.get(key, 0) + int(value)

            ts = pd.to_numeric(chunk['time_stamp'], errors='coerce')
            chunk_min = ts.min()
            min_timestamp = chunk_min if min_timestamp is None else min(min_timestamp, chunk_min)

            hours = pd.to_datetime(ts, unit='s', errors='coerce').dt.hour.value_counts()
            for hour, value in hours.items():
                hour_counts[int(hour)] = hour_counts.get(int(hour), 0) + int(value)

            prices.append(pd.to_numeric(chunk['price_winsor'], errors='coerce'))

            if chunk_idx % 10 == 0:
                print(f"  已扫描 {total_rows:,} 行...")

        price_all = pd.concat(prices, ignore_index=True)
        self.price_quantiles = {
            25: float(price_all.quantile(0.25)),
            50: float(price_all.quantile(0.50)),
            75: float(price_all.quantile(0.75)),
        }
        self.freq_maps = freq_maps
        self.hour_counts = hour_counts
        self.min_timestamp = min_timestamp
        self.total_rows = total_rows

        print(f"✓ 全局统计完成：{total_rows:,} 行")
        print(f"✓ 价格分位数：{self.price_quantiles}")
        print(f"✓ 频数编码字段：{self.freq_cols}")

    def _enhance_chunk(self, chunk):
        X = chunk.copy()

        dt = pd.to_datetime(X['time_stamp'], unit='s', errors='coerce')
        X['hour'] = dt.dt.hour.fillna(-1).astype('int8')
        X['day_of_week'] = dt.dt.dayofweek.fillna(-1).astype('int8')
        X['is_weekend'] = (X['day_of_week'] >= 5).astype('int8')
        X['time_period'] = self._time_period(X['hour'])
        X['day_of_month'] = dt.dt.day.fillna(-1).astype('int8')
        X['month'] = dt.dt.month.fillna(-1).astype('int8')
        X['is_holiday'] = X['is_weekend'].astype('int8')
        X['time_trend'] = ((pd.to_numeric(X['time_stamp'], errors='coerce') - self.min_timestamp) / 3600).astype('float32')
        X['hour_activity'] = X['hour'].map(self.hour_counts).fillna(0).astype('int32')

        X['buy_cart_ratio'] = (X['buy_count'] / (X['cart_count'] + 1)).astype('float32')
        X['behavior_per_day'] = (X['total_behavior_count'] / (X['active_days'] + 1)).astype('float32')
        behavior_cols = ['buy_count', 'cart_count', 'fav_count', 'pv']
        X['behavior_diversity'] = (X[behavior_cols] > 0).sum(axis=1).astype('int8')

        X['total_behavior_sum'] = X[behavior_cols].sum(axis=1).astype('int32')
        X['behavior_mean'] = X[behavior_cols].mean(axis=1).astype('float32')
        X['behavior_std'] = X[behavior_cols].std(axis=1).fillna(0).astype('float32')
        X['behavior_max'] = X[behavior_cols].max(axis=1).astype('int32')

        price = X['price_winsor'] if 'price_winsor' in X.columns else X['price']
        for q, val in self.price_quantiles.items():
            X[f'price_quantile_{q}'] = (price > val).astype('int8')
        X['price_level'] = pd.cut(
            price,
            bins=[-np.inf, 100, 500, 1000, 5000, 10000, np.inf],
            labels=[0, 1, 2, 3, 4, 5],
            include_lowest=True
        ).astype('int8')
        X['price_sensitivity'] = (1 / (price + 1)).astype('float32')

        X['avg_daily_behavior'] = X['behavior_per_day'].astype('float32')
        X['behavior_density'] = (np.log1p(X['total_behavior_count']) / (X['active_days'] + 1)).astype('float32')
        X['purchase_intention'] = (
            5 * X['buy_count'] + 3 * X['cart_count'] + 2 * X['fav_count'] + X['pv']
        ).astype('int32')
        X['conversion_efficiency'] = ((X['buy_count'] + 1) / (X['pv'] + 1)).astype('float32')
        X['diversity_level'] = X['behavior_diversity'].clip(0, 4).astype('int8')

        X['price_pv_interaction'] = (X['price_log'] * np.log1p(X['pv'])).astype('float32')
        X['buy_cart_ratio_log'] = (np.log1p(X['buy_count'] + 1) / np.log1p(X['cart_count'] + 1)).astype('float32')
        X['hourly_pv_pattern'] = (X['hour'] * np.log1p(X['pv'])).astype('float32')

        for col in self.freq_cols:
            if col in X.columns:
                X[f'{col}_freq'] = X[col].map(self.freq_maps[col]).fillna(0).astype('int32')
                X[f'{col}_effect_freq'] = X[f'{col}_freq']

        X = X.replace([np.inf, -np.inf], 0).fillna(0)
        return self._reduce_memory_usage(X)

    def create_enhanced_features(self):
        print("\n" + "=" * 80)
        print("步骤 2: 分块生成增强特征 X_enhanced.csv")
        print("=" * 80)

        if self.enhanced_path.exists():
            self.enhanced_path.unlink()

        first_chunk = True
        total_rows = 0
        for chunk_idx, chunk in enumerate(pd.read_csv(self.x_path, chunksize=self.chunk_size), 1):
            enhanced = self._enhance_chunk(chunk)
            enhanced.to_csv(
                self.enhanced_path,
                mode='w' if first_chunk else 'a',
                header=first_chunk,
                index=False,
                encoding='utf-8-sig'
            )
            first_chunk = False
            total_rows += len(enhanced)
            self.feature_cols = list(enhanced.columns)

            if chunk_idx % 5 == 0:
                print(f"  已写入 {total_rows:,} 行增强特征...")

        feature_list_path = self.data_dir / 'enhanced_feature_columns.txt'
        with open(feature_list_path, 'w', encoding='utf-8') as f:
            for i, col in enumerate(self.feature_cols, 1):
                f.write(f"{i}. {col}\n")

        optimized_list_path = self.data_dir / 'optimized_feature_columns_fixed.txt'
        with open(optimized_list_path, 'w', encoding='utf-8') as f:
            for i, col in enumerate(self.feature_cols, 1):
                f.write(f"{i}. {col}\n")

        print(f"✓ 增强特征完成：{total_rows:,} 行 × {len(self.feature_cols)} 列")
        print(f"✓ 已保存：{self.enhanced_path}")
        print(f"✓ 已保存：{feature_list_path}")

    def split_sampled_dataset(self):
        print("\n" + "=" * 80)
        print("步骤 3: 从全量增强特征中抽样划分 train/val")
        print("=" * 80)

        y_all = pd.read_csv(self.y_path)['label'].astype('int8')
        total_rows = len(y_all)
        sample_prob = min(1.0, self.train_sample_size / total_rows)
        rng = np.random.default_rng(self.random_state)

        paths = {
            'X_train': self.split_dir / 'X_train.csv',
            'X_val': self.split_dir / 'X_val.csv',
            'y_train': self.split_dir / 'y_train.csv',
            'y_val': self.split_dir / 'y_val.csv',
        }
        for path in paths.values():
            if path.exists():
                path.unlink()

        first_train = True
        first_val = True
        start = 0
        train_rows = 0
        val_rows = 0

        for chunk_idx, x_chunk in enumerate(pd.read_csv(self.enhanced_path, chunksize=self.chunk_size), 1):
            end = start + len(x_chunk)
            y_chunk = y_all.iloc[start:end].reset_index(drop=True)
            start = end

            sampled_mask = rng.random(len(x_chunk)) < sample_prob
            val_mask = rng.random(len(x_chunk)) < 0.2
            train_mask = sampled_mask & ~val_mask
            valid_mask = sampled_mask & val_mask

            if train_mask.any():
                x_train = x_chunk.loc[train_mask]
                y_train = y_chunk.loc[train_mask].to_frame('label')
                x_train.to_csv(paths['X_train'], mode='w' if first_train else 'a', header=first_train, index=False)
                y_train.to_csv(paths['y_train'], mode='w' if first_train else 'a', header=first_train, index=False)
                first_train = False
                train_rows += len(x_train)

            if valid_mask.any():
                x_val = x_chunk.loc[valid_mask]
                y_val = y_chunk.loc[valid_mask].to_frame('label')
                x_val.to_csv(paths['X_val'], mode='w' if first_val else 'a', header=first_val, index=False)
                y_val.to_csv(paths['y_val'], mode='w' if first_val else 'a', header=first_val, index=False)
                first_val = False
                val_rows += len(x_val)

            if chunk_idx % 5 == 0:
                print(f"  已扫描 {start:,} 行，训练样本 {train_rows:,}，验证样本 {val_rows:,}...")

        split_meta = {
            'source_rows': total_rows,
            'sample_probability': sample_prob,
            'train_rows': train_rows,
            'val_rows': val_rows,
            'random_state': self.random_state,
            'note': '从全量增强特征中随机抽样，再按 80/20 划分。'
        }
        with open(self.split_dir / 'split_meta.json', 'w', encoding='utf-8') as f:
            json.dump(split_meta, f, ensure_ascii=False, indent=2)

        print(f"✓ 划分完成：训练集 {train_rows:,}，验证集 {val_rows:,}")
        print(f"✓ 抽样比例：{sample_prob:.4%}")

    def train_xgboost_model(self):
        print("\n" + "=" * 80)
        print("步骤 4: 训练 XGBoost 基线模型")
        print("=" * 80)

        X_train = pd.read_csv(self.split_dir / 'X_train.csv')
        y_train = pd.read_csv(self.split_dir / 'y_train.csv')['label']
        X_val = pd.read_csv(self.split_dir / 'X_val.csv')
        y_val = pd.read_csv(self.split_dir / 'y_val.csv')['label']

        X_train = self._reduce_memory_usage(X_train)
        X_val = self._reduce_memory_usage(X_val)
        scale_pos_weight = (y_train == 0).sum() / max((y_train == 1).sum(), 1)

        print(f"训练集：{len(X_train):,}，验证集：{len(X_val):,}，特征数：{X_train.shape[1]}")
        print(f"训练集点击率：{y_train.mean():.4%}，验证集点击率：{y_val.mean():.4%}")

        model = xgb.XGBClassifier(
            n_estimators=260,
            max_depth=5,
            learning_rate=0.05,
            subsample=0.85,
            colsample_bytree=0.85,
            min_child_weight=5,
            reg_alpha=1.0,
            reg_lambda=2.0,
            scale_pos_weight=scale_pos_weight,
            random_state=self.random_state,
            eval_metric='auc',
            tree_method='hist',
            n_jobs=-1
        )
        model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)

        y_pred_proba = model.predict_proba(X_val)[:, 1]
        y_pred = (y_pred_proba >= 0.5).astype(int)
        metrics = {
            'auc': float(roc_auc_score(y_val, y_pred_proba)),
            'accuracy': float(accuracy_score(y_val, y_pred)),
            'precision': float(precision_score(y_val, y_pred, zero_division=0)),
            'recall': float(recall_score(y_val, y_pred, zero_division=0)),
            'f1': float(f1_score(y_val, y_pred, zero_division=0)),
            'train_rows': int(len(X_train)),
            'val_rows': int(len(X_val)),
            'feature_count': int(X_train.shape[1]),
            'scale_pos_weight': float(scale_pos_weight),
        }

        model_path = self.models_dir / 'best_bayesian_model.pkl'
        metrics_path = self.models_dir / 'evaluation_results.json'
        report_path = self.models_dir / 'evaluation_report.txt'
        joblib.dump(model, model_path)
        with open(metrics_path, 'w', encoding='utf-8') as f:
            json.dump({'xgboost_full_feature_sampled': metrics}, f, ensure_ascii=False, indent=2)
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("XGBoost 全量特征抽样训练结果\n")
            f.write("=" * 60 + "\n")
            for key, value in metrics.items():
                f.write(f"{key}: {value}\n")

        print("✓ 模型训练完成")
        print(f"  验证集 AUC: {metrics['auc']:.6f}")
        print(f"  F1: {metrics['f1']:.6f}")
        print(f"✓ 模型已保存：{model_path}")
        print(f"✓ 指标已保存：{metrics_path}")

    def run(self, skip_features=False, skip_split=False, skip_train=False):
        if not skip_features:
            self.analyze_global_statistics()
            self.create_enhanced_features()
        if not skip_split:
            self.split_sampled_dataset()
        if not skip_train:
            self.train_xgboost_model()


def main():
    parser = argparse.ArgumentParser(description='全量特征增强与模型训练流程')
    parser.add_argument('--chunk-size', type=int, default=500000)
    parser.add_argument('--train-sample-size', type=int, default=1000000)
    parser.add_argument('--skip-features', action='store_true')
    parser.add_argument('--skip-split', action='store_true')
    parser.add_argument('--skip-train', action='store_true')
    args = parser.parse_args()

    pipeline = FullFeatureTrainPipeline(
        chunk_size=args.chunk_size,
        train_sample_size=args.train_sample_size
    )
    pipeline.run(
        skip_features=args.skip_features,
        skip_split=args.skip_split,
        skip_train=args.skip_train
    )


if __name__ == "__main__":
    main()
