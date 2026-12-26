# -*- coding: utf-8 -*-

"""
统一管理可用骨干网络，保证训练/推理结构一致，避免权重不匹配。
"""

import torch.nn as nn
from torchvision import models


MODEL_CONFIGS = {
    "resnet50": {
        "label": "ResNet50 (Baseline)",
        "default_ckpt": "outputs/best_model.pt",
    },
    "desnet101": {
        "label": "DenseNet101 (alias->DenseNet121)",
        "default_ckpt": "outputs/best_model_desnet101.pt",
    },
    "vgg16": {
        "label": "VGG16 (Classic)",
        "default_ckpt": "outputs/best_model_vgg16.pt",
    },
}


def list_backbones():
    return list(MODEL_CONFIGS.keys())


def build_model(backbone: str, num_classes: int = 102, dropout: float = 0.2):
    if backbone == "resnet50":
        m = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V2)
        in_features = m.fc.in_features
        m.fc = nn.Sequential(nn.Dropout(dropout), nn.Linear(in_features, num_classes))
        return m

    if backbone == "desnet101":
        # torchvision 没有官方 densenet101，这里用 densenet121 作为稳定可用别名实现
        m = models.densenet121(weights=models.DenseNet121_Weights.IMAGENET1K_V1)
        in_features = m.classifier.in_features
        m.classifier = nn.Linear(in_features, num_classes)
        return m

    if backbone == "vgg16":
        m = models.vgg16(weights=models.VGG16_Weights.IMAGENET1K_V1)
        in_features = m.classifier[6].in_features
        m.classifier[6] = nn.Linear(in_features, num_classes)
        return m

    raise ValueError(f"unsupported backbone: {backbone}")
