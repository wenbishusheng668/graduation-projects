# evaluate_comprehensive.py
# -*- coding: utf-8 -*-

"""
综合评估脚本：对比三个模型的性能
包含：
1. 图像识别指标
   - 训练/验证准确率和损失曲线
   - 混淆矩阵（标准+归一化）
   - 准确率、精确率、召回率、F1值
   - 中间特征图可视化
   - Grad-CAM热力图
2. 图像检索指标
   - PR曲线（Precision-Recall Curve）
   - mAP（mean Average Precision）
   - 全局Top-K（Top-1, Top-5, Top-10）
   - 各类别Top-K
3. 其他输出
   - 模型参数量对比
   - 推理速度对比
   - 综合对比报告
"""

import argparse
from pathlib import Path
import json
import time
import numpy as np
import torch
import torch.nn as nn
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import precision_recall_curve, average_precision_score
from model_zoo import build_model, MODEL_CONFIGS, list_backbones
import cv2


# ==================== 工具函数 ====================

def load_model_and_info(ckpt_path, num_classes, device):
    """加载模型并返回模型对象和元信息"""
    ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
    backbone = ckpt.get("backbone", "resnet50")
    
    model = build_model(backbone=backbone, num_classes=num_classes)
    model.load_state_dict(ckpt["model"], strict=True)
    model = model.to(device).eval()
    
    info = {
        "backbone": backbone,
        "class_to_idx": ckpt["class_to_idx"],
        "img_size": ckpt.get("img_size", 224),
        "ckpt_path": str(ckpt_path)
    }
    
    return model, info


def count_parameters(model):
    """统计模型参数量"""
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total_params, trainable_params


def get_feature_extractor(model, backbone):
    """获取特征提取器（去掉分类头）"""
    if backbone == "resnet50":
        # ResNet50: 去掉最后的fc层，取到avgpool
        features = nn.Sequential(*list(model.children())[:-1])
    elif backbone == "desnet101":
        # DenseNet121: 去掉classifier，取到features + adaptive avg pool
        features = nn.Sequential(
            model.features,
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1))
        )
    elif backbone == "vgg16":
        # VGG16: 取到avgpool，去掉classifier
        features = model.features
    else:
        raise ValueError(f"Unsupported backbone: {backbone}")
    
    return features


def extract_features(feature_extractor, dataloader, device):
    """提取所有样本的特征向量"""
    all_features = []
    all_labels = []
    
    with torch.no_grad():
        for images, labels in dataloader:
            images = images.to(device)
            features = feature_extractor(images)
            features = features.view(features.size(0), -1)  # Flatten
            all_features.append(features.cpu().numpy())
            all_labels.append(labels.numpy())
    
    all_features = np.concatenate(all_features, axis=0)
    all_labels = np.concatenate(all_labels, axis=0)
    
    # L2归一化
    norms = np.linalg.norm(all_features, axis=1, keepdims=True)
    all_features = all_features / (norms + 1e-8)
    
    return all_features, all_labels


# ==================== 可视化函数 ====================

