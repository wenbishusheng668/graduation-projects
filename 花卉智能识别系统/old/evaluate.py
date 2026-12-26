# evaluate.py
# -*- coding: utf-8 -*-

"""
功能：评估训练好的 best_model.pt，在 valid 集上输出指标与图
自动保存：
1）混淆矩阵 confusion_matrix.png
2）指标图 metrics.png（Top-1 / Top-5 / Macro Precision / Macro Recall / Macro F1）
3）文本报告 report.txt、结构化 metrics.json
4）（可选）lowest_class_f1.png：最差 25 类的 F1，用于论文分析“易混类别”
"""

import argparse
from pathlib import Path
import json
import numpy as np
import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
import matplotlib.pyplot as plt
import seaborn as sns
from model_zoo import build_model
def load_model(ckpt_path, num_classes):
    """
    从 best_model.pt 加载模型结构与参数
    注意：训练时我们保存了 class_to_idx（很关键）
    """
    ckpt = torch.load(ckpt_path, map_location="cpu")

    backbone = ckpt.get("backbone", "resnet50")
    m = build_model(backbone=backbone, num_classes=num_classes)

    # 加载权重
    m.load_state_dict(ckpt["model"], strict=True)

    return m, ckpt["class_to_idx"], ckpt.get("img_size", 224), backbone

def compute_metrics_from_cm(cm: np.ndarray):
    """
    根据混淆矩阵计算 Macro Precision / Recall / F1
    Macro：对每一类算 P/R/F1，再对 102 类求平均
    """
    eps = 1e-12
    tp = np.diag(cm).astype(np.float64)
    fp = cm.sum(axis=0).astype(np.float64) - tp
    fn = cm.sum(axis=1).astype(np.float64) - tp

    per_prec = tp / (tp + fp + eps)
    per_rec  = tp / (tp + fn + eps)
    per_f1   = 2 * per_prec * per_rec / (per_prec + per_rec + eps)

    macro_precision = float(np.mean(per_prec))
    macro_recall    = float(np.mean(per_rec))
    macro_f1        = float(np.mean(per_f1))

    return macro_precision, macro_recall, macro_f1, per_prec, per_rec, per_f1

def save_confusion_matrix(cm, out_path: Path):
    """
    保存混淆矩阵图（102类会很密集，但毕设要求“有图”完全满足）
    如果你想更清晰，可以后续做“归一化混淆矩阵”或只画 Top-20 易混类别
    """
    plt.figure(figsize=(10, 9))
    plt.imshow(cm, interpolation="nearest")
    plt.title("Confusion Matrix (valid)")
    plt.xlabel("pred")
    plt.ylabel("true")

    # 在每个方格中显示数字
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            plt.text(j, i, f'{cm[i, j]:d}', ha='center', va='center', color='white' if cm[i, j] > cm.max() / 2 else 'black')

    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()




def save_top20_misclass_and_good_class_heatmaps(cm, out_dir: Path, topn=20):
    """
    保存 Top-20 易混类别和 Top-20 不易混类别的热力图
    """
    # 计算每个类别的正确率和错误率
    class_correct = np.diag(cm)  # 每个类别的正确预测数
    class_total = cm.sum(axis=1)  # 每个类别的真实样本数
    class_accuracy = class_correct / class_total
    class_error = 1 - class_accuracy

    # 选择Top-20易混类别（错误率较高）
    top20_misclass_idx = np.argsort(class_error)[-topn:]

    # 选择Top-20不易混类别（正确率较高）
    top20_good_class_idx = np.argsort(class_accuracy)[-topn:]

    # 提取 Top-20 易混和不易混类别的混淆矩阵子矩阵
    misclass_cm = cm[top20_misclass_idx, :][:, top20_misclass_idx]
    good_class_cm = cm[top20_good_class_idx, :][:, top20_good_class_idx]

    # 绘制 Top-20 易混类别热力图
    plt.figure(figsize=(10, 8))
    sns.heatmap(misclass_cm, annot=True, fmt="d", cmap="Blues", xticklabels=top20_misclass_idx, yticklabels=top20_misclass_idx)
    plt.title("Top-20 Misclassified Classes Heatmap")
    plt.xlabel("Predicted Class")
    plt.ylabel("True Class")
    plt.tight_layout()
    plt.savefig(out_dir / "top20_misclass_heatmap.png", dpi=200)
    plt.close()

    # 绘制 Top-20 不易混类别热力图
    plt.figure(figsize=(10, 8))
    sns.heatmap(good_class_cm, annot=True, fmt="d", cmap="Blues", xticklabels=top20_good_class_idx, yticklabels=top20_good_class_idx)
    plt.title("Top-20 Good Classes Heatmap")
    plt.xlabel("Predicted Class")
    plt.ylabel("True Class")
    plt.tight_layout()
    plt.savefig(out_dir / "top20_good_class_heatmap.png", dpi=200)
    plt.close()


