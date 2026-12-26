# -*- coding: utf-8 -*-
"""
模型性能评估模块 - 展示模型性能指标和对比分析
"""

import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, Tuple, List
import joblib

class ModelPerformanceEvaluator:
    """模型性能评估器"""
    
    def __init__(self):
        """初始化评估器"""
        self.model_comparison_data = None
        self._load_comparison_data()
    
    def _load_comparison_data(self):
        """加载模型对比数据"""
        try:
            self.model_comparison_data = pd.read_csv('Step4_Model_Comparison.csv')
            # 按测试集准确率降序排序
            if 'test_acc' in self.model_comparison_data.columns:
                self.model_comparison_data = self.model_comparison_data.sort_values('test_acc', ascending=False).reset_index(drop=True)
            print("✓ 模型对比数据已加载")
        except Exception as e:
            print(f"⚠ 模型对比数据加载失败：{str(e)}")
    
    def get_model_metrics(self) -> pd.DataFrame:
        """获取所有模型的性能指标"""
        return self.model_comparison_data
    
    def plot_accuracy_comparison(self) -> go.Figure:
        """绘制准确率对比图"""
        if self.model_comparison_data is None:
            return None
        
        fig = go.Figure(data=[
            go.Bar(
                x=self.model_comparison_data['model'],
                y=self.model_comparison_data['test_acc'],
                text=self.model_comparison_data['test_acc'].round(4),
                texttemplate='%{text:.2%}',
                textposition='outside',
                marker_color='rgb(55, 83, 109)'
            )
        ])
        
        fig.update_layout(
            title='模型测试集准确率对比',
            xaxis_title='模型',
            yaxis_title='准确率',
            yaxis_tickformat='.0%',
            height=500
        )
        
        return fig
    
    def plot_f1_comparison(self) -> go.Figure:
        """绘制 F1 分数对比图"""
        if self.model_comparison_data is None:
            return None
        
        fig = go.Figure(data=[
            go.Bar(
                x=self.model_comparison_data['model'],
                y=self.model_comparison_data['test_f1'],
                text=self.model_comparison_data['test_f1'].round(4),
                texttemplate='%{text:.2%}',
                textposition='outside',
                marker_color='rgb(26, 118, 255)'
            )
        ])
        
        fig.update_layout(
            title='模型测试集 F1 分数对比',
            xaxis_title='模型',
            yaxis_title='F1 分数',
            yaxis_tickformat='.0%',
            height=500
        )
        
        return fig
    
    def plot_precision_recall_comparison(self) -> go.Figure:
        """绘制精确率和召回率对比图"""
        if self.model_comparison_data is None:
            return None
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='精确率',
            x=self.model_comparison_data['model'],
            y=self.model_comparison_data['test_pre'],
            marker_color='rgb(102, 197, 204)',
            text=self.model_comparison_data['test_pre'].round(4),
            texttemplate='%{text:.2%}'
        ))
        
        fig.add_trace(go.Bar(
            name='召回率',
            x=self.model_comparison_data['model'],
            y=self.model_comparison_data['test_rec'],
            marker_color='rgb(246, 173, 85)',
            text=self.model_comparison_data['test_rec'].round(4),
            texttemplate='%{text:.2%}'
        ))
        
        fig.update_layout(
            title='模型测试集精确率与召回率对比',
            xaxis_title='模型',
            yaxis_title='分数',
            yaxis_tickformat='.0%',
            barmode='group',
            height=500,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        return fig
    
    def create_radar_chart(self) -> go.Figure:
        """创建雷达图展示多维度性能"""
        if self.model_comparison_data is None:
            return None
        
        # 选择最佳模型（假设第一行是最佳模型）
        best_model = self.model_comparison_data.iloc[0]
        
        categories = ['测试准确率', '测试精确率', '测试召回率', '测试 F1 分数']
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=[
                best_model['test_acc'],
                best_model['test_pre'],
                best_model['test_rec'],
                best_model['test_f1']
            ],
            theta=categories,
            fill='toself',
            name=best_model['model']
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1],
                    tickformat='.0%'
                )),
            showlegend=True,
            title=f'{best_model["model"]} 性能雷达图',
            height=500
        )
        
        return fig


def load_and_evaluate_model(model_path='Step4_Best_Model_SVM.pkl',
                           vectorizer_path='Step4_TFIDF_Vectorizer.pkl',
                           test_data_path='Step4_Test_Set.csv'):
    """
    加载模型并在测试集上评估
    
    Returns:
        dict: 性能指标字典
        go.Figure: 混淆图
    """
    try:
        # 加载模型
        model = joblib.load(model_path)
        
        vectorizer = joblib.load(vectorizer_path)
        
        # 加载测试数据
        test_df = pd.read_csv(test_data_path)
        
        # 向量化
        X_test = vectorizer.transform(test_df['tokenized_content'])
        y_test = test_df['sentiment_label']
        
        # 预测
        y_pred = model.predict(X_test)
        
        # 计算指标
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, average='weighted'),
            'recall': recall_score(y_test, y_pred, average='weighted'),
            'f1_score': f1_score(y_test, y_pred, average='weighted')
        }
        
        # 混淆矩阵
        cm = confusion_matrix(y_test, y_pred)
        
        # 绘制混淆图
        fig = go.Figure(data=go.Heatmap(
            z=cm,
            x=['负面', '中性', '正面'],
            y=['负面', '中性', '正面'],
            colorscale='Blues',
            text=cm,
            texttemplate='%{text}',
            textfont={"size": 20}
        ))
        
        fig.update_layout(
            title='混淆矩阵',
            xaxis_title='预测标签',
            yaxis_title='真实标签',
            height=500
        )
        
        # 分类报告
        report = classification_report(y_test, y_pred, output_dict=True)
        
        return metrics, fig, report
    
    except Exception as e:
        print(f"✗ 模型评估失败：{str(e)}")
        return None, None, None


def generate_performance_summary(metrics: Dict) -> str:
    """生成性能总结文本"""
    if not metrics:
        return "暂无性能数据"
    
    summary = []
    summary.append(f"**综合性能指标**\n")
    summary.append(f"- 📊 **准确率**: {metrics['accuracy']:.2%}")
    summary.append(f"- 🎯 **精确率**: {metrics['precision']:.2%}")
    summary.append(f"- 📈 **召回率**: {metrics['recall']:.2%}")
    summary.append(f"- ⭐ **F1 分数**: {metrics['f1_score']:.2%}")
    
    return '\n'.join(summary)
