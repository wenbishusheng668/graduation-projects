# train.py
# -*- coding: utf-8 -*-

"""
功能：使用 PyTorch 迁移学习训练 ResNet50，对你的 Oxford 102 花数据结构进行训练
你的数据集结构：
flower_data/
  train/
    1/xxx.jpg
    2/xxx.jpg
    ...
    102/xxx.jpg
  valid/
    1/xxx.jpg
    ...
输出：
outputs/
  best_model.pt          # 验证集准确率最高的模型
  train_log.csv          # 每个 epoch 的 loss/acc
  curves_loss.png        # loss 曲线图
  curves_acc.png         # acc 曲线图

训练策略：
- ImageNet 预训练 ResNet50
- 数据增强：随机裁剪、翻转、旋转、颜色扰动（提升泛化）
- AdamW + CosineAnnealingLR
- Early Stopping：验证集若持续不提升则提前停止（节省时间）
- AMP混合精度（可选，GPU下更快）
"""

import os
import csv
import time
import argparse
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
import matplotlib.pyplot as plt
from model_zoo import build_model, list_backbones

def build_dataloaders(data_dir: str, img_size=224, batch_size=32, num_workers=4):
    """
    构建训练/验证 DataLoader
    - datasets.ImageFolder 会把子文件夹名作为类别名（你的就是 "1".."102"）
    - class_to_idx 会保存：{"1":0, "10":1, ...}（注意字符串排序）
      所以我们训练时不用手动管顺序，预测时读取 ckpt 的 class_to_idx 反查即可
    """

    # 训练增强：让模型见到更多变化（背景/光照/角度）
    train_tf = transforms.Compose([
        transforms.RandomResizedCrop(img_size),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(0.2, 0.2, 0.2, 0.1),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406],
                             [0.229, 0.224, 0.225])
    ])

    # 验证不做随机增强，保证可比性
    valid_tf = transforms.Compose([
        transforms.Resize(int(img_size * 1.15)),
        transforms.CenterCrop(img_size),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406],
                             [0.229, 0.224, 0.225])
    ])

    train_ds = datasets.ImageFolder(os.path.join(data_dir, "train"), transform=train_tf)
    valid_ds = datasets.ImageFolder(os.path.join(data_dir, "valid"), transform=valid_tf)

    train_dl = DataLoader(train_ds, batch_size=batch_size, shuffle=True,
                          num_workers=num_workers, pin_memory=True)
    valid_dl = DataLoader(valid_ds, batch_size=batch_size, shuffle=False,
                          num_workers=num_workers, pin_memory=True)

    return train_ds, valid_ds, train_dl, valid_dl

@torch.no_grad()
def evaluate(model, dl, device, criterion):
    """
    验证函数：返回 (avg_loss, accuracy)
    """
    model.eval()
    total_loss = 0.0
    correct = 0
    total = 0

    for x, y in dl:
        x, y = x.to(device), y.to(device)
        logits = model(x)
        loss = criterion(logits, y)

        total_loss += loss.item() * x.size(0)
        pred = logits.argmax(1)
        correct += (pred == y).sum().item()
        total += x.size(0)

    return total_loss / max(total, 1), correct / max(total, 1)

def train_one_epoch(model, dl, device, criterion, optimizer, scaler=None):
    """
    训练 1 个 epoch：返回 (avg_loss, accuracy)
    scaler 不为空：启用 AMP 混合精度（GPU更快）
    """
    model.train()
    total_loss = 0.0
    correct = 0
    total = 0

    for x, y in dl:
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad(set_to_none=True)

        if scaler is not None:
            # AMP：减少显存/提升速度
            with torch.cuda.amp.autocast():
                logits = model(x)
                loss = criterion(logits, y)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
        else:
            logits = model(x)
            loss = criterion(logits, y)
            loss.backward()
            optimizer.step()

        total_loss += loss.item() * x.size(0)
        pred = logits.argmax(1)
        correct += (pred == y).sum().item()
        total += x.size(0)

    return total_loss / max(total, 1), correct / max(total, 1)

