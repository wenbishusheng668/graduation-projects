"""
加载建模分析结果的辅助函数
"""
import os
import json
import pandas as pd
from django.conf import settings

def load_popularity_model_results():
    """加载用户关注度预测模型结果"""
    try:
        # 尝试从JSON文件加载（如果已保存）
        results_path = os.path.join(settings.BASE_DIR, 'model_results', 'popularity_results.json')
        if os.path.exists(results_path):
            with open(results_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return None
    except Exception as e:
        print(f"加载模型结果失败: {e}")
        return None


def load_sentiment_analysis_results():
    """加载情感分析结果"""
    try:
        results_path = os.path.join(settings.BASE_DIR, 'model_results', 'sentiment_results.json')
        if os.path.exists(results_path):
            with open(results_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return None
    except Exception as e:
        print(f"加载情感分析结果失败: {e}")
        return None


def get_top_factors(limit=10):
    """获取Top影响因素"""
    results = load_popularity_model_results()
    if results and 'feature_importance' in results:
        # JSON中存储的是 [[feature, importance], ...] 格式
        # 需要转换为 [{'特征': feature, '重要性': importance}, ...] 格式
        importance_list = results['feature_importance']
        importance_df = pd.DataFrame(
            importance_list,
            columns=['特征', '重要性']
        )
        importance_df = importance_df.sort_values('重要性', ascending=False)
        return importance_df.head(limit).to_dict('records')
    return []


def get_model_comparison():
    """获取模型对比结果"""
    results = load_popularity_model_results()
    if results and 'model_comparison' in results:
        return results['model_comparison']
    return []


def get_brand_ranking(limit=10):
    """获取品牌热度排名"""
    results = load_popularity_model_results()
    if results and 'brand_ranking' in results:
        return results['brand_ranking'][:limit]
    return []


def get_price_range_distribution():
    """获取价格区间分布"""
    results = load_popularity_model_results()
    if results and 'price_range_distribution' in results:
        return results['price_range_distribution']
    return []


def get_sentiment_summary():
    """获取情感分析摘要"""
    results = load_sentiment_analysis_results()
    if results:
        return {
            'total_comments': results.get('total_comments', 0),
            'positive_ratio': results.get('positive_ratio', 0),
            'neutral_ratio': results.get('neutral_ratio', 0),
            'negative_ratio': results.get('negative_ratio', 0),
            'avg_sentiment': results.get('avg_sentiment', 0.5),
            'top_keywords': results.get('top_keywords', [])[:20],
        }
    return {}


def get_car_type_ranking(limit=10):
    """获取车型类别排名"""
    results = load_popularity_model_results()
    if results and 'car_type_ranking' in results:
        return results['car_type_ranking'][:limit]
    return []