def plot_training_curves(train_logs_dict, out_dir):
    """绘制多个模型的训练曲线对比"""
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    colors = {'resnet50': '#2196F3', 'desnet101': '#4CAF50', 'vgg16': '#FF9800'}
    labels = {'resnet50': 'ResNet50', 'desnet101': 'DenseNet121', 'vgg16': 'VGG16'}
    
    # 准确率曲线
    for backbone, log_data in train_logs_dict.items():
        if not log_data:
            continue
        epochs = [int(row['epoch']) for row in log_data]
        train_acc = [float(row['train_acc']) for row in log_data]
        val_acc = [float(row['valid_acc']) for row in log_data]
        
        color = colors.get(backbone, '#000000')
        label = labels.get(backbone, backbone)
        
        axes[0].plot(epochs, train_acc, '--', color=color, alpha=0.5, linewidth=1.5, 
                    label=f'{label} (train)')
        axes[0].plot(epochs, val_acc, '-', color=color, linewidth=2, 
                    label=f'{label} (val)')
    
    axes[0].set_xlabel('Epoch', fontsize=12)
    axes[0].set_ylabel('Accuracy', fontsize=12)
    axes[0].set_title('Training & Validation Accuracy Comparison', fontsize=14)
    axes[0].legend(loc='lower right', fontsize=9)
    axes[0].grid(True, alpha=0.3)
    axes[0].set_ylim(0, 1.05)
    
    # 损失曲线
    for backbone, log_data in train_logs_dict.items():
        if not log_data:
            continue
        epochs = [int(row['epoch']) for row in log_data]
        train_loss = [float(row['train_loss']) for row in log_data]
        val_loss = [float(row['valid_loss']) for row in log_data]
        
        color = colors.get(backbone, '#000000')
        label = labels.get(backbone, backbone)
        
        axes[1].plot(epochs, train_loss, '--', color=color, alpha=0.5, linewidth=1.5,
                    label=f'{label} (train)')
        axes[1].plot(epochs, val_loss, '-', color=color, linewidth=2,
                    label=f'{label} (val)')
    
    axes[1].set_xlabel('Epoch', fontsize=12)
    axes[1].set_ylabel('Loss', fontsize=12)
    axes[1].set_title('Training & Validation Loss Comparison', fontsize=14)
    axes[1].legend(loc='upper right', fontsize=9)
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(out_dir / 'training_curves_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[OK] 保存训练曲线对比图: {out_dir / 'training_curves_comparison.png'}")


def plot_confusion_matrices(cm_dict, class_names, out_dir):
    """绘制多个模型的混淆矩阵对比"""
    n_models = len(cm_dict)
    fig, axes = plt.subplots(1, n_models, figsize=(8*n_models, 7))
    
    if n_models == 1:
        axes = [axes]
    
    colors_map = {'resnet50': 'Blues', 'desnet101': 'Greens', 'vgg16': 'Oranges'}
    labels_map = {'resnet50': 'ResNet50', 'desnet101': 'DenseNet121', 'vgg16': 'VGG16'}
    
    for idx, (backbone, cm) in enumerate(cm_dict.items()):
        ax = axes[idx]
        color_map = colors_map.get(backbone, 'viridis')
        label = labels_map.get(backbone, backbone)
        
        # 归一化
        cm_normalized = cm.astype(np.float64) / (cm.sum(axis=1, keepdims=True) + 1e-8)
        
        im = ax.imshow(cm_normalized, interpolation='nearest', cmap=color_map, vmin=0, vmax=1)
        ax.set_title(f'{label}', fontsize=14, fontweight='bold')
        ax.set_xlabel('Predicted', fontsize=11)
        ax.set_ylabel('True', fontsize=11)
        
        # 添加颜色条
        cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.ax.tick_params(labelsize=9)
    
    plt.tight_layout()
    plt.savefig(out_dir / 'confusion_matrices_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[OK] 保存混淆矩阵对比图: {out_dir / 'confusion_matrices_comparison.png'}")


def plot_metrics_comparison(metrics_dict, out_dir):
    """绘制指标对比柱状图"""
    models = list(metrics_dict.keys())
    metric_names = ['Top-1 Acc', 'Top-5 Acc', 'Precision', 'Recall', 'F1-Score']
    metric_keys = ['Top-1', 'Top-5', 'Macro-P', 'Macro-R', 'Macro-F1']
    
    x = np.arange(len(models))
    width = 0.15
    
    fig, ax = plt.subplots(figsize=(14, 7))
    colors = ['#2196F3', '#4CAF50', '#FF9800', '#E91E63', '#9C27B0']
    
    for i, (metric_name, metric_key) in enumerate(zip(metric_names, metric_keys)):
        values = [metrics_dict[m][metric_key] for m in models]
        bars = ax.bar(x + i * width, values, width, label=metric_name, color=colors[i], alpha=0.85)
        
        # 添加数值标签
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.008,
                   f'{val:.3f}', ha='center', va='bottom', fontsize=8, fontweight='bold')
    
    model_labels = {'resnet50': 'ResNet50', 'desnet101': 'DenseNet121', 'vgg16': 'VGG16'}
    ax.set_xlabel('Model', fontsize=13, fontweight='bold')
    ax.set_ylabel('Score', fontsize=13, fontweight='bold')
    ax.set_title('Performance Metrics Comparison', fontsize=15, fontweight='bold')
    ax.set_xticks(x + width * 2)
    ax.set_xticklabels([model_labels.get(m, m) for m in models], fontsize=12)
    ax.legend(loc='lower right', fontsize=11, framealpha=0.9)
    ax.set_ylim(0, 1.15)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    plt.savefig(out_dir / 'metrics_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[OK] 保存指标对比图: {out_dir / 'metrics_comparison.png'}")


def plot_feature_maps(model, backbone, sample_image, out_dir, model_name):
    """可视化中间特征图"""
    model.eval()
    
    # 根据不同骨干网络选择特征层
    if backbone == "resnet50":
        target_layer = model.layer4[-1]  # 最后一个残差块
        layer_name = "layer4"
    elif backbone == "desnet101":
        target_layer = model.features.denseblock4
        layer_name = "denseblock4"
    elif backbone == "vgg16":
        target_layer = model.features[-2]  # 最后一个卷积块
        layer_name = "conv5_3"
    else:
        return
    
    # 注册hook
    features = []
    def hook_fn(module, input, output):
        features.append(output.detach())
    
    hook = target_layer.register_forward_hook(hook_fn)
    
    # 前向传播
    with torch.no_grad():
        _ = model(sample_image)
    
    hook.remove()
    
    # 可视化特征图
    feature_map = features[0][0]  # 取第一个样本
    num_channels = feature_map.shape[0]
    
    # 选择最多32个通道可视化
    num_show = min(32, num_channels)
    cols = 8
    rows = (num_show + cols - 1) // cols
    
    fig, axes = plt.subplots(rows, cols, figsize=(20, 2.5*rows))
    axes = axes.flatten()
    
    for i in range(num_show):
        feat = feature_map[i].cpu().numpy()
        feat = (feat - feat.min()) / (feat.max() - feat.min() + 1e-8)
        axes[i].imshow(feat, cmap='jet')
        axes[i].axis('off')
        axes[i].set_title(f'Ch {i}', fontsize=8)
    
    # 隐藏多余的子图
    for i in range(num_show, len(axes)):
        axes[i].axis('off')
    
    plt.suptitle(f'{model_name} - Feature Maps ({layer_name})', fontsize=16, fontweight='bold', y=1.01)
    plt.tight_layout()
    plt.savefig(out_dir / f'{model_name}_feature_maps.png', dpi=200, bbox_inches='tight')
    plt.close()
    print(f"[OK] 保存{model_name}特征图: {out_dir / f'{model_name}_feature_maps.png'}")


def generate_gradcam_heatmap(model, backbone, image, class_idx, out_dir, model_name):
    """生成Grad-CAM热力图"""
    # Grad-CAM需要梯度，不能使用eval模式
    
    # 选择目标层
    if backbone == "resnet50":
        target_layer = model.layer4[-1].conv3
    elif backbone == "desnet101":
        target_layer = model.features.norm5
    elif backbone == "vgg16":
        target_layer = model.features[-2]
    else:
        return
    
    # 注册hook
    gradients = []
    activations = []
    
    def forward_hook(module, input, output):
        activations.append(output)
    
    def backward_hook(module, grad_in, grad_out):
        gradients.append(grad_out[0])
    
    fwd_hook = target_layer.register_forward_hook(forward_hook)
    bwd_hook = target_layer.register_backward_hook(backward_hook)
    
    # 确保输入需要梯度
    image.requires_grad = True
    
    # 前向传播
    output = model(image)
    pred_class = output.argmax(dim=1).item()
    
    # 反向传播
    model.zero_grad()
    one_hot = torch.zeros_like(output)
    one_hot[0, class_idx] = 1
    output.backward(gradient=one_hot, retain_graph=True)
    
    fwd_hook.remove()
    bwd_hook.remove()
    
    # 计算Grad-CAM
    grads = gradients[0]
    acts = activations[0]
    
    weights = torch.mean(grads, dim=(2, 3), keepdim=True)
    cam = torch.sum(weights * acts, dim=1, keepdim=True)
    cam = torch.relu(cam)
    cam = cam - cam.min()
    cam = cam / (cam.max() + 1e-8)
    
    # 上采样到原图尺寸
    cam_np = cam[0, 0].cpu().detach().numpy()
    cam_resized = cv2.resize(cam_np, (224, 224), interpolation=cv2.INTER_CUBIC)
    
    # 可视化
    original_img = image[0].permute(1, 2, 0).cpu().detach().numpy()
    original_img = (original_img - original_img.min()) / (original_img.max() - original_img.min())
    
    heatmap = cv2.applyColorMap(np.uint8(255 * cam_resized), cv2.COLORMAP_JET)
    heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
    
    overlay = 0.6 * original_img + 0.4 * (heatmap / 255.0)
    
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    axes[0].imshow(original_img)
    axes[0].set_title('Original Image', fontsize=13, fontweight='bold')
    axes[0].axis('off')
    
    axes[1].imshow(heatmap)
    axes[1].set_title('Grad-CAM Heatmap', fontsize=13, fontweight='bold')
    axes[1].axis('off')
    
    axes[2].imshow(overlay)
    axes[2].set_title(f'{model_name} Overlay', fontsize=13, fontweight='bold')
    axes[2].axis('off')
    
    plt.suptitle(f'Grad-CAM Visualization - {model_name}', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(out_dir / f'{model_name}_gradcam.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[OK] 保存{model_name} Grad-CAM热力图: {out_dir / f'{model_name}_gradcam.png'}")


def plot_pr_curves(all_probs_dict, all_labels_dict, out_dir):
    """绘制PR曲线对比"""
    fig, ax = plt.subplots(figsize=(10, 8))
    
    colors = {'resnet50': '#2196F3', 'desnet101': '#4CAF50', 'vgg16': '#FF9800'}
    labels = {'resnet50': 'ResNet50', 'desnet101': 'DenseNet121', 'vgg16': 'VGG16'}
    
    for backbone, probs in all_probs_dict.items():
        y_true_bin = (all_labels_dict[backbone] == all_probs_dict[backbone].argmax(axis=1)).astype(int)
        y_scores = all_probs_dict[backbone].max(axis=1)
        
        precision, recall, _ = precision_recall_curve(y_true_bin, y_scores)
        ap = average_precision_score(y_true_bin, y_scores)
        
        color = colors.get(backbone, '#000000')
        label = labels.get(backbone, backbone)
        
        ax.plot(recall, precision, linewidth=2.5, color=color, 
               label=f'{label} (AP={ap:.4f})')
    
    ax.set_xlabel('Recall', fontsize=13, fontweight='bold')
    ax.set_ylabel('Precision', fontsize=13, fontweight='bold')
    ax.set_title('Precision-Recall Curves Comparison', fontsize=15, fontweight='bold')
    ax.legend(loc='lower left', fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, 1.05)
    ax.set_ylim(0, 1.05)
    
    plt.tight_layout()
    plt.savefig(out_dir / 'pr_curves_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[OK] 保存PR曲线对比图: {out_dir / 'pr_curves_comparison.png'}")


def plot_topk_by_class(topk_dict, num_classes, out_dir, k_values=[1, 5, 10]):
    """绘制各类别Top-K准确率"""
    fig, axes = plt.subplots(1, len(k_values), figsize=(7*len(k_values), 6))
    
    colors = {'resnet50': '#2196F3', 'desnet101': '#4CAF50', 'vgg16': '#FF9800'}
    labels = {'resnet50': 'ResNet50', 'desnet101': 'DenseNet121', 'vgg16': 'VGG16'}
    
    for idx, k in enumerate(k_values):
        ax = axes[idx] if len(k_values) > 1 else axes
        
        for backbone, topk_data in topk_dict.items():
            class_topk = topk_data[f'Top-{k}']
            color = colors.get(backbone, '#000000')
            label = labels.get(backbone, backbone)
            
            ax.plot(range(num_classes), class_topk, marker='o', markersize=3,
                   linewidth=1.5, color=color, label=label, alpha=0.8)
        
        ax.set_xlabel('Class Index', fontsize=12)
        ax.set_ylabel(f'Top-{k} Accuracy', fontsize=12)
        ax.set_title(f'Top-{k} Accuracy by Class', fontsize=13, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, 1.05)
    
    plt.tight_layout()
    plt.savefig(out_dir / 'topk_by_class_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[OK] 保存各类别Top-K对比图: {out_dir / 'topk_by_class_comparison.png'}")


def plot_model_comparison_chart(param_info, speed_info, metrics_dict, out_dir):
    """绘制模型综合对比图（参数量、速度、性能）"""
    models = list(param_info.keys())
    model_labels = {'resnet50': 'ResNet50', 'desnet101': 'DenseNet121', 'vgg16': 'VGG16'}
    
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    colors = ['#2196F3', '#4CAF50', '#FF9800']
    
    # 参数量对比
    total_params = [param_info[m]['total'] / 1e6 for m in models]
    bars1 = axes[0].bar([model_labels[m] for m in models], total_params, color=colors, alpha=0.85)
    axes[0].set_ylabel('Parameters (Millions)', fontsize=12, fontweight='bold')
    axes[0].set_title('Model Size Comparison', fontsize=13, fontweight='bold')
    axes[0].grid(axis='y', alpha=0.3)
    for bar, val in zip(bars1, total_params):
        axes[0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.3,
                    f'{val:.1f}M', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 推理速度对比
    inference_times = [speed_info[m]['avg_ms'] for m in models]
    bars2 = axes[1].bar([model_labels[m] for m in models], inference_times, color=colors, alpha=0.85)
    axes[1].set_ylabel('Inference Time (ms)', fontsize=12, fontweight='bold')
    axes[1].set_title('Inference Speed Comparison', fontsize=13, fontweight='bold')
    axes[1].grid(axis='y', alpha=0.3)
    for bar, val in zip(bars2, inference_times):
        axes[1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.2,
                    f'{val:.1f}ms', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 性能对比（Top-1准确率）
    top1_accs = [metrics_dict[m]['Top-1'] for m in models]
    bars3 = axes[2].bar([model_labels[m] for m in models], top1_accs, color=colors, alpha=0.85)
    axes[2].set_ylabel('Top-1 Accuracy', fontsize=12, fontweight='bold')
    axes[2].set_title('Performance Comparison', fontsize=13, fontweight='bold')
    axes[2].grid(axis='y', alpha=0.3)
    axes[2].set_ylim(0, 1.05)
    for bar, val in zip(bars3, top1_accs):
        axes[2].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.01,
                    f'{val:.3f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(out_dir / 'model_comprehensive_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[OK] 保存模型综合对比图: {out_dir / 'model_comprehensive_comparison.png'}")


# ==================== 主评估流程 ====================

@torch.no_grad()
def evaluate_all_models(args):
    """评估所有模型并生成对比报告"""
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("="*80)
    print("花卉分类模型综合评估系统")
    print("="*80)
    print(f"[设备] {device}")
    print(f"[数据集] {args.data_dir}")
    print(f"[批次大小] {args.batch_size}")
    print("="*80)
    
    # 创建输出目录
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # 加载验证集
    print("\n[1/6] 加载验证数据集...")
    tf = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    valid_ds = datasets.ImageFolder(str(Path(args.data_dir) / "valid"), transform=tf)
    valid_dl = DataLoader(valid_ds, batch_size=args.batch_size, shuffle=False)
    num_classes = len(valid_ds.classes)
    print(f"[INFO] 验证集大小: {len(valid_ds)}, 类别数: {num_classes}")
    
    # 确定要评估的模型
    models_to_eval = args.models if args.models else list_backbones()
    
    # 存储所有结果
    all_metrics = {}
    all_cm = {}
    all_probs = {}
    all_labels = {}
    all_topk_by_class = {}
    param_info = {}
    speed_info = {}
    train_logs = {}
    
    # 逐个评估模型
    for i, backbone in enumerate(models_to_eval, 1):
        print(f"\n\n{'#'*80}")
        print(f"# 评估进度: [{i}/{len(models_to_eval)}] - {backbone}")
        print(f"{'#'*80}")
        
        ckpt_path = Path(args.out_dir) / backbone / f"best_model_{backbone}.pt"
        if not ckpt_path.exists():
            print(f"[警告] 找不到模型文件: {ckpt_path}，跳过")
            continue
        
        # 加载模型
        print(f"\n[2/6] 加载模型: {backbone}")
        model, info = load_model_and_info(ckpt_path, num_classes, device)
        model_label = MODEL_CONFIGS[backbone]['label'].split('(')[0].strip()
        
        # 统计参数量
        total_params, trainable_params = count_parameters(model)
        param_info[backbone] = {
            'total': total_params,
            'trainable': trainable_params,
            'total_m': total_params / 1e6,
            'trainable_m': trainable_params / 1e6
        }
        print(f"[INFO] 总参数量: {total_params:,} ({total_params/1e6:.2f}M)")
        print(f"[INFO] 可训练参数: {trainable_params:,} ({trainable_params/1e6:.2f}M)")
        
        # 测试推理速度
        print(f"\n[3/6] 测试推理速度...")
        dummy_input = torch.randn(1, 3, 224, 224).to(device)
        times = []
        for _ in range(50):
            start = time.time()
            _ = model(dummy_input)
            if device == "cuda":
                torch.cuda.synchronize()
            times.append((time.time() - start) * 1000)
        avg_time = np.mean(times[10:])  # 去掉前10次预热
        speed_info[backbone] = {
            'avg_ms': avg_time,
            'fps': 1000.0 / avg_time
        }
        print(f"[INFO] 平均推理时间: {avg_time:.2f} ms ({1000.0/avg_time:.1f} FPS)")
        
        # 加载训练日志
        log_path = Path(args.out_dir) / backbone / "train_log.csv"
        if log_path.exists():
            import csv
            with open(log_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                train_logs[backbone] = list(reader)
            print(f"[INFO] 已加载训练日志: {len(train_logs[backbone])} epochs")
        
        # 进行预测
        print(f"\n[4/6] 进行推理预测...")
        all_y = []
        all_logits = []
        topk_counts = {1: 0, 5: 0, 10: 0}
        total = 0
        
        for x, y in valid_dl:
            x = x.to(device)
            logits = model(x).cpu().numpy()
            probs = torch.softmax(torch.tensor(logits), dim=1).numpy()
            
            y_np = y.numpy()
            all_y.append(y_np)
            all_logits.append(logits)
            all_probs.setdefault(backbone, []).append(probs)
            
            # 计算Top-K
            for k in [1, 5, 10]:
                topk_preds = np.argsort(-logits, axis=1)[:, :k]
                for j in range(len(y_np)):
                    if y_np[j] in topk_preds[j]:
                        topk_counts[k] += 1
            
            total += len(y_np)
        
        y_true = np.concatenate(all_y)
        logits_all = np.concatenate(all_logits)
        all_probs[backbone] = np.concatenate(all_probs[backbone], axis=0)
        all_labels[backbone] = y_true
        
        # 计算指标
        print(f"\n[5/6] 计算评估指标...")
        y_pred = logits_all.argmax(axis=1)
        
        # Top-K准确率
        global_topk = {k: topk_counts[k] / total for k in [1, 5, 10]}
        
        # 各类别Top-K
        class_topk = {}
        for k in [1, 5, 10]:
            class_correct = np.zeros(num_classes)
            class_total = np.zeros(num_classes)
            for t, preds_logit in zip(y_true, logits_all):
                topk_preds = np.argsort(-preds_logit)[:k]
                class_total[t] += 1
                if t in topk_preds:
                    class_correct[t] += 1
            class_topk[k] = class_correct / (class_total + 1e-8)
        
        all_topk_by_class[backbone] = {f'Top-{k}': class_topk[k] for k in [1, 5, 10]}
        
        # 混淆矩阵
        cm = np.zeros((num_classes, num_classes), dtype=np.int64)
        for t, p in zip(y_true, y_pred):
            cm[t, p] += 1
        all_cm[backbone] = cm
        
        # 计算Macro指标
        eps = 1e-12
        tp = np.diag(cm).astype(np.float64)
        fp = cm.sum(axis=0).astype(np.float64) - tp
        fn = cm.sum(axis=1).astype(np.float64) - tp
        
        per_prec = tp / (tp + fp + eps)
        per_rec = tp / (tp + fn + eps)
        per_f1 = 2 * per_prec * per_rec / (per_prec + per_rec + eps)
        
        macro_p = float(np.mean(per_prec))
        macro_r = float(np.mean(per_rec))
        macro_f1 = float(np.mean(per_f1))
        
        metrics = {
            'Top-1': global_topk[1],
            'Top-5': global_topk[5],
            'Top-10': global_topk[10],
            'Macro-P': macro_p,
            'Macro-R': macro_r,
            'Macro-F1': macro_f1
        }
        all_metrics[backbone] = metrics
        
        print(f"\n{'='*60}")
        print(f"模型: {backbone}")
        print(f"{'='*60}")
        print(f"Top-1 准确率:  {global_topk[1]:.4f} ({global_topk[1]*100:.2f}%)")
        print(f"Top-5 准确率:  {global_topk[5]:.4f} ({global_topk[5]*100:.2f}%)")
        print(f"Top-10 准确率: {global_topk[10]:.4f} ({global_topk[10]*100:.2f}%)")
        print(f"Macro Precision: {macro_p:.4f}")
        print(f"Macro Recall:    {macro_r:.4f}")
        print(f"Macro F1-Score:  {macro_f1:.4f}")
        print(f"{'='*60}")
        
        # 生成Grad-CAM和特征图（可选，耗时较长）
        if args.visualize_features:
            print(f"\n[6/6] 生成可视化（特征图 + Grad-CAM）...")
            # 取一个样本
            sample_img, sample_label = valid_ds[0]
            sample_tensor = sample_img.unsqueeze(0).to(device)
            
            plot_feature_maps(model, backbone, sample_tensor, out_dir, model_label)
            
            # Grad-CAM需要梯度，临时启用
            with torch.enable_grad():
                generate_gradcam_heatmap(model, backbone, sample_tensor, sample_label, 
                                       out_dir, model_label)
    
    # 生成对比图表
    print("\n\n" + "="*80)
    print("生成对比可视化图表")
    print("="*80)
    
    if train_logs:
        print("\n[1/7] 绘制训练曲线对比...")
        plot_training_curves(train_logs, out_dir)
    
    if all_cm:
        print("[2/7] 绘制混淆矩阵对比...")
        plot_confusion_matrices(all_cm, valid_ds.classes, out_dir)
    
    if all_metrics:
        print("[3/7] 绘制指标对比...")
        plot_metrics_comparison(all_metrics, out_dir)
    
    if all_probs:
        print("[4/7] 绘制PR曲线对比...")
        plot_pr_curves(all_probs, all_labels, out_dir)
    
    if all_topk_by_class:
        print("[5/7] 绘制各类别Top-K对比...")
        plot_topk_by_class(all_topk_by_class, num_classes, out_dir)
    
    if param_info and speed_info and all_metrics:
        print("[6/7] 绘制模型综合对比...")
        plot_model_comparison_chart(param_info, speed_info, all_metrics, out_dir)
    
    # 生成综合报告
    print("[7/7] 生成综合评估报告...")
    generate_comprehensive_report(
        all_metrics, param_info, speed_info, 
        all_topk_by_class, out_dir, models_to_eval
    )
    
    print("\n" + "="*80)
    print("评估完成！所有结果已保存到:", out_dir)
    print("="*80)


def generate_comprehensive_report(all_metrics, param_info, speed_info, 
                                  all_topk_by_class, out_dir, models_evaluated):
    """生成综合评估报告"""
    
    lines = []
    lines.append("="*80)
    lines.append("COMPREHENSIVE MODEL EVALUATION REPORT")
    lines.append("花卉分类模型综合评估报告")
    lines.append("="*80)
    lines.append("")
    
    # 1. 图像识别指标
    lines.append("一、图像识别性能指标")
    lines.append("-"*80)
    lines.append("")
    
    # 1.1 全局指标
    lines.append("1.1 全局性能指标")
    header = f"{'Model':<20} | {'Top-1':<10} | {'Top-5':<10} | {'Top-10':<10} | {'Precision':<10} | {'Recall':<10} | {'F1':<10}"
    lines.append(header)
    lines.append("-"*100)
    
    for backbone in models_evaluated:
        if backbone not in all_metrics:
            continue
        m = all_metrics[backbone]
        line = f"{backbone:<20} | {m['Top-1']:<10.4f} | {m['Top-5']:<10.4f} | {m['Top-10']:<10.4f} | {m['Macro-P']:<10.4f} | {m['Macro-R']:<10.4f} | {m['Macro-F1']:<10.4f}"
        lines.append(line)
    
    lines.append("")
    
    # 1.2 各类别Top-K统计
    lines.append("1.2 各类别Top-K准确率统计（平均值）")
    header2 = f"{'Model':<20} | {'Top-1 Mean':<12} | {'Top-5 Mean':<12} | {'Top-10 Mean':<12}"
    lines.append(header2)
    lines.append("-"*70)
    
    for backbone in models_evaluated:
        if backbone not in all_topk_by_class:
            continue
        topk_data = all_topk_by_class[backbone]
        mean_top1 = np.mean(topk_data['Top-1'])
        mean_top5 = np.mean(topk_data['Top-5'])
        mean_top10 = np.mean(topk_data['Top-10'])
        line = f"{backbone:<20} | {mean_top1:<12.4f} | {mean_top5:<12.4f} | {mean_top10:<12.4f}"
        lines.append(line)
    
    lines.append("")
    lines.append("")
    
    # 2. 图像检索指标
    lines.append("二、图像检索性能指标")
    lines.append("-"*80)
    lines.append("")
    
    lines.append("2.1 全局Top-K检索准确率")
    header3 = f"{'Model':<20} | {'Top-1':<10} | {'Top-5':<10} | {'Top-10':<10}"
    lines.append(header3)
    lines.append("-"*60)
    
    for backbone in models_evaluated:
        if backbone not in all_metrics:
            continue
        m = all_metrics[backbone]
        line = f"{backbone:<20} | {m['Top-1']:<10.4f} | {m['Top-5']:<10.4f} | {m['Top-10']:<10.4f}"
        lines.append(line)
    
    lines.append("")
    lines.append("注：mAP和PR曲线详见生成的图表文件")
    lines.append("")
    lines.append("")
    
    # 3. 模型复杂度与效率
    lines.append("三、模型复杂度与推理效率")
    lines.append("-"*80)
    lines.append("")
    
    lines.append("3.1 模型参数量对比")
    header4 = f"{'Model':<20} | {'Total Params (M)':<18} | {'Trainable Params (M)':<22}"
    lines.append(header4)
    lines.append("-"*70)
    
    for backbone in models_evaluated:
        if backbone not in param_info:
            continue
        p = param_info[backbone]
        line = f"{backbone:<20} | {p['total_m']:<18.2f} | {p['trainable_m']:<22.2f}"
        lines.append(line)
    
    lines.append("")
    
    lines.append("3.2 推理速度对比")
    header5 = f"{'Model':<20} | {'Avg Time (ms)':<15} | {'FPS':<10}"
    lines.append(header5)
    lines.append("-"*55)
    
    for backbone in models_evaluated:
        if backbone not in speed_info:
            continue
        s = speed_info[backbone]
        line = f"{backbone:<20} | {s['avg_ms']:<15.2f} | {s['fps']:<10.1f}"
        lines.append(line)
    
    lines.append("")
    lines.append("")
    
    # 4. 最佳模型总结
    lines.append("四、最佳模型总结")
    lines.append("-"*80)
    lines.append("")
    
    if all_metrics:
        best_top1 = max(all_metrics.items(), key=lambda x: x[1]['Top-1'])
        best_f1 = max(all_metrics.items(), key=lambda x: x[1]['Macro-F1'])
        fastest = min(speed_info.items(), key=lambda x: x[1]['avg_ms']) if speed_info else None
        smallest = min(param_info.items(), key=lambda x: x[1]['total']) if param_info else None
        
        lines.append(f"🏆 最高Top-1准确率:  {best_top1[0]} ({best_top1[1]['Top-1']:.4f})")
        lines.append(f"🏆 最高Macro F1分数: {best_f1[0]} ({best_f1[1]['Macro-F1']:.4f})")
        
        if fastest:
            lines.append(f"⚡ 最快推理速度:    {fastest[0]} ({fastest[1]['avg_ms']:.2f} ms, {fastest[1]['fps']:.1f} FPS)")
        
        if smallest:
            lines.append(f"💾 最小模型体积:    {smallest[0]} ({smallest[1]['total_m']:.2f}M 参数)")
    
    lines.append("")
    lines.append("="*80)
    lines.append("报告生成时间: " + time.strftime("%Y-%m-%d %H:%M:%S"))
    lines.append("="*80)
    
    report_text = "\n".join(lines)
    (out_dir / "comprehensive_evaluation_report.txt").write_text(report_text, encoding="utf-8")
    
    # 同时保存JSON格式
    report_json = {
        "metrics": all_metrics,
        "parameters": {k: {"total": v["total"], "trainable": v["trainable"]} for k, v in param_info.items()},
        "speed": {k: {"avg_ms": v["avg_ms"], "fps": v["fps"]} for k, v in speed_info.items()},
        "topk_by_class_mean": {
            backbone: {
                f"Top-{k}": float(np.mean(data[f'Top-{k}']))
                for k in [1, 5, 10]
            }
            for backbone, data in all_topk_by_class.items()
        }
    }
    (out_dir / "evaluation_results.json").write_text(
        json.dumps(report_json, ensure_ascii=False, indent=2), 
        encoding="utf-8"
    )
    
    print(f"[OK] 保存综合报告: {out_dir / 'comprehensive_evaluation_report.txt'}")
    print(f"[OK] 保存JSON结果: {out_dir / 'evaluation_results.json'}")
    print("\n" + report_text)


def main():
    ap = argparse.ArgumentParser(description="花卉分类模型综合评估系统")
    ap.add_argument("--data_dir", default="flower_data", help="数据集根目录")
    ap.add_argument("--batch_size", type=int, default=32, help="批次大小")
    ap.add_argument("--out_dir", default="outputs", help="输出根目录")
    ap.add_argument(
        "--models",
        nargs="+",
        default=None,
        choices=list_backbones(),
        help="要评估的模型列表（默认评估所有）",
    )
    ap.add_argument(
        "--visualize_features",
        action="store_true",
        help="是否生成特征图和Grad-CAM热力图（耗时较长）",
    )
    args = ap.parse_args()
    
    evaluate_all_models(args)


if __name__ == "__main__":
    main()
#python evaluate_comprehensive.py --visualize_features

