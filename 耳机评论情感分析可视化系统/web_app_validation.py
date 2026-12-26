"""
Web 应用验证数据集

用途：用于手动测试 Streamlit Web 应用的情感预测功能
说明：包含典型的耳机评论样本，覆盖正面、中性、负面三种情感

使用方法：
1. 在 Web 应用的"模型预测"页面输入这些评论
2. 检查预测结果是否与标注标签一致
3. 统计准确率，验证模型性能
"""

import pandas as pd

# 创建 Web 应用验证数据集
web_test_samples = {
    # ========== 正面评论 (标签 = 2) ==========
    '正面_001': {
        'text': '这款耳机的音质非常好，佩戴舒适，性价比很高！',
        'true_label': '正面',
        'category': '音质 + 佩戴 + 性价比'
    },
    '正面_002': {
        'text': '降噪效果出色，坐地铁完全听不到外界噪音，强烈推荐！',
        'true_label': '正面',
        'category': '降噪功能'
    },
    '正面_003': {
        'text': '外观设计时尚，做工精致，续航能力强大，充一次电可以用一周。',
        'true_label': '正面',
        'category': '外观 + 续航'
    },
    '正面_004': {
        'text': '声音清晰通透，低音浑厚有力，高音明亮不刺耳，非常满意的一次购物。',
        'true_label': '正面',
        'category': '音质表现'
    },
    '正面_005': {
        'text': '蓝牙连接快速稳定，APP 功能丰富，可玩性很高，值得购买！',
        'true_label': '正面',
        'category': '连接性 + 软件'
    },
    
    # ========== 中性评论 (标签 = 1) ==========
    '中性_001': {
        'text': '耳机收到了，包装完整，物流挺快的。',
        'true_label': '中性',
        'category': '物流 + 包装'
    },
    '中性_002': {
        'text': '一分钱一分货吧，这个价格也不能要求太多。',
        'true_label': '中性',
        'category': '价格评价'
    },
    '中性_003': {
        'text': '外观还可以，音质一般般，日常使用够了。',
        'true_label': '中性',
        'category': '综合评价'
    },
    '中性_004': {
        'text': '佩戴舒适度中等，长时间戴会有点夹耳朵。',
        'true_label': '中性',
        'category': '佩戴感受'
    },
    '中性_005': {
        'text': '功能基本够用，但没有特别出彩的地方。',
        'true_label': '中性',
        'category': '功能评价'
    },
    
    # ========== 负面评论 (标签 = 0) ==========
    '负面_001': {
        'text': '音质太差了，声音模糊不清，低音完全没有力度。',
        'true_label': '负面',
        'category': '音质差'
    },
    '负面_002': {
        'text': '佩戴很不舒服，耳罩太硬，戴半小时就疼。',
        'true_label': '负面',
        'category': '佩戴不适'
    },
    '负面_003': {
        'text': '续航虚标，官方说 30 小时，实际只能用 10 小时左右。',
        'true_label': '负面',
        'category': '续航问题'
    },
    '负面_004': {
        'text': '蓝牙连接不稳定，经常断连，非常影响使用体验。',
        'true_label': '负面',
        'category': '连接问题'
    },
    '负面_005': {
        'text': '做工粗糙，塑料感强，完全不像这个价位的产品，后悔买了。',
        'true_label': '负面',
        'category': '做工差'
    },
}

# 转换为 DataFrame
test_data = []
for sample_id, info in web_test_samples.items():
    test_data.append({
        'sample_id': sample_id,
        'text': info['text'],
        'true_label': info['true_label'],
        'category': info['category']
    })

df_web_test = pd.DataFrame(test_data)

# 保存为 CSV 文件
output_file = 'Web_App_Validation_Set.csv'
df_web_test.to_csv(output_file, index=False, encoding='utf-8-sig')

print("=" * 70)
print("✅ Web 应用验证数据集已创建")
print("=" * 70)

print(f"\n输出文件：{output_file}")
print(f"\n数据集统计:")
print(f"  - 总样本数：{len(df_web_test)} 条")
print(f"  - 正面评论：{len(df_web_test[df_web_test['true_label'] == '正面'])} 条")
print(f"  - 中性评论：{len(df_web_test[df_web_test['true_label'] == '中性'])} 条")
print(f"  - 负面评论：{len(df_web_test[df_web_test['true_label'] == '负面'])} 条")

print(f"\n使用说明:")
print("-" * 70)
print("1. 打开 Web 应用：http://localhost:8501")
print("2. 进入【🤖 模型预测】页面")
print("3. 在【❤️ 情感预测】选项卡中输入测试文本")
print("4. 点击【🔮 预测情感】按钮")
print("5. 对比预测结果与真实标签，计算准确率")
print("-" * 70)

print(f"\n测试建议:")
print("-" * 70)
print("✓ 每条评论都代表一种典型场景，建议全部测试")
print("✓ 重点关注边界案例（如中性偏正面/负面的评论）")
print("✓ 记录预测错误的案例，分析原因")
print("✓ 测试置信度是否合理（高置信度应对应正确预测）")
print("-" * 70)

# 显示前几条数据预览
print(f"\n数据预览（前 5 条）:")
print("-" * 70)
for idx, row in df_web_test.head(5).iterrows():
    print(f"\n编号：{row['sample_id']}")
    print(f"文本：{row['text']}")
    print(f"真实标签：{row['true_label']}")
    print(f"类别：{row['category']}")
    print("-" * 70)

print("\n下一步操作:")
print("  1. 运行 streamlit run streamlit_app.py 启动 Web 应用")
print("  2. 使用本数据集进行预测测试")
print("  3. 记录测试结果并分析模型表现")
print("=" * 70)
