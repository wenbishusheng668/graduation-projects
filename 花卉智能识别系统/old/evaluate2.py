# evaluate.py
# -*- coding: utf-8 -*-

"""
功能：评估训练好的 best_model.pt，在 valid 集上输出指标与图
自动保存：
1）混淆矩阵 confusion_matrix.png（大尺寸，带类别名）
2）归一化混淆矩阵 confusion_matrix_normalized.png（按行归一化）
3）指标图 metrics.png（Top-1 / Top-5 / Macro Precision / Macro Recall / Macro F1）
4）文本报告 report.txt、结构化 metrics.json
5）（可选）lowest_class_f1.png：最差 25 类的 F1
6）Top-20 易混/优质类别热力图
"""

import argparse
from pathlib import Path
import json
import numpy as np
import torch
from torchvision import datasets, transforms, models
import torch.nn as nn
from torch.utils.data import DataLoader
import matplotlib.pyplot as plt
import seaborn as sns


def load_model(ckpt_path, num_classes):
    """
    从 best_model.pt 加载模型结构与参数
    """
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)

    # 构建同结构 resnet50
    m = models.resnet50(weights=None)
    in_features = m.fc.in_features
    m.fc = nn.Sequential(nn.Dropout(0.2), nn.Linear(in_features, num_classes))

    # 加载权重
    m.load_state_dict(ckpt["model"], strict=True)

    return m, ckpt["class_to_idx"], ckpt.get("img_size", 224)


def load_class_names(json_path="flower_descriptions_complete.json"):
    """
    从JSON加载类别名称（中英文对照）
    返回：英文名称列表，中文名称列表
    """
    if not Path(json_path).exists():
        return None, None

    with open(json_path, 'r', encoding='utf-8') as f:
        flowers = json.load(f)

    # 按class_id排序（1-102）
    flowers_sorted = sorted(flowers, key=lambda x: x['class_id'])

    en_names = [f["en_name"] for f in flowers_sorted]
    zh_names = [f["zh_name"] for f in flowers_sorted]

    return en_names, zh_names


def compute_metrics_from_cm(cm: np.ndarray):
    """
    根据混淆矩阵计算 Macro Precision / Recall / F1
    """
    eps = 1e-12
    tp = np.diag(cm).astype(np.float64)
    fp = cm.sum(axis=0).astype(np.float64) - tp
    fn = cm.sum(axis=1).astype(np.float64) - tp

    per_prec = tp / (tp + fp + eps)
    per_rec = tp / (tp + fn + eps)
    per_f1 = 2 * per_prec * per_rec / (per_prec + per_rec + eps)

    macro_precision = float(np.mean(per_prec))
    macro_recall = float(np.mean(per_rec))
    macro_f1 = float(np.mean(per_f1))

    return macro_precision, macro_recall, macro_f1, per_prec, per_rec, per_f1


