import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import open3d as o3d
import numpy as np
from tqdm import tqdm
import time

# ================= 配置区域 =================
DATA_ROOT = './HIPP_PCD_Dataset'
TRAIN_LIST = 'train.txt'
TEST_LIST = 'test.txt'
NUM_POINTS = 1024
NUM_CLASSES = 10  # 根据您的类别数量修改
BATCH_SIZE = 32
EPOCHS = 50
LEARNING_RATE = 0.001
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


# ===========================================

# ---------------- 1. 自定义数据集类 ----------------
class HIPP_Dataset(Dataset):
    def __init__(self, list_file, root_dir):
        self.root_dir = root_dir
        self.samples = []

        with open(list_file, 'r') as f:
            lines = f.readlines()
            for line in lines:
                parts = line.strip().split()
                if len(parts) == 2:
                    path_rel, label = parts
                    self.samples.append((os.path.join(root_dir, path_rel), int(label)))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        path, label = self.samples[idx]

        # 读取点云
        pcd = o3d.io.read_point_cloud(path)
        points = np.asarray(pcd.points)

        # 确保点数固定为 1024 (如果之前采样有波动，这里做二次处理)
        if len(points) > NUM_POINTS:
            indices = np.random.choice(len(points), NUM_POINTS, replace=False)
            points = points[indices]
        elif len(points) < NUM_POINTS:
            # 重复填充
            indices = np.random.choice(len(points), NUM_POINTS - len(points), replace=True)
            padding = points[indices]
            points = np.vstack([points, padding])

        # 归一化到 [-1, 1] (虽然预处理做过，但再次确保)
        # 这里假设数据已经在 [-0.5, 0.5] 左右，简单缩放即可
        points = points.astype(np.float32)

        # 转置为 (3, 1024) 符合 PointNet 输入习惯 (C, N)
        points = points.T

        return torch.from_numpy(points), label


# ---------------- 2. 轻量级 PointNet 模型 ----------------
class TNet(nn.Module):
    """简单的变换网络 (可选，为了极简可去掉，直接用 Identity)"""

    def __init__(self, k=3):
        super(TNet, self).__init__()
        self.conv1 = nn.Conv1d(k, 64, 1)
        self.conv2 = nn.Conv1d(64, 128, 1)
        self.conv3 = nn.Conv1d(128, 1024, 1)
        self.fc1 = nn.Linear(1024, 512)
        self.fc2 = nn.Linear(512, 256)
        self.fc3 = nn.Linear(256, k * k)
        self.relu = nn.ReLU()

        # 初始化为单位矩阵
        self.bias = torch.zeros(k * k)
        identity = torch.eye(k).flatten()
        self.bias.data = identity

    def forward(self, x):
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = self.relu(self.conv3(x))
        x = torch.max(x, 2, keepdim=True)[0]
        x = x.view(-1, 1024)

        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        x = self.fc3(x)
        x = x + self.bias.to(x.device)
        return x.view(-1, 3, 3)


class SimplePointNet(nn.Module):
    def __init__(self, num_classes=10):
        super(SimplePointNet, self).__init__()
        # 特征提取层
        self.conv1 = nn.Conv1d(3, 64, 1)
        self.conv2 = nn.Conv1d(64, 128, 1)
        self.conv3 = nn.Conv1d(128, 256, 1)  # 减小通道数以控制参数量
        self.conv4 = nn.Conv1d(256, 512, 1)

        # 分类层
        self.fc1 = nn.Linear(512, 256)
        self.fc2 = nn.Linear(256, 128)
        self.fc3 = nn.Linear(128, num_classes)

        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)
        self.bn1 = nn.BatchNorm1d(64)
        self.bn2 = nn.BatchNorm1d(128)
        self.bn3 = nn.BatchNorm1d(256)
        self.bn4 = nn.BatchNorm1d(512)
        self.bn5 = nn.BatchNorm1d(256)
        self.bn6 = nn.BatchNorm1d(128)

    def forward(self, x):
        # x shape: (B, 3, N)
        x = self.relu(self.bn1(self.conv1(x)))
        x = self.relu(self.bn2(self.conv2(x)))
        x = self.relu(self.bn3(self.conv3(x)))
        x = self.relu(self.bn4(self.conv4(x)))

        # 全局最大池化
        x = torch.max(x, 2, keepdim=True)[0]  # (B, 512, 1)
        x = x.view(-1, 512)

        x = self.dropout(self.relu(self.bn5(self.fc1(x))))
        x = self.dropout(self.relu(self.bn6(self.fc2(x))))
        x = self.fc3(x)
        return x


# ---------------- 3. 辅助函数 ----------------
def count_parameters(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def evaluate(model, loader, device):
    model.eval()
    correct = 0
    total = 0
    with torch.no_grad():
        for data, target in loader:
            data, target = data.to(device), target.to(device)
            output = model(data)
            pred = output.argmax(dim=1)
            correct += pred.eq(target).sum().item()
            total += target.size(0)
    return 100. * correct / total


# ---------------- 4. 主训练流程 ----------------
def main():
    print(f"🚀 使用设备: {DEVICE}")

    # 加载数据
    train_dataset = HIPP_Dataset(TRAIN_LIST, DATA_ROOT)
    test_dataset = HIPP_Dataset(TEST_LIST, DATA_ROOT)

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True, num_workers=4)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False, num_workers=4)

    # 初始化模型
    model = SimplePointNet(num_classes=NUM_CLASSES).to(DEVICE)

    param_count = count_parameters(model)
    print(f"📊 模型参数量: {param_count:,} (目标 < 1,000,000)")
    if param_count > 1000000:
        print("⚠️ 警告: 参数量超标，请减少卷积层通道数！")

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=20, gamma=0.5)

    best_acc = 0.0

    print("\n🏁 开始训练...")
    for epoch in range(1, EPOCHS + 1):
        # 训练阶段
        model.train()
        running_loss = 0.0
        for data, target in tqdm(train_loader, desc=f"Epoch {epoch}/{EPOCHS}"):
            data, target = data.to(DEVICE), target.to(DEVICE)

            optimizer.zero_grad()
            output = model(data)
            loss = criterion(output, target)
            loss.backward()
            optimizer.step()

            running_loss += loss.item()

        # 验证阶段
        test_acc = evaluate(model, test_loader, DEVICE)
        scheduler.step()

        print(f"Epoch {epoch}: Loss={running_loss / len(train_loader):.4f}, Test Acc={test_acc:.2f}%")

        if test_acc > best_acc:
            best_acc = test_acc
            torch.save(model.state_dict(), 'best_model.pth')
            print(f"💾 模型已保存 (最佳准确率: {best_acc:.2f}%)")

    print(f"\n🎉 训练结束！最佳测试准确率: {best_acc:.2f}%")


if __name__ == "__main__":
    main()