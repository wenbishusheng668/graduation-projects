"""
第三步：基于 LDA 的主题挖掘 (Topic Modeling)

这一步是为了回答"用户在评论什么？"。

功能模块：
  1. 加载第二步处理后的分词数据
  2. 构建词典和语料库
  3. 训练 LDA 模型
  4. 参数调优：使用困惑度和一致性得分确定最优主题数
  5. 结果解读：查看每个主题的 Top 10 关键词并命名
"""

import pandas as pd
import numpy as np
import gensim
from gensim import corpora, models
from gensim.models.coherencemodel import CoherenceModel
import warnings
import os

warnings.filterwarnings('ignore')


def main():
    print("=" * 70)
    print("第三步：基于 LDA 的主题挖掘 (Topic Modeling)")
    print("=" * 70)


    # -----------------------------
    # 1. 加载数据
    # -----------------------------
    print("\n【步骤 1：加载数据】")

    # 检查是否存在分词后的数据文件
    if os.path.exists('Step2_Tokenized_Headphone_Reviews.csv'):
        df = pd.read_csv('Step2_Tokenized_Headphone_Reviews.csv', encoding='utf-8-sig')
        print(f"✓ 成功加载分词后的数据：{df.shape}")
        
        # 将分词字符串转换为列表
        df['segmented_list'] = df['segmented_str'].apply(lambda x: str(x).split())
        
        # 移除空列表
        df = df[df['segmented_list'].apply(lambda x: len(x) > 0 and x != [''])]
        print(f"✓ 有效评论数：{len(df)}")
    else:
        print("✗ 错误：未找到 Step2_Tokenized_Headphone_Reviews.csv 文件！")
        print("请先运行 2_text_processing.py 进行分词处理")
        exit(1)

    # 准备语料库
    texts = df['segmented_list'].tolist()
    print(f"\n前 3 条评论的分词示例:")
    for i in range(3):
        print(f"{i+1}. {' / '.join(texts[i][:10])}...")


    # -----------------------------
    # 2. 构建词典和语料库
    # -----------------------------
    print("\n" + "=" * 70)
    print("【步骤 2：构建词典和语料库】")
    print("=" * 70)

    # 创建词典
    dictionary = corpora.Dictionary(texts)

    # 过滤掉极端频率的词
    # 只保留出现在少于 50% 文档中且出现在至少 5 个文档中的词
    dictionary.filter_extremes(no_below=5, no_above=0.5)

    # 保存词典
    dictionary.save('Step3_LDA_Dictionary.dict')
    print(f"\n✓ 词典已构建并保存")
    print(f"  - 词典大小：{len(dictionary)} 个词")
    print(f"  - 保存路径：Step3_LDA_Dictionary.dict")

    # 将文本转换为词袋表示（BoW）
    corpus = [dictionary.doc2bow(text) for text in texts]
    print(f"\n✓ 语料库已构建")
    print(f"  - 文档数量：{len(corpus)}")
    print(f"  - 第一个文档的 BoW 表示（前 5 个词）: {corpus[0][:5]}")


    # -----------------------------
    # 3. 确定最优主题数
    # -----------------------------
    print("\n" + "=" * 70)
    print("【步骤 3：确定最优主题数（核心难点）】")
    print("=" * 70)

    print("\n正在尝试不同的主题数 K，计算困惑度和一致性得分...")
    print("主题数范围：5-10（根据开题报告要求）")
    print("-" * 70)

    # 尝试不同的主题数
    topic_range = range(5, 11)  # 5 到 10 个主题
    perplexity_scores = []
    coherence_scores = []

    best_perplexity = float('inf')
    best_coherence = -float('inf')
    best_topic_perplexity = None
    best_topic_coherence = None

    lda_models = {}

    for num_topics in topic_range:
        print(f"\n正在训练 LDA 模型 (K={num_topics})...", end=" ")
        
        # 训练 LDA 模型
        lda_model = models.LdaModel(
            corpus=corpus,
            id2word=dictionary,
            num_topics=num_topics,
            random_state=42,
            passes=10,
            alpha='auto',
            per_word_topics=True
        )
        
        # 计算困惑度（越低越好）
        perplexity = lda_model.log_perplexity(corpus)
        
        # 计算一致性得分（越高越好）- 使用 'u_mass' 避免多进程问题
        coherence_model = CoherenceModel(
            model=lda_model,
            texts=texts,
            dictionary=dictionary,
            coherence='u_mass'  # 使用 u_mass 而不是 c_v
        )
        coherence = coherence_model.get_coherence()
        
        perplexity_scores.append(perplexity)
        coherence_scores.append(coherence)
        lda_models[num_topics] = lda_model
        
        print(f"困惑度={perplexity:.4f}, 一致性得分={coherence:.4f}")
        
        # 记录最佳主题数
        if perplexity < best_perplexity:
            best_perplexity = perplexity
            best_topic_perplexity = num_topics
        
        if coherence > best_coherence:
            best_coherence = coherence
            best_topic_coherence = num_topics

    # 显示结果对比
    print("\n" + "-" * 70)
    print("不同主题数的模型评估结果:")
    print("-" * 70)
    print(f"{'主题数':<10} {'困惑度':<15} {'一致性得分':<15}")
    print("-" * 70)
    for k, perp, coh in zip(topic_range, perplexity_scores, coherence_scores):
        marker = " ★" if k == best_topic_coherence else ""
        print(f"{k:<10} {perp:<15.4f} {coh:<15.4f}{marker}")
    print("-" * 70)

    print(f"\n✓ 基于困惑度的最优主题数：K = {best_topic_perplexity} (困惑度={best_perplexity:.4f})")
    print(f"✓ 基于一致性得分的最优主题数：K = {best_topic_coherence} (一致性得分={best_coherence:.4f})")
    print(f"\n建议：通常以一致性得分为准，选择 K = {best_topic_coherence}")

    # 选择最佳模型
    optimal_num_topics = best_topic_coherence
    best_lda_model = lda_models[optimal_num_topics]

    print(f"\n已选择最佳 LDA 模型（K={optimal_num_topics}）")


    # -----------------------------
    # 4. 主题可视化与解读
    # -----------------------------
    print("\n" + "=" * 70)
    print("【步骤 4：主题可视化与解读】")
    print("=" * 70)

    print(f"\nLDA 模型包含 {optimal_num_topics} 个主题")
    print("每个主题的 Top 10 关键词及权重:\n")

    # 获取每个主题的关键词
    topics_data = []

    for topic_idx in range(optimal_num_topics):
        # 获取该主题的 Top 10 词
        topic_words = best_lda_model.show_topic(topic_idx, topn=10)
        words = [word for word, prob in topic_words]
        probs = [prob for word, prob in topic_words]
        
        topics_data.append({
            'topic_id': topic_idx,
            'words': words,
            'probs': probs,
            'word_probs': topic_words
        })
        
        # 打印主题信息
        print(f"主题 {topic_idx + 1}:")
        print(f"  关键词：{' | '.join([f'{word}({prob:.4f})' for word, prob in topic_words])}")
        print()


    # -----------------------------
    # 5. 人工主题命名
    # -----------------------------
    print("\n" + "=" * 70)
    print("【步骤 5：人工主题命名】")
    print("=" * 70)

    print("\n请根据每个主题的关键词，为这些主题命名：")
    print("(这将帮助理解用户主要在评论什么方面)\n")

    # 自动建议主题名（基于关键词）
    topic_suggestions = []

    for topic_data in topics_data:
        words = topic_data['words']
        
        # 简单的规则匹配来建议主题名
        suggestion = "综合讨论"
        
        # 音质相关
        if any(word in words for word in ['音质', '声音', '听感', '低频', '高频', '人声', '解析力', '声场']):
            suggestion = "音质表现"
        # 价格相关
        elif any(word in words for word in ['价格', '性价比', '便宜', '贵', '价值', '值得']):
            suggestion = "价格评价"
        # 佩戴舒适相关
        elif any(word in words for word in ['佩戴', '舒适', '耳罩', '头梁', '重量', '夹头']):
            suggestion = "佩戴舒适度"
        # 降噪功能
        elif any(word in words for word in ['降噪', '隔音', '噪音', '安静']):
            suggestion = "降噪功能"
        # 续航能力
        elif any(word in words for word in ['续航', '电池', '充电', '电量', '小时']):
            suggestion = "续航能力"
        # 外观设计
        elif any(word in words for word in ['外观', '设计', '颜值', '漂亮', '好看', '时尚']):
            suggestion = "外观设计"
        # 连接性能
        elif any(word in words for word in ['蓝牙', '连接', '延迟', '信号', '稳定']):
            suggestion = "连接性能"
        # 做工质量
        elif any(word in words for word in ['做工', '质量', '材质', '塑料', '金属', '结实']):
            suggestion = "做工质量"
        
        topic_suggestions.append(suggestion)

    # 让用户确认或修改主题名
    topic_names = []

    for i, (topic_data, suggestion) in enumerate(zip(topics_data, topic_suggestions)):
        print(f"\n主题 {i+1}:")
        print(f"  关键词：{', '.join(topic_data['words'][:5])}")
        print(f"  建议名称：{suggestion}")
        
        # 自动使用建议名称（也可以改为手动输入）
        topic_name = input(f"  请输入主题名称（直接回车使用建议名称）: ").strip()
        if not topic_name:
            topic_name = suggestion
        
        topic_names.append(topic_name)
        print(f"  ✓ 已命名为：{topic_name}")


    # -----------------------------
    # 6. 保存结果
    # -----------------------------
    print("\n" + "=" * 70)
    print("【步骤 6：保存结果】")
    print("=" * 70)

    # 保存 LDA 模型
    model_path = f'Step3_LDA_Model_K{optimal_num_topics}.model'
    best_lda_model.save(model_path)
    print(f"\n✓ LDA 模型已保存至：{model_path}")

    # 保存主题结果
    topic_results = []

    for topic_idx, topic_name in enumerate(topic_names):
        topic_data = topics_data[topic_idx]
        
        result = {
            'topic_id': topic_idx + 1,
            'topic_name': topic_name,
            'top_10_words': ', '.join(topic_data['words']),
            'top_10_probs': ', '.join([f"{prob:.4f}" for prob in topic_data['probs']]),
            'keywords': topic_data['words']
        }
        topic_results.append(result)

    # 保存为 CSV
    topic_df = pd.DataFrame(topic_results)
    topic_df.to_csv('Step3_LDA_Topics_Result.csv', index=False, encoding='utf-8-sig')
    print(f"✓ 主题结果已保存至：Step3_LDA_Topics_Result.csv")

    # 保存每篇文档的主题分布
    doc_topics = []
    for idx, doc in enumerate(corpus):
        topic_distribution = best_lda_model.get_document_topics(doc)
        topic_dist_array = np.zeros(optimal_num_topics)
        
        for topic_id, prob in topic_distribution:
            topic_dist_array[topic_id] = prob
        
        doc_topics.append({
            'content_id': df.iloc[idx]['content_id'],
            'dominant_topic': np.argmax(topic_dist_array) + 1,
            'dominant_topic_name': topic_names[np.argmax(topic_dist_array)],
            'topic_distribution': ','.join([f"{p:.4f}" for p in topic_dist_array])
        })

    doc_topics_df = pd.DataFrame(doc_topics)
    doc_topics_df.to_csv('Step3_Doc_Topic_Distribution.csv', index=False, encoding='utf-8-sig')
    print(f"✓ 文档主题分布已保存至：Step3_Doc_Topic_Distribution.csv")


    # -----------------------------
    # 7. 主题分布统计
    # -----------------------------
    print("\n" + "=" * 70)
    print("【步骤 7：主题分布统计】")
    print("=" * 70)

    print(f"\n各主题的文档分布情况:")
    print("-" * 70)

    topic_counts = doc_topics_df['dominant_topic'].value_counts().sort_index()

    for topic_id in range(1, optimal_num_topics + 1):
        count = topic_counts.get(topic_id, 0)
        percentage = (count / len(doc_topics_df)) * 100
        topic_name = topic_names[topic_id - 1]
        print(f"主题{topic_id} ({topic_name}): {count} 篇文档 ({percentage:.2f}%)")

    print("-" * 70)
    print(f"总计：{len(doc_topics_df)} 篇文档")


    # -----------------------------
    # 总结
    # -----------------------------
    print("\n" + "=" * 70)
    print("✅ 第三步：基于 LDA 的主题挖掘 完成！")
    print("=" * 70)

    print(f"\n关键成果:")
    print(f"  1. ✓ 构建了包含 {len(dictionary)} 个词的词典")
    print(f"  2. ✓ 确定了最优主题数：K = {optimal_num_topics}")
    print(f"  3. ✓ 训练了 LDA 主题模型")
    print(f"  4. ✓ 识别出 {optimal_num_topics} 个主题并命名")
    print(f"  5. ✓ 分析了每篇文档的主题分布")

    print(f"\n输出文件:")
    print(f"  - {model_path} (LDA 模型)")
    print(f"  - Step3_LDA_Dictionary.dict (词典)")
    print(f"  - Step3_LDA_Topics_Result.csv (主题结果)")
    print(f"  - Step3_Doc_Topic_Distribution.csv (文档主题分布)")

    print(f"\n下一步:")
    print(f"  - 可以结合情感标签进行情感分析")
    print(f"  - 或者进行主题与情感的关联分析")
    print("=" * 70)


if __name__ == '__main__':
    main()
