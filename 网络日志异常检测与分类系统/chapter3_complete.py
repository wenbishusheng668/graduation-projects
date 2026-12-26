"""
第 3 章 基于攻击行为分析的专属特征构建 - 完整流程
"""

import subprocess
import os
from loguru import logger
import warnings
warnings.filterwarnings('ignore')

logger.add("chapter3_full_process.log", rotation="1 MB", retention="7 days")


def run_script(script_name, description):
    """运行脚本"""
    print("\n" + "="*80)
    print(f"执行 : {description}")
    print("="*80)
    
    try:
        result = subprocess.run(['python', script_name], 
                              capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print(f"✓ {description} 完成!")
            logger.info(f"{description} 成功完成")
            return True
        else:
            print(f"❌ {description} 失败!")
            print(f"错误信息 : {result.stderr}")
            logger.error(f"{description} 失败 : {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 执行出错 : {str(e)}")
        logger.error(f"执行 {script_name} 出错 : {str(e)}")
        return False


def main():
    """主函数"""
    print("\n" + "="*80)
    print("第三章 基于攻击行为分析的专属特征构建 - 完整流程")
    print("="*80)
    
    # 创建必要的目录
    os.makedirs('figures', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    # 定义执行步骤
    steps = [
        ("chapter3_1_preprocessing.py", "3.1 节 - 数据集与预处理"),
        ("chapter3_2_original_features.py", "3.2 节 - 原始特征分析"),
        ("chapter3_3_custom_features.py", "3.3 节 - 基于攻击行为的专属特征构建"),
        ("chapter3_4_feature_selection.py", "3.4-3.5 节 - 特征选择与优化、有效性验证")
    ]
    
    results = []
    
    for script, desc in steps:
        success = run_script(script, desc)
        results.append((desc, success))
        
        if not success:
            print(f"\n⚠️  流程中断，请检查错误!")
            break
    
    # 生成总结报告
    print("\n" + "="*80)
    print("执行结果汇总")
    print("="*80)
    
    for desc, success in results:
        status = "✓ 成功" if success else "❌ 失败"
        print(f"{status} : {desc}")
    
    all_success = all(success for _, success in results)
    
    if all_success:
        print("\n" + "="*80)
        print("🎉 第三章 所有内容 完成 !")
        print("="*80)
        
        print("\n生成的主要文件:")
        print("\n【数据文件】")
        print("  data/label_distribution.csv          - 标签分布数据")
        print("  data/train_processed.csv             - 训练集 (预处理后)")
        print("  data/test_processed.csv              - 测试集 (预处理后)")
        print("  data/data_with_custom_features.csv   - 添加自定义特征的数据")
        print("  data/final_features.csv              - 最终特征子集")
        print("  data/feature_importance_mi.csv       - 互信息特征重要性")
        print("  data/feature_importance_rf.csv       - 随机森林特征重要性")
        print("  data/high_correlation_pairs.csv      - 高相关特征对")
        print("  data/custom_features_list.csv        - 自定义‬特征列表")
        
        print("\n【可视化图片】")
        print("  figures/3-1_label_distribution.png         - 标签分布图")
        print("  figures/3-2_feature_distributions.png      - 典型特征分布")
        print("  figures/3-3_correlation_heatmap.png        - 特征相关性热力图")
        print("  figures/3-4_dos_features_boxplot.png       - DoS 特征箱线图")
        print("  figures/3-5_botnet_features_boxplot.png    - 僵尸网络特征箱线图")
        print("  figures/3-6_synflood_features_boxplot.png  - SYN Flood 特征箱线图")
        print("  figures/3-7_portscan_features_boxplot.png  - 端口扫描特征箱线图")
        print("  figures/3-8_webattack_features_boxplot.png - Web 攻击特征箱线图")
        print("  figures/3-9_general_features_distribution.png - 通用特征分布")
        print("  figures/3-10_feature_reduction_corr.png    - 冗余特征剔除对比")
        print("  figures/3-11_feature_importance_mi.png     - 特征重要性排名")
        print("  figures/3-12_feature_optimization_comparison.png - 特征优化对比")
        
        print("\n【报告文件】")
        print("  data/preprocessing_report.json       - 预处理报告")
        print("  data/feature_selection_summary.json  - 特征选择总结")
        print("  chapter3_full_process.log            - 完整流程日志")
        
        print("\n论文章节结构:")
        print("  ✓ 3.1 数据集与预处理")
        print("    - 3.1.1 数据集概况")
        print("    - 3.1.2 数据清洗与预处理 (缺失值、异常值、重复值)")
        print("    - 3.1.3 标签分布与不平衡处理")
        print("    - 3.1.4 独热编码与标准化")
        print("    - 3.1.5 数据集划分")
        print("  ✓ 3.2 原始特‬征分析")
        print("    - 3.2.1 特征分布和相关性分析")
        print("    - 3.2.2 原始特征局限性")
        print("  ✓ 3.3 基于攻击行为的专属特征构建")
        print("    - 3.3.1 DoS 攻击专属特征")
        print("    - 3.3.2 僵尸网络专属特征")
        print("    - 3.3.3 SYN Flood 攻击专属特征")
        print("    - 3.3.4 端口扫描专属特征")
        print("    - 3.3.5 Web 攻击专属特征")
        print("    - 3.3.6 通用统计特征")
        print("  ✓ 3.4 特征选择与优化")
        print("    - 3.4.1 基于相关系数的冗余特征剔除")
        print("    - 3.4.2 基于互信‬息的特征重要性评估")
        print("    - 3.4.3 最终特征子集确定")
        print("  ✓ 3.5 特征有效性可视化验证")
        print("    - 3.5.1 特征分布对比分析")
        print("    - 3.5.2 特征区分度评估")
    else:
        print("\n⚠️  部分步骤失败，请查看日志和错误信息")


if __name__ == '__main__':
    main()
