"""
垃圾邮件分类系统 - 可视化增强模块
包含模型性能对比、混淆矩阵、ROC 曲线、特征重要性等高级可视化
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from sklearn.metrics import confusion_matrix, classification_report, roc_curve, auc, precision_recall_curve
from sklearn.ensemble import RandomForestClassifier
import json
import os
from pathlib import Path

# 配置 matplotlib 中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei', 'DejaVu Sans']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

def show_model_comparison():
    """显示多个模型的性能对比"""
    st.subheader("📊 模型性能对比")
    
    # 尝试加载所有模型的元数据
    metadata_file = "models/model_metadata.json"
    
    if os.path.exists(metadata_file):
        with open(metadata_file, 'r', encoding='utf-8') as f:
            all_metadata = json.load(f)
        
        models_perf = all_metadata.get('models_performance', {})
        best_model = all_metadata.get('best_model', {})
        
        # 创建性能对比表格
        df_perf = pd.DataFrame([
            {
                '模型': name.replace('_', ' ').title(),
                '准确率': f"{perf['accuracy']*100:.2f}%",
                '文件': perf['file']
            }
            for name, perf in models_perf.items()
        ])
        
        # 按准确率排序
        df_perf = df_perf.sort_values('准确率', ascending=False)
        st.dataframe(df_perf, width="stretch", hide_index=True)
        
        # 性能对比条形图
        col1, col2 = st.columns(2)
        
        with col1:
            model_names = [name.replace('_', ' ').title() for name in models_perf.keys()]
            accuracies = [perf['accuracy'] * 100 for perf in models_perf.values()]
            colors = ['#FFD700' if i == 0 else '#C0C0C0' if i == 1 else '#CD7F32' if i == 2 else '#E5E5E5' 
                     for i in range(len(model_names))]
            
            fig_bar = go.Figure()
            fig_bar.add_trace(go.Bar(
                x=model_names,
                y=accuracies,
                marker_color=colors,
                text=[f'{acc:.2f}%' for acc in accuracies],
                textposition='auto'
            ))
            
            fig_bar.update_layout(
                title='🏆 模型准确率对比',
                xaxis_title='模型',
                yaxis_title='准确率 (%)',
                yaxis_range=[min(accuracies) - 5, 100],
                showlegend=False
            )
            
            st.plotly_chart(fig_bar, use_container_width=True)
        
        with col2:
            # 训练信息
            st.markdown("**📊 训练信息**")
            st.write(f"""
            - **总样本数**: {all_metadata.get('total_samples', 0):,}
            - **训练集**: {all_metadata.get('train_samples', 0):,}
            - **测试集**: {all_metadata.get('test_samples', 0):,}
            - **特征数**: {all_metadata.get('vectorizer', {}).get('max_features', 500)}
            """)
            
            st.markdown("**🔧 特征工程**")
            vectorizer_info = all_metadata.get('vectorizer', {})
            st.write(f"""
            - **向量化方法**: TF-IDF
            - **N-gram 范围**: {vectorizer_info.get('ngram_range', [1, 2])}
            - **最小文档频率**: {vectorizer_info.get('min_df', 5)}
            - **最大文档频率**: {vectorizer_info.get('max_df', 0.9)}
            """)
        
        # 显示最佳模型信息
        if best_model:
            st.success(f"""
            **🏅 最佳模型**: {best_model.get('name', 'N/A').replace('_', ' ').title()}
            
            - **准确率**: {best_model.get('accuracy', 0)*100:.2f}%
            - **训练日期**: {all_metadata.get('training_date', 'N/A')[:19]}
            """)
    
    else:
        st.info("⚠️ 未找到模型对比数据，请先运行 step6_quick_train_all_models.py")

def show_confusion_matrix_viz():
    """显示混淆矩阵可视化"""
    st.subheader("🎯 混淆矩阵分析")
    
    # 模型选择器
    model_options = {
        'random_forest': '随机森林',
        'logistic_regression': '逻辑回归',
        'linear_svm': '线性 SVM',
        'naive_bayes': '朴素贝叶斯'
    }
    
    selected_model_key = st.selectbox(
        "选择要分析的模型",
        options=list(model_options.keys()),
        format_func=lambda x: model_options[x],
        index=0,
        key=""
    )
    
    # 加载数据和模型
    try:
        data_file = "data/email_for_modeling_enhanced.csv"
        if not os.path.exists(data_file):
            st.error("数据文件不存在")
            return
        
        df = pd.read_csv(data_file, encoding='utf-8-sig')
        
        # 加载向量化器和选中的模型
        vectorizer_path = "models/tfidf_vectorizer.pkl"
        model_path = f"models/spam_classifier_{selected_model_key}.pkl"
        
        if not (os.path.exists(vectorizer_path) and os.path.exists(model_path)):
            st.error(f"模型文件不存在：{model_path}")
            return
        
        vectorizer = joblib.load(vectorizer_path)
        model = joblib.load(model_path)
        
        # 加载卡方特征选择器
        chi2_path = "models/chi2_selector.pkl"
        if os.path.exists(chi2_path):
            chi2_selector = joblib.load(chi2_path)
        else:
            chi2_selector = None
            st.warning("⚠️ 未找到卡方特征选择器")
        
        # 准备测试数据
        from sklearn.model_selection import train_test_split
        X = df['processed_text'].fillna('').astype(str)
        y = df['label']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        X_test_tfidf = vectorizer.transform(X_test)
        
        # 应用卡方特征选择
        if chi2_selector is not None:
            X_test_chi2 = chi2_selector.transform(X_test_tfidf)
        else:
            X_test_chi2 = X_test_tfidf
        
        # 预测
        y_pred = model.predict(X_test_chi2)
        
        # 计算混淆矩阵
        cm = confusion_matrix(y_test, y_pred)
        
        # 可视化
        col1, col2 = st.columns(2)
        
        with col1:
            fig, ax = plt.subplots(figsize=(8, 6))
            im = ax.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
            plt.colorbar(im)
            
            classes = ['正常邮件 (0)', '垃圾邮件 (1)']
            tick_marks = np.arange(2)
            plt.xticks(tick_marks, classes, rotation=45)
            plt.yticks(tick_marks, classes)
            
            # 添加数值标签
            thresh = cm.max() / 2.
            for i in range(2):
                for j in range(2):
                    plt.text(j, i, f'{cm[i, j]}', 
                            ha="center", va="center",
                            color="white" if cm[i, j] > thresh else "black",
                            fontsize=20, fontweight='bold')
            
            plt.xlabel('预测标签', fontsize=12, fontweight='bold')
            plt.ylabel('真实标签', fontsize=12, fontweight='bold')
            plt.title('混淆矩阵', fontsize=14, fontweight='bold')
            plt.tight_layout()
            
            st.pyplot(fig)
        
        with col2:
            # 计算各项指标
            cm_flat = cm.ravel()
            
            # 确保是二分类问题
            if len(cm_flat) == 4:
                tn, fp, fn, tp = cm_flat
            else:
                # 如果形状不对，手动提取
                tn = cm[0, 0] if cm.shape[0] > 0 and cm.shape[1] > 0 else 0
                fp = cm[0, 1] if cm.shape[0] > 0 and cm.shape[1] > 1 else 0
                fn = cm[1, 0] if cm.shape[0] > 1 and cm.shape[1] > 0 else 0
                tp = cm[1, 1] if cm.shape[0] > 1 and cm.shape[1] > 1 else 0
            
            accuracy = (tp + tn) / (tp + tn + fp + fn) if (tp + tn + fp + fn) > 0 else 0
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0
            f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
            
            st.markdown("**📊 性能指标**")
            st.metric("准确率 (Accuracy)", f"{accuracy*100:.2f}%", 
                     delta=f"{accuracy*100:.2f}%")
            st.metric("精确率 (Precision)", f"{precision:.4f}",
                     delta=f"{precision*100:.2f}%")
            st.metric("召回率 (Recall)", f"{recall:.4f}",
                     delta=f"{recall*100:.2f}%")
            st.metric("F1 分数", f"{f1:.4f}",
                     delta=f"{f1*100:.2f}%")
            
            st.markdown("---")
            st.markdown("**📈 详细统计**")
            st.write(f"""
            - **真阴性 (TN)**: {tn:,} - 正常邮件正确识别
            - **假阳性 (FP)**: {fp:,} - 正常邮件误判为垃圾
            - **假阴性 (FN)**: {fn:,} - 垃圾邮件漏网
            - **真阳性 (TP)**: {tp:,} - 垃圾邮件正确识别
            """)
    
    except Exception as e:
        st.error(f"分析失败：{str(e)}")

def show_roc_curve():
    """显示 ROC 曲线和 AUC 值"""
    st.subheader("📈 ROC 曲线与 AUC 分析")
    
    # 模型选择器
    model_options = {
        'random_forest': '随机森林',
        'logistic_regression': '逻辑回归',
        'linear_svm': '线性 SVM',
        'naive_bayes': '朴素贝叶斯'
    }
    
    selected_model_key = st.selectbox(
        "选择要分析的模型",
        options=list(model_options.keys()),
        format_func=lambda x: model_options[x],
        index=0,
        key=""
    )
    
    try:
        # 加载数据和模型
        data_file = "data/email_for_modeling_enhanced.csv"
        if not os.path.exists(data_file):
            st.error("数据文件不存在")
            return
        
        df = pd.read_csv(data_file, encoding='utf-8-sig')
        
        vectorizer_path = "models/tfidf_vectorizer.pkl"
        model_path = f"models/spam_classifier_{selected_model_key}.pkl"
        
        if not (os.path.exists(vectorizer_path) and os.path.exists(model_path)):
            st.error(f"模型文件不存在：{model_path}")
            return
        
        vectorizer = joblib.load(vectorizer_path)
        model = joblib.load(model_path)
        
        # 加载卡方特征选择器
        chi2_path = "models/chi2_selector.pkl"
        if os.path.exists(chi2_path):
            chi2_selector = joblib.load(chi2_path)
        else:
            chi2_selector = None
            st.warning("⚠️ 未找到卡方特征选择器")
        
        # 准备数据
        from sklearn.model_selection import train_test_split
        X = df['processed_text'].fillna('').astype(str)
        y = df['label']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        X_test_tfidf = vectorizer.transform(X_test)
        
        # 应用卡方特征选择
        if chi2_selector is not None:
            X_test_chi2 = chi2_selector.transform(X_test_tfidf)
        else:
            X_test_chi2 = X_test_tfidf
        
        # 获取预测概率
        if hasattr(model, 'predict_proba'):
            y_prob = model.predict_proba(X_test_chi2)[:, 1]
        else:
            # 对于没有 predict_proba 的模型，使用决策函数
            y_scores = model.decision_function(X_test_chi2)
            y_prob = (y_scores - y_scores.min()) / (y_scores.max() - y_scores.min())
        
        # 计算 ROC 曲线
        try:
            fpr, tpr, thresholds = roc_curve(y_test, y_prob)
            roc_auc = auc(fpr, tpr)
        except Exception as e:
            st.error(f"ROC 曲线计算失败：{str(e)}")
            return
        
        # 绘制 ROC 曲线
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=fpr,
            y=tpr,
            mode='lines',
            name=f'ROC 曲线 (AUC = {roc_auc:.4f})',
            line=dict(color='#FF6B6B', width=3),
            fill='tozeroy'
        ))
        
        # 添加对角线
        fig.add_trace(go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode='lines',
            name='随机猜测',
            line=dict(color='gray', width=2, dash='dash')
        ))
        
        fig.update_layout(
            title='📈 ROC 曲线',
            xaxis_title='假阳性率 (FPR)',
            yaxis_title='真阳性率 (TPR)',
            width=700,
            height=600,
            showlegend=True
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 显示 AUC 解释
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🎯 AUC 值解读**")
            if roc_auc >= 0.95:
                st.success(f"AUC = {roc_auc:.4f} - 优秀! ⭐⭐⭐⭐⭐")
            elif roc_auc >= 0.90:
                st.success(f"AUC = {roc_auc:.4f} - 良好 ⭐⭐⭐⭐")
            elif roc_auc >= 0.80:
                st.info(f"AUC = {roc_auc:.4f} - 中等 ⭐⭐⭐")
            else:
                st.warning(f"AUC = {roc_auc:.4f} - 需改进 ⭐⭐")
        
        with col2:
            # 找到最佳阈值
            optimal_idx = np.argmax(tpr - fpr)
            optimal_threshold = thresholds[optimal_idx]
            
            st.markdown("**⚙️ 最佳阈值**")
            st.info(f"最佳分类阈值：{optimal_threshold:.4f}")
            st.write(f"此时 TPR={tpr[optimal_idx]:.4f}, FPR={fpr[optimal_idx]:.4f}")
        
        # Precision-Recall 曲线
        st.markdown("---")
        st.subheader("Precision-Recall 曲线")
        
        try:
            precision, recall, pr_thresholds = precision_recall_curve(y_test, y_prob)
        except Exception as e:
            st.warning(f"P-R 曲线计算失败：{str(e)}")
            return
        
        fig_pr = go.Figure()
        fig_pr.add_trace(go.Scatter(
            x=recall,
            y=precision,
            mode='lines',
            name=f'P-R 曲线',
            line=dict(color='#36D1DC', width=3)
        ))
        
        fig_pr.update_layout(
            title='Precision-Recall 曲线',
            xaxis_title='召回率 (Recall)',
            yaxis_title='精确率 (Precision)',
            width=700,
            height=600
        )
        
        st.plotly_chart(fig_pr, use_container_width=True)
    
    except Exception as e:
        st.error(f"分析失败：{str(e)}")

def show_feature_importance():
    """显示特征重要性（适用于所有模型）"""
    st.subheader("🔍 特征重要性分析")
    
    # 模型选择器
    model_options = {
        'random_forest': '随机森林',
        'logistic_regression': '逻辑回归',
        'linear_svm': '线性 SVM',
        'naive_bayes': '朴素贝叶斯'
    }
    
    selected_model_key = st.selectbox(
        "选择要分析的模型",
        options=list(model_options.keys()),
        format_func=lambda x: model_options[x],
        index=0,
        key=""
    )
    
    try:
        # 加载模型
        model_path = f"models/spam_classifier_{selected_model_key}.pkl"
        vectorizer_path = "models/tfidf_vectorizer.pkl"
        
        if not (os.path.exists(model_path) and os.path.exists(vectorizer_path)):
            st.error(f"模型文件不存在：{model_path}")
            return
        
        model = joblib.load(model_path)
        vectorizer = joblib.load(vectorizer_path)
        
        # 获取特征名
        feature_names = vectorizer.get_feature_names_out()
        
        # 根据模型类型计算特征重要性
        importances = None
        method_used = ""
        
        if hasattr(model, 'feature_importances_'):
            # 随机森林使用原生特征重要性
            importances = model.feature_importances_
            method_used = "基尼不纯度减少量"
        elif hasattr(model, 'coef_'):
            # 逻辑回归和 SVM 使用系数绝对值
            importances = np.abs(model.coef_[0])
            method_used = "系数绝对值"
        elif hasattr(model, 'feature_log_prob_'):
            # 朴素贝叶斯使用对数概率差
            importances = np.abs(model.feature_log_prob_[1] - model.feature_log_prob_[0])
            method_used = "对数概率差"
        
        if importances is not None:
            # 排序并取前 20 个
            indices = np.argsort(importances)[::-1][:20]
            
            # 创建 DataFrame
            df_importance = pd.DataFrame({
                '特征': [feature_names[i] for i in indices],
                '重要性': [importances[i] for i in indices]
            })
            
            # 可视化
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=df_importance['重要性'],
                y=df_importance['特征'],
                orientation='h',
                marker_color='#FF6B6B',
                opacity=0.7
            ))
            
            fig.update_layout(
                title=f'📊 Top 20 重要特征 ({model_options[selected_model_key]} - {method_used})',
                xaxis_title='重要性得分',
                yaxis_title='特征词',
                height=600,
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # 显示详细信息
            with st.expander("📋 查看完整特征重要性列表"):
                st.dataframe(df_importance, width="stretch", hide_index=True)
            
            # 分析
            st.markdown("**💡 特征分析**")
            top_features = df_importance.head(10)['特征'].tolist()
            st.write(f"**最重要的 10 个特征词**: {', '.join(top_features)}")
            st.info(f"""
            这些特征词对模型预测的贡献最大（基于{method_used}）。
            - 如果特征是垃圾邮件相关词汇（如 'free', 'winner', 'click'），说明模型正确学习了垃圾邮件模式
            - 如果特征是正常邮件词汇（如 'meeting', 'project', 'team'），说明模型能区分正常邮件
            """)
        else:
            st.info(f"当前模型不支持特征重要性分析")
    
    except Exception as e:
        st.error(f"分析失败：{str(e)}")

def show_training_progress():
    """显示训练进度和模型信息"""
    st.subheader("📈 训练信息与模型统计")
    
    # 尝试加载最新的训练报告
    report_file = "models/model_training_report.txt"
    partition_file = "models/data_partition_info.json"
    
    if os.path.exists(partition_file):
        with open(partition_file, 'r', encoding='utf-8') as f:
            partition_info = json.load(f)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("训练集大小", f"{partition_info.get('train_size', 0):,}")
        
        with col2:
            st.metric("验证集大小", f"{partition_info.get('val_size', 0):,}")
        
        with col3:
            st.metric("测试集大小", f"{partition_info.get('test_size', 0):,}")
        
        # 加载所有模型的元数据
        st.markdown("**🏆 模型性能排名**")
        
        model_files = {
            '逻辑回归': 'models/logistic_regression_metadata.json',
            '线性 SVM': 'models/linear_svm_metadata.json',
            '随机森林': 'models/random_forest_metadata.json',
            '朴素贝叶斯': 'models/naive_bayes_metadata.json'
        }
        
        models_perf = []
        for model_name, model_file in model_files.items():
            if os.path.exists(model_file):
                with open(model_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                    models_perf.append({
                        'name': model_name,
                        'accuracy': metadata.get('test_accuracy', 0),
                        'precision': metadata.get('precision', 0),
                        'recall': metadata.get('recall', 0),
                        'f1': metadata.get('f1', 0),
                        'metadata': metadata
                    })
        
        # 按准确率排序
        models_perf.sort(key=lambda x: x['accuracy'], reverse=True)
        
        for rank, model in enumerate(models_perf, 1):
            marker = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else ""
            accuracy_pct = model['accuracy'] * 100
            st.info(f"{rank}. {marker} **{model['name']}**: {accuracy_pct:.2f}%")
        
        # 特征工程信息
        st.markdown("**🔧 特征工程配置**")
        if models_perf:
            best_model_metadata = models_perf[0]['metadata']
            features_info = best_model_metadata.get('features', {})
            st.write(f"""
            - **向量化方法**: TF-IDF
            - **最大特征数**: {features_info.get('max_features', 500)}
            - **N-gram 范围**: {features_info.get('ngram_range', [1, 1])}
            - **最小文档频率**: {features_info.get('min_df', 3)}
            - **最大文档频率**: 90%
            - **子线性 TF**: {'是' if features_info.get('sublinear_tf', True) else '否'}
            - **卡方特征选择**: {features_info.get('chi2_features', 300)} 维
            """)
        
        # 训练日期
        training_date = best_model_metadata.get('training_date', '未知') if models_perf else '未知'
        st.caption(f"最后更新时间：{training_date[:19] if training_date else 'N/A'}")
        
        # 查看详细报告按钮
        if os.path.exists(report_file):
            with open(report_file, 'r', encoding='utf-8') as f:
                report_content = f.read()
            
            with st.expander("📄 查看完整训练报告"):
                st.text(report_content)
    
    else:
        st.info("⚠️ 未找到训练元数据")

def main():
    """主函数 - 可视化增强页面"""
    st.markdown('<h1 style="text-align:center;">📊 可视化增强</h1>', unsafe_allow_html=True)
    st.markdown("展示模型性能对比、混淆矩阵、ROC 曲线、特征重要性等高级可视化")
    
    # 选项卡式布局
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🏆 模型对比",
        "🎯 混淆矩阵",
        "📈 ROC 曲线",
        "🔍 特征重要性",
        "📊 训练分析"
    ])
    
    with tab1:
        show_model_comparison()
    
    with tab2:
        show_confusion_matrix_viz()
    
    with tab3:
        show_roc_curve()
    
    with tab4:
        show_feature_importance()
    
    with tab5:
        show_training_progress()
    
    # Footer
    st.markdown("---")
    st.info("""
    💡 **提示**: 
    - 数据来源于 `data/email_for_modeling_enhanced.csv`（63,948 条样本）
    - 模型来自 GridSearchCV 优化后的最佳模型
    - 所有评估基于 20% 的测试集（12,790 条样本）
    - **混淆矩阵、ROC 曲线、特征重要性**均支持选择不同模型进行分析
    - 特征重要性计算方法：
      - 随机森林：基尼不纯度减少量
      - 逻辑回归/SVM：系数绝对值
      - 朴素贝叶斯：对数概率差
    """)

if __name__ == "__main__":
    main()