def save_confusion_matrix(cm, class_names=None, out_path=None, normalized=False,
                          figsize=(24, 20), dpi=300):
    """
    保存混淆矩阵图（大尺寸，带类别名称）

    Args:
        cm: 混淆矩阵
        class_names: 类别名称列表（英文或中文）
        out_path: 保存路径
        normalized: 是否按行归一化
        figsize: 图像尺寸（默认24x20适合102类）
        dpi: 分辨率
    """
    if normalized:
        # 按行归一化（每行之和为1）
        row_sums = cm.sum(axis=1, keepdims=True)
        cm_display = cm.astype('float') / (row_sums + 1e-12)
        fmt = '.2f'
        title = 'Normalized Confusion Matrix (Recall by Class)'
        cmap = 'Blues'
    else:
        cm_display = cm
        fmt = 'd'
        title = 'Confusion Matrix (Counts)'
        cmap = 'Blues'

    # 创建图形
    fig, ax = plt.subplots(figsize=figsize)

    # 使用seaborn绘制热力图
    if class_names:
        # 如果类别太多，旋转标签
        tick_labels = class_names
        rotation = 45
        font_size = 8
    else:
        tick_labels = range(len(cm))
        rotation = 0
        font_size = 10

    sns.heatmap(cm_display,
                annot=True,
                fmt=fmt,
                cmap=cmap,
                xticklabels=tick_labels,
                yticklabels=tick_labels,
                annot_kws={'size': 6 if len(cm) > 50 else 10},
                cbar_kws={'label': 'Proportion' if normalized else 'Count'},
                ax=ax,
                square=True,
                linewidths=0.5 if len(cm) <= 50 else 0)

    # 设置标签
    ax.set_xlabel('Predicted Label', fontsize=12, fontweight='bold')
    ax.set_ylabel('True Label', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

    # 旋转x轴标签，防止重叠
    plt.xticks(rotation=rotation, ha='right', fontsize=font_size)
    plt.yticks(rotation=0, fontsize=font_size)

    # 调整布局
    plt.tight_layout()

    if out_path:
        plt.savefig(out_path, dpi=dpi, bbox_inches='tight', facecolor='white')
        print(f"[OK] Saved: {out_path}")

    plt.close()
    return fig


def save_confusion_matrix_dual(cm, class_names_en=None, class_names_zh=None,
                               out_dir=None, prefix="confusion_matrix"):
    """
    同时保存中英文对照的混淆矩阵（4个版本）
    """
    out_dir = Path(out_dir) if out_dir else Path(".")

    # 1. 英文名称 + 原始计数
    if class_names_en:
        save_confusion_matrix(cm, class_names_en,
                            out_dir / f"{prefix}_en.png",
                            normalized=False)

    # 2. 英文名称 + 归一化
    if class_names_en:
        save_confusion_matrix(cm, class_names_en,
                            out_dir / f"{prefix}_en_normalized.png",
                            normalized=True)

    # 3. 中文名称 + 原始计数
    if class_names_zh:
        save_confusion_matrix(cm, class_names_zh,
                            out_dir / f"{prefix}_zh.png",
                            normalized=False)

    # 4. 中文名称 + 归一化（最常用）
    if class_names_zh:
        save_confusion_matrix(cm, class_names_zh,
                            out_dir / f"{prefix}_zh_normalized.png",
                            normalized=True)

    # 5. 如果没有名称，保存数字版本
    if not class_names_en and not class_names_zh:
        save_confusion_matrix(cm, None, out_dir / f"{prefix}.png", normalized=False)
        save_confusion_matrix(cm, None, out_dir / f"{prefix}_normalized.png", normalized=True)


def save_top20_analysis(cm, out_dir: Path, class_names_en=None, class_names_zh=None, topn=20):
    """
    保存 Top-20 易混类别和 Top-20 优质类别的热力图（修复互斥问题）
    """
    out_dir = Path(out_dir)

    # 计算每个类别的准确率
    class_correct = np.diag(cm)
    class_total = cm.sum(axis=1)
    class_accuracy = class_correct / (class_total + 1e-12)

    # 选择Top-20易混类别（准确率最低的）
    all_indices = np.arange(len(cm))
    top20_misclass_idx = np.argsort(class_accuracy)[:topn]

    # 从剩余类别中选择Top-20优质类别（准确率最高的，且不与易混类别重叠）
    remaining_mask = np.ones(len(cm), dtype=bool)
    remaining_mask[top20_misclass_idx] = False
    remaining_indices = all_indices[remaining_mask]
    remaining_accuracy = class_accuracy[remaining_mask]

    if len(remaining_indices) >= topn:
        top20_good_idx_in_remaining = np.argsort(remaining_accuracy)[-topn:]
        top20_good_class_idx = remaining_indices[top20_good_idx_in_remaining]
    else:
        top20_good_class_idx = remaining_indices

    # 获取名称
    if class_names_zh:
        misclass_names = [f"{i}:{class_names_zh[i]}" for i in top20_misclass_idx]
        good_names = [f"{i}:{class_names_zh[i]}" for i in top20_good_class_idx]
    elif class_names_en:
        misclass_names = [f"{i}:{class_names_en[i]}" for i in top20_misclass_idx]
        good_names = [f"{i}:{class_names_en[i]}" for i in top20_good_class_idx]
    else:
        misclass_names = [str(i) for i in top20_misclass_idx]
        good_names = [str(i) for i in top20_good_class_idx]

    # 绘制 Top-20 易混类别热力图（显示完整行，不只是子矩阵）
    fig, axes = plt.subplots(2, 1, figsize=(24, 16))

    # 易混类别：显示这些类别的所有预测情况
    misclass_data = cm[top20_misclass_idx, :]
    sns.heatmap(misclass_data,
                annot=True,
                fmt='d',
                cmap='Reds',
                xticklabels=class_names_zh if class_names_zh else range(len(cm)),
                yticklabels=misclass_names,
                ax=axes[0],
                cbar_kws={'label': 'Count'})
    axes[0].set_title(f'Top-{topn} Most Confused Classes (Lowest Accuracy)',
                     fontsize=14, fontweight='bold')
    axes[0].set_xlabel('Predicted Class')
    axes[0].set_ylabel('True Class')

    # 优质类别
    good_data = cm[top20_good_class_idx, :]
    sns.heatmap(good_data,
                annot=True,
                fmt='d',
                cmap='Greens',
                xticklabels=class_names_zh if class_names_zh else range(len(cm)),
                yticklabels=good_names,
                ax=axes[1],
                cbar_kws={'label': 'Count'})
    axes[1].set_title(f'Top-{topn} Best Recognized Classes (Highest Accuracy)',
                     fontsize=14, fontweight='bold')
    axes[1].set_xlabel('Predicted Class')
    axes[1].set_ylabel('True Class')

    plt.tight_layout()
    plt.savefig(out_dir / "top20_analysis.png", dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[OK] Saved: {out_dir / 'top20_analysis.png'}")

    # 保存详细信息到JSON
    analysis_info = {
        "most_confused_classes": [
            {
                "class_id": int(idx),
                "en_name": class_names_en[idx] if class_names_en else None,
                "zh_name": class_names_zh[idx] if class_names_zh else None,
                "accuracy": float(class_accuracy[idx]),
                "total_samples": int(class_total[idx]),
                "correct": int(class_correct[idx])
            }
            for idx in top20_misclass_idx
        ],
        "best_recognized_classes": [
            {
                "class_id": int(idx),
                "en_name": class_names_en[idx] if class_names_en else None,
                "zh_name": class_names_zh[idx] if class_names_zh else None,
                "accuracy": float(class_accuracy[idx]),
                "total_samples": int(class_total[idx]),
                "correct": int(class_correct[idx])
            }
            for idx in top20_good_class_idx
        ]
    }

    with open(out_dir / "class_analysis.json", 'w', encoding='utf-8') as f:
        json.dump(analysis_info, f, ensure_ascii=False, indent=2)
    print(f"[OK] Saved: {out_dir / 'class_analysis.json'}")


def save_metrics_bar(metrics: dict, out_path: Path):
    """
    保存指标柱状图
    """
    labels = list(metrics.keys())
    values = [metrics[k] for k in labels]
    colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#3B1F2B']

    plt.figure(figsize=(10, 6))
    bars = plt.bar(labels, values, color=colors[:len(labels)], edgecolor='black', linewidth=1.2)

    # 在柱子上显示数值
    for bar, val in zip(bars, values):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'{val:.3f}',
                ha='center', va='bottom', fontsize=11, fontweight='bold')

    plt.ylim(0, 1.1)
    plt.title("Validation Metrics", fontsize=14, fontweight='bold', pad=15)
    plt.ylabel("Score", fontsize=12)
    plt.xlabel("Metric", fontsize=12)
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[OK] Saved: {out_path}")


def save_lowest_class_f1(per_f1: np.ndarray, class_names_zh=None, out_path: Path = None, topn=25):
    """
    保存 F1 最低的 topn 个类别
    """
    idx = np.argsort(per_f1)[:topn]
    vals = per_f1[idx]

    if class_names_zh:
        labels = [f"{i}:{class_names_zh[i]}" for i in idx]
    else:
        labels = [str(i) for i in idx]

    plt.figure(figsize=(14, 6))
    colors = plt.cm.Reds(0.3 + 0.7 * (1 - vals))  # 颜色随F1值变化
    bars = plt.bar(range(topn), vals, color=colors, edgecolor='black')

    # 添加数值标签
    for i, (bar, val) in enumerate(zip(bars, vals)):
        plt.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.01,
                f'{val:.3f}', ha='center', va='bottom', fontsize=9)

    plt.xticks(range(topn), labels, rotation=45, ha='right', fontsize=9)
    plt.ylim(0, 1.0)
    plt.title(f"Lowest {topn} Class F1 Score", fontsize=14, fontweight='bold')
    plt.xlabel("Class", fontsize=11)
    plt.ylabel("F1 Score", fontsize=11)
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[OK] Saved: {out_path}")