def save_metrics_bar(metrics: dict, out_path: Path):
    """
    保存指标柱状图：Top-1、Top-5、Macro-P、Macro-R、Macro-F1
    """
    labels = list(metrics.keys())
    values = [metrics[k] for k in labels]

    plt.figure(figsize=(9, 4.5))
    plt.bar(labels, values)
    plt.ylim(0, 1.0)
    plt.title("Metrics (valid)")
    plt.ylabel("score")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()

def save_lowest_class_f1(per_f1: np.ndarray, out_path: Path, topn=25):
    """
    可选：把 F1 最低的 topn 个类别画出来（0-based 索引）
    论文写“哪些类别最难分/原因是什么”特别有用
    """
    idx = np.argsort(per_f1)[:topn]
    vals = per_f1[idx]

    plt.figure(figsize=(10, 5))
    plt.bar([str(i) for i in idx], vals)
    plt.ylim(0, 1.0)
    plt.title(f"Lowest {topn} Class F1 (valid)")
    plt.xlabel("class index (0-based)")
    plt.ylabel("F1")
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()

@torch.no_grad()
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_dir", default="flower_data", help="数据集根目录")
    ap.add_argument("--ckpt", default="outputs/best_model.pt", help="训练输出的最好模型")
    ap.add_argument("--batch_size", type=int, default=32)
    ap.add_argument("--out_dir", default="outputs", help="评估输出目录")
    ap.add_argument("--save_per_class_f1", action="store_true", help="是否输出最差类F1图")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("[INFO] device:", device)

    # 验证集 transform（固定裁剪）
    tf = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485,0.456,0.406],
                             [0.229,0.224,0.225])
    ])

    valid_ds = datasets.ImageFolder(str(Path(args.data_dir) / "valid"), transform=tf)
    valid_dl = DataLoader(valid_ds, batch_size=args.batch_size, shuffle=False)

    num_classes = len(valid_ds.classes)
    model, class_to_idx, img_size, backbone = load_model(args.ckpt, num_classes)
    model = model.to(device).eval()
    print("[INFO] backbone:", backbone)

    all_y = []
    all_logits = []
    top5_ok = 0
    total = 0

    # 逐批预测
    for x, y in valid_dl:
        x = x.to(device)

        # logits: (B, C)
        logits = model(x).cpu().numpy()

        y_np = y.numpy()
        all_y.append(y_np)
        all_logits.append(logits)

        # Top-5 计算：每张图看真实标签是否在预测概率前5里
        top5 = np.argsort(-logits, axis=1)[:, :5]
        for i in range(len(y_np)):
            if y_np[i] in top5[i]:
                top5_ok += 1
        total += len(y_np)

    y_true = np.concatenate(all_y)
    logits_all = np.concatenate(all_logits)
    y_pred = logits_all.argmax(axis=1)

    # Top-1/Top-5
    top1 = float((y_true == y_pred).mean())
    top5 = float(top5_ok / max(total, 1))

    # 混淆矩阵
    cm = np.zeros((num_classes, num_classes), dtype=np.int64)
    for t, p in zip(y_true, y_pred):
        cm[t, p] += 1

    # Macro 指标
    macro_p, macro_r, macro_f1, per_prec, per_rec, per_f1 = compute_metrics_from_cm(cm)

    metrics = {
        "Top-1": top1,
        "Top-5": top5,
        "Macro-P": macro_p,
        "Macro-R": macro_r,
        "Macro-F1": macro_f1
    }

    # ===== 保存文本/JSON =====
    report_txt = (
        f"ACC(top-1): {top1:.4f}\n"
        f"ACC(top-5): {top5:.4f}\n"
        f"Macro Precision: {macro_p:.4f}\n"
        f"Macro Recall: {macro_r:.4f}\n"
        f"Macro F1: {macro_f1:.4f}\n"
        f"Num classes: {num_classes}\n"
    )
    (out_dir / "report.txt").write_text(report_txt, encoding="utf-8")
    (out_dir / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    # ===== 保存图 =====
    save_confusion_matrix(cm, out_dir / "confusion_matrix.png")
    save_metrics_bar(metrics, out_dir / "metrics.png")

    if args.save_per_class_f1:
        save_lowest_class_f1(per_f1, out_dir / "lowest_class_f1.png", topn=25)

    print(report_txt)
    print("[OK] saved:")
    print(" -", out_dir / "report.txt")
    print(" -", out_dir / "metrics.json")
    print(" -", out_dir / "confusion_matrix.png")
    print(" -", out_dir / "metrics.png")
    if args.save_per_class_f1:
        print(" -", out_dir / "lowest_class_f1.png")

if __name__ == "__main__":
    main()
