import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.transforms as transforms
import torchvision.models as models
import cv2
import numpy as np


# 分类数
output_size = 7

# 初始化模型
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = models.resnet50(weights=None)
num_ftrs = model.fc.in_features#获取当前模型中全连接层（model.fc）的输入特征数量
model.fc = nn.Linear(num_ftrs, output_size)#创建一个新连接层

# 加载模型权重
model.load_state_dict(torch.load("best_resnet.pth", map_location=device))
model.to(device)

def pred(path):
    # 读取图像
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # 图像预处理
    transf = transforms.Compose([
        transforms.ToPILImage(),
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    # 应用预处理
    img_tensor = transf(img)

    # 添加批次维度
    img_tensor = img_tensor.unsqueeze(0)
    print(img_tensor.size())

    # 模型预测
    model.eval()#设置模型为评估模式
    with torch.no_grad():
        img_tensor = img_tensor.to(device)
        pred = model(img_tensor)
        pred = F.softmax(pred, dim=1)
        predicted = pred.argmax(dim=1)
        print(predicted.item(),pred[0][predicted].item())
        return predicted.item(), pred[0][predicted].item()


