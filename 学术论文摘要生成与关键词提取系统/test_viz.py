"""
测试可视化图表生成
"""
import os
import sys

# 添加 src 到路径
sys.path.append('src')

from main import AcademicPaperProcessor

# 示例文本
sample_text = """
深度学习是机器学习的一个分支，它通过多层神经网络来学习数据的层次化表示。
近年来，深度学习在计算机视觉、自然语言处理等领域取得了显著的成果。
卷积神经网络（CNN）和循环神经网络（RNN）是两种常用的深度学习模型。
这些模型在图像分类、目标检测、机器翻译等任务中表现出色。

深度学习的训练需要大量的数据和计算资源，但随着硬件技术的发展，这些问题正在逐步得到解决。
反向传播算法是深度学习中的核心算法之一，它通过梯度下降法来优化网络参数。
激活函数如 ReLU、Sigmoid 等在神经网络中起着至关重要的作用。

未来，深度学习有望在更多领域发挥重要作用，推动人工智能技术的进一步发展。
医学影像分析、自动驾驶、智能语音助手等应用都已经受益于深度学习技术。
然而，深度学习模型的可解释性仍然是一个亟待解决的问题。
"""

if __name__ == '__main__':
    print("=" * 80)
    print("测试可视化图表生成")
    print("=" * 80)
    
    # 创建处理器
    processor = AcademicPaperProcessor()
    
    # 获取绝对路径
    viz_output_dir = os.path.abspath('static/viz')
    print(f"\n可视化输出目录：{viz_output_dir}")
    
    # 确保目录存在
    os.makedirs(viz_output_dir, exist_ok=True)
    
    # 处理论文
    results = processor.process_paper(
        sample_text,
        summary_method='textrank',
        keyword_method='hybrid',
        num_sentences=3,
        top_k_keywords=5,
        visualize=True,
        viz_output_dir=viz_output_dir
    )
    
    print("\n" + "=" * 80)
    print("检查生成的文件")
    print("=" * 80)
    
    # 检查文件
    expected_files = [
        'keyword_cloud.png',
        'keyword_scores.png',
        'sentence_scores.png',
        'word_frequency.png'
    ]
    
    for filename in expected_files:
        file_path = os.path.join(viz_output_dir, filename)
        if os.path.exists(file_path):
            print(f"✓ {filename} 已生成")
        else:
            print(f"✗ {filename} 未生成")
    
    print("\n" + "=" * 80)
    print("测试完成！")
    print("=" * 80)
