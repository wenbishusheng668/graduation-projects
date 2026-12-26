import torch

class Config:
    # --- 数据相关 ---
    DATA_DIR = './data'          # 数据集路径
    IMAGE_SIZE = 224             # 输入图像尺寸
    BATCH_SIZE = 32              # 批次大小
    
    # --- 模型相关 ---
    NUM_CLASSES = 5              # 花卉类别数量 (根据实际数据集修改，例如：玫瑰、郁金香、雏菊等)
    PRETRAINED = True            # 是否使用在 ImageNet 上预训练的权重
    
    # --- 训练相关 ---
    EPOCHS = 10                  # 训练轮数
    LEARNING_RATE = 0.001        # 学习率
    WEIGHT_DECAY = 1e-4          # 权重衰减 (L2 正则化)
    
    # --- 设备相关 ---
    DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # --- 保存路径 ---
    SAVE_PATH = './models/best_model.pth'  # 最佳模型保存路径