@torch.no_grad()
def main():
    ap = argparse.ArgumentParser(description="花卉分类模型评估脚本")
    ap.add_argument("--data_dir", default="flower_data", help="数据集根目录")
    ap.add_argument("--ckpt", default="outputs/best_model.pt", help="模型检查点路径")
    ap.add_argument("--batch_size", type=int, default=32)
    ap.add_argument("--out_dir", default="outputs", help="输出目录")
    ap.add_argument("--save_per_class_f1", action="store_true", help="是否输出最差类F1图")
    ap.add_argument("--class_names_json", default="flower_descriptions_complete.json",
                   help="类别名称JSON文件路径")
    ap.add_argument("--no_class_names", action="store_true", help="不使用类别名称（只用数字）")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[INFO] Device: {device}")

    # 加载类别名称
    class_names_en, class_names_zh = None, None
    if not args.no_class_names:
        class_names_en, class_names_zh = load_class_names(args.class_names_json)
        if class_names_zh:
            print(f"[INFO] Loaded {len(class_names_zh)} class names from {args.class_names_json}")

    # 验证集 transform
    tf = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406],
                             [0.229, 0.224, 0.225])
    ])

    valid_ds = datasets.ImageFolder(str(Path(args.data_dir) / "valid"), transform=tf)
    valid_dl = DataLoader(valid_ds, batch_size=args.batch_size, shuffle=False, num_workers=4)

    num_classes = len(valid_ds.classes)
    print(f"[INFO] Number of classes: {num_classes}")
    print(f"[INFO] Validation samples: {len(valid_ds)}")

    model, class_to_idx, img_size = load_model(args.ckpt, num_classes)
    model = model.to(device).eval()

    all_y = []
    all_logits = []
    top5_ok = 0
    total = 0

    # 逐批预测
    print("[INFO] Evaluating...")
    for x, y in valid_dl:
        x = x.to(device)
        logits = model(x).cpu().numpy()
        y_np = y.numpy()

        all_y.append(y_np)
        all_logits.append(logits)

        # Top-5 计算（向量化优化）
        top5 = np.argsort(-logits, axis=1)[:, :5]
        top5_ok += np.sum(top5 == y_np[:, None])
        total += len(y_np)

    y_true = np.concatenate(all_y)
    logits_all = np.concatenate(all_logits)
    y_pred = logits_all.argmax(axis=1)

    # 计算指标
    top1 = float((y_true == y_pred).mean())
    top5 = float(top5_ok / max(total, 1))

    # 混淆矩阵
    cm = np.zeros((num_classes, num_classes), dtype=np.int64)
    for t, p in zip(y_true, y_pred):
        cm[t, p] += 1

    # Macro 指标
    macro_p, macro_r, macro_f1, per_prec, per_rec, per_f1 = compute_metrics_from_cm(cm)

    metrics = {
        "Top-1": round(top1, 4),
        "Top-5": round(top5, 4),
        "Macro-P": round(macro_p, 4),
        "Macro-R": round(macro_r, 4),
        "Macro-F1": round(macro_f1, 4)
    }

    # 保存文本报告
    report_lines = [
        "=" * 50,
        "Flower Classification Evaluation Report",
        "=" * 50,
        f"Top-1 Accuracy:     {top1:.4f} ({top1*100:.2f}%)",
        f"Top-5 Accuracy:     {top5:.4f} ({top5*100:.2f}%)",
        f"Macro Precision:    {macro_p:.4f}",
        f"Macro Recall:       {macro_r:.4f}",
        f"Macro F1-Score:     {macro_f1:.4f}",
        f"Number of Classes:  {num_classes}",
        f"Validation Samples: {len(y_true)}",
        "=" * 50,
        "\nPer-Class F1 (Bottom 10):",
    ]

    # 添加最差的10个类别
    worst_idx = np.argsort(per_f1)[:10]
    for idx in worst_idx:
        name = class_names_zh[idx] if class_names_zh else f"Class_{idx}"
        report_lines.append(f"  {idx:3d} {name:20s}: F1={per_f1[idx]:.4f}")

    report_txt = "\n".join(report_lines)
    (out_dir / "report.txt").write_text(report_txt, encoding="utf-8")
    print(f"\n{report_txt}")

    # 保存JSON
    metrics_full = {
        "overall": metrics,
        "per_class": {
            "precision": per_prec.tolist(),
            "recall": per_rec.tolist(),
            "f1": per_f1.tolist()
        }
    }
    (out_dir / "metrics.json").write_text(
        json.dumps(metrics_full, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    # 保存可视化
    print("\n[INFO] Saving visualizations...")

    # 1. 混淆矩阵（中英文 + 原始/归一化）
    save_confusion_matrix_dual(cm, class_names_en, class_names_zh, out_dir)

    # 2. 指标柱状图
    save_metrics_bar(metrics, out_dir / "metrics.png")

    # 3. Top-20 分析
    save_top20_analysis(cm, out_dir, class_names_en, class_names_zh, topn=20)

    # 4. 最差F1类别（可选）
    if args.save_per_class_f1:
        save_lowest_class_f1(per_f1, class_names_zh, out_dir / "lowest_class_f1.png", topn=25)

    print(f"\n[OK] All results saved to: {out_dir.absolute()}")


if __name__ == "__main__":
    main()