def plot_curves(rows, out_dir: Path):
    """
    根据训练日志 rows 生成 loss/acc 曲线图并保存
    """
    epochs = [r["epoch"] for r in rows]
    tr_loss = [r["train_loss"] for r in rows]
    va_loss = [r["valid_loss"] for r in rows]
    tr_acc  = [r["train_acc"] for r in rows]
    va_acc  = [r["valid_acc"] for r in rows]

    # loss 曲线
    plt.figure()
    plt.plot(epochs, tr_loss, label="train_loss")
    plt.plot(epochs, va_loss, label="valid_loss")
    plt.xlabel("epoch")
    plt.ylabel("loss")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "curves_loss.png", dpi=200)
    plt.close()

    # acc 曲线
    plt.figure()
    plt.plot(epochs, tr_acc, label="train_acc")
    plt.plot(epochs, va_acc, label="valid_acc")
    plt.xlabel("epoch")
    plt.ylabel("accuracy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "curves_acc.png", dpi=200)
    plt.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_dir", default="flower_data", help="数据集根目录")
    ap.add_argument("--epochs", type=int, default=20, help="最大训练轮数")
    ap.add_argument("--batch_size", type=int, default=32, help="batch size")
    ap.add_argument("--lr", type=float, default=3e-4, help="学习率")
    ap.add_argument("--img_size", type=int, default=224, help="输入图像尺寸")
    ap.add_argument("--num_workers", type=int, default=4, help="DataLoader workers")
    ap.add_argument("--out_dir", default="outputs", help="输出目录")
    ap.add_argument("--patience", type=int, default=5, help="早停耐心值：连续多少轮不提升就停止")
    ap.add_argument("--use_amp", action="store_true", help="是否启用AMP混合精度（建议GPU开启）")
    ap.add_argument(
        "--backbone",
        default="resnet50",
        choices=list_backbones(),
        help="模型骨干网络",
    )
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("[INFO] device:", device)

    train_ds, valid_ds, train_dl, valid_dl = build_dataloaders(
        args.data_dir, args.img_size, args.batch_size, args.num_workers
    )

    # 类别数：按 ImageFolder 实际检测（你应为 102）
    num_classes = len(train_ds.classes)
    print("[INFO] num_classes:", num_classes)

    model = build_model(backbone=args.backbone, num_classes=num_classes).to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)

    # AMP scaler（仅在GPU并且 use_amp 时启用）
    scaler = torch.cuda.amp.GradScaler() if (args.use_amp and device == "cuda") else None

    # 训练日志
    log_path = out_dir / "train_log.csv"
    rows = []

    best_acc = 0.0
    bad_epochs = 0

    with open(log_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "epoch", "train_loss", "train_acc", "valid_loss", "valid_acc", "lr", "sec"
        ])
        writer.writeheader()

        for epoch in range(1, args.epochs + 1):
            t0 = time.time()

            tr_loss, tr_acc = train_one_epoch(model, train_dl, device, criterion, optimizer, scaler)
            va_loss, va_acc = evaluate(model, valid_dl, device, criterion)

            scheduler.step()  # 更新学习率

            sec = int(time.time() - t0)
            lr_now = optimizer.param_groups[0]["lr"]

            row = {
                "epoch": epoch,
                "train_loss": tr_loss,
                "train_acc": tr_acc,
                "valid_loss": va_loss,
                "valid_acc": va_acc,
                "lr": lr_now,
                "sec": sec,
            }
            writer.writerow(row)
            f.flush()
            rows.append(row)

            print(f"epoch {epoch:02d} | "
                  f"tr_acc={tr_acc:.4f} va_acc={va_acc:.4f} | "
                  f"tr_loss={tr_loss:.4f} va_loss={va_loss:.4f} | "
                  f"lr={lr_now:.2e} | {sec}s")

            # 保存验证集最优模型
            if va_acc > best_acc:
                best_acc = va_acc
                bad_epochs = 0

                ckpt_name = "best_model.pt" if args.backbone == "resnet50" else f"best_model_{args.backbone}.pt"
                torch.save({
                    "model": model.state_dict(),
                    "class_to_idx": train_ds.class_to_idx,  # 关键：预测时映射回来用
                    "img_size": args.img_size,
                    "backbone": args.backbone,
                }, out_dir / ckpt_name)

            else:
                bad_epochs += 1
                if bad_epochs >= args.patience:
                    print(f"[EARLY STOP] 连续 {args.patience} 轮验证集未提升，提前停止。")
                    break

    # 保存训练曲线图
    plot_curves(rows, out_dir)

    print("[OK] best_valid_acc =", best_acc)
    if args.backbone == "resnet50":
        print("[OK] saved model:", out_dir / "best_model.pt")
    else:
        print("[OK] saved model:", out_dir / f"best_model_{args.backbone}.pt")
    print("[OK] saved curves:", out_dir / "curves_loss.png", out_dir / "curves_acc.png")

if __name__ == "__main__":
    main()
