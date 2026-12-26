# train_all_models.py
# -*- coding: utf-8 -*-

"""
功能：依次训练三个模型（ResNet50、DenseNet121、VGG16）
每个模型的训练记录和权重文件分别保存
输出目录结构：
outputs/
  resnet50/
    best_model.pt
    train_log.csv
    curves_loss.png
    curves_acc.png
  desnet101/
    best_model_desnet101.pt
    train_log.csv
    curves_loss.png
    curves_acc.png
  vgg16/
    best_model_vgg16.pt
    train_log.csv
    curves_loss.png
    curves_acc.png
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
from model_zoo import build_model, list_backbones, MODEL_CONFIGS


def build_dataloaders(data_dir: str, img_size=224, batch_size=32, num_workers=4):
    """
    构建训练/验证 DataLoader
    """
    # 训练增强
    train_tf = transforms.Compose([
        transforms.RandomResizedCrop(img_size),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(0.2, 0.2, 0.2, 0.1),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406],
                             [0.229, 0.224, 0.225])
    ])

    # 验证处理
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
    """验证函数：返回 (avg_loss, accuracy)"""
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
    """训练 1 个 epoch：返回 (avg_loss, accuracy)"""
    model.train()
    total_loss = 0.0
    correct = 0
    total = 0

    for x, y in dl:
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad(set_to_none=True)

        if scaler is not None:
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


def plot_curves(rows, out_dir: Path, backbone_name: str):
    """根据训练日志生成 loss/acc 曲线图并保存"""
    epochs = [r["epoch"] for r in rows]
    tr_loss = [r["train_loss"] for r in rows]
    va_loss = [r["valid_loss"] for r in rows]
    tr_acc = [r["train_acc"] for r in rows]
    va_acc = [r["valid_acc"] for r in rows]

    # loss 曲线
    plt.figure(figsize=(10, 6))
    plt.plot(epochs, tr_loss, label="train_loss", linewidth=2)
    plt.plot(epochs, va_loss, label="valid_loss", linewidth=2)
    plt.xlabel("Epoch", fontsize=12)
    plt.ylabel("Loss", fontsize=12)
    plt.title(f"{backbone_name} - Training & Validation Loss", fontsize=14)
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_dir / "curves_loss.png", dpi=200)
    plt.close()

    # acc 曲线
    plt.figure(figsize=(10, 6))
    plt.plot(epochs, tr_acc, label="train_acc", linewidth=2)
    plt.plot(epochs, va_acc, label="valid_acc", linewidth=2)
    plt.xlabel("Epoch", fontsize=12)
    plt.ylabel("Accuracy", fontsize=12)
    plt.title(f"{backbone_name} - Training & Validation Accuracy", fontsize=14)
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_dir / "curves_acc.png", dpi=200)
    plt.close()


def train_single_model(backbone: str, args, train_ds, valid_ds, train_dl, valid_dl, device):
    """
    训练单个模型
    返回：最佳准确率
    """
    print("\n" + "="*80)
    print(f"开始训练模型: {backbone} ({MODEL_CONFIGS[backbone]['label']})")
    print("="*80)

    # 为每个模型创建独立的输出目录
    model_out_dir = Path(args.out_dir) / backbone
    model_out_dir.mkdir(parents=True, exist_ok=True)

    num_classes = len(train_ds.classes)
    print(f"[INFO] 类别数: {num_classes}")
    print(f"[INFO] 输出目录: {model_out_dir}")

    # 构建模型
    model = build_model(backbone=backbone, num_classes=num_classes).to(device)
    
    # 计算模型参数量
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"[INFO] 总参数量: {total_params:,}")
    print(f"[INFO] 可训练参数: {trainable_params:,}")

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)

    # AMP scaler
    scaler = torch.cuda.amp.GradScaler() if (args.use_amp and device == "cuda") else None

    # 训练日志
    log_path = model_out_dir / "train_log.csv"
    rows = []

    best_acc = 0.0
    bad_epochs = 0
    
    # 根据模型类型确定权重文件名
    ckpt_name = f"best_model_{backbone}.pt"

    print(f"\n{'Epoch':^8} | {'Train Acc':^10} | {'Val Acc':^10} | {'Train Loss':^12} | {'Val Loss':^12} | {'LR':^10} | {'Time':^6}")
    print("-" * 90)

    with open(log_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "epoch", "train_loss", "train_acc", "valid_loss", "valid_acc", "lr", "sec"
        ])
        writer.writeheader()

        for epoch in range(1, args.epochs + 1):
            t0 = time.time()

            tr_loss, tr_acc = train_one_epoch(model, train_dl, device, criterion, optimizer, scaler)
            va_loss, va_acc = evaluate(model, valid_dl, device, criterion)

            scheduler.step()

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

                torch.save({
                    "model": model.state_dict(),
                    "class_to_idx": train_ds.class_to_idx,
                    "img_size": args.img_size,
                    "backbone": backbone,
                }, model_out_dir / ckpt_name)
                
                print(f"  ✓ 保存最优模型 (val_acc={best_acc:.4f})")

            else:
                bad_epochs += 1
                if bad_epochs >= args.patience:
                    print(f"\n[EARLY STOP] 连续 {args.patience} 轮验证集未提升，提前停止。")
                    break

    # 保存训练曲线图
    plot_curves(rows, model_out_dir, MODEL_CONFIGS[backbone]['label'])

    print("\n" + "-"*80)
    print(f"[完成] 模型: {backbone}")
    print(f"[最佳验证准确率] {best_acc:.4f}")
    print(f"[模型权重] {model_out_dir / ckpt_name}")
    print(f"[训练曲线] {model_out_dir / 'curves_loss.png'}, {model_out_dir / 'curves_acc.png'}")
    print("-"*80)

    return best_acc


def main():
    ap = argparse.ArgumentParser(description="依次训练多个模型进行对比")
    ap.add_argument("--data_dir", default="flower_data", help="数据集根目录")
    ap.add_argument("--epochs", type=int, default=20, help="最大训练轮数")
    ap.add_argument("--batch_size", type=int, default=32, help="batch size")
    ap.add_argument("--lr", type=float, default=3e-4, help="学习率")
    ap.add_argument("--img_size", type=int, default=224, help="输入图像尺寸")
    ap.add_argument("--num_workers", type=int, default=4, help="DataLoader workers")
    ap.add_argument("--out_dir", default="outputs", help="输出根目录")
    ap.add_argument("--patience", type=int, default=5, help="早停耐心值")
    ap.add_argument("--use_amp", action="store_true", help="是否启用AMP混合精度")
    ap.add_argument(
        "--models",
        nargs="+",
        default=["resnet50", "desnet101", "vgg16"],
        choices=list_backbones(),
        help="要训练的模型列表（默认全部训练）",
    )
    args = ap.parse_args()

    # 创建输出根目录
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("="*80)
    print("花卉分类模型批量训练系统")
    print("="*80)
    print(f"[设备] {device}")
    print(f"[待训练模型] {', '.join(args.models)}")
    print(f"[训练轮数] {args.epochs}")
    print(f"[批次大小] {args.batch_size}")
    print(f"[学习率] {args.lr}")
    print("="*80)

    # 构建数据加载器（所有模型共享）
    print("\n[1/2] 加载数据集...")
    train_ds, valid_ds, train_dl, valid_dl = build_dataloaders(
        args.data_dir, args.img_size, args.batch_size, args.num_workers
    )
    print(f"[INFO] 训练集大小: {len(train_ds)}")
    print(f"[INFO] 验证集大小: {len(valid_ds)}")

    # 依次训练每个模型
    results = {}
    for i, backbone in enumerate(args.models, 1):
        print(f"\n\n{'#'*80}")
        print(f"# 进度: [{i}/{len(args.models)}]")
        print(f"{'#'*80}")
        
        try:
            best_acc = train_single_model(
                backbone=backbone,
                args=args,
                train_ds=train_ds,
                valid_ds=valid_ds,
                train_dl=train_dl,
                valid_dl=valid_dl,
                device=device
            )
            results[backbone] = best_acc
        except Exception as e:
            print(f"\n[错误] 模型 {backbone} 训练失败: {str(e)}")
            import traceback
            traceback.print_exc()
            results[backbone] = None

    # 打印总结
    print("\n\n" + "="*80)
    print("训练完成总结")
    print("="*80)
    print(f"{'模型':<20} | {'标签':<30} | {'最佳验证准确率':<15}")
    print("-"*80)
    
    for backbone, acc in results.items():
        label = MODEL_CONFIGS[backbone]['label']
        acc_str = f"{acc:.4f}" if acc is not None else "训练失败"
        print(f"{backbone:<20} | {label:<30} | {acc_str:<15}")
    
    print("="*80)
    
    # 找出最佳模型
    valid_results = {k: v for k, v in results.items() if v is not None}
    if valid_results:
        best_model = max(valid_results, key=valid_results.get)
        print(f"\n🏆 最佳模型: {best_model} (准确率: {valid_results[best_model]:.4f})")
    
    print("\n所有模型的权重和训练记录已保存到 outputs/ 目录下对应的子文件夹中。")
    print("可以使用以下命令评估各个模型:")
    for backbone in args.models:
        ckpt_path = Path(args.out_dir) / backbone / f"best_model_{backbone}.pt"
        print(f"  python evaluate.py --ckpt {ckpt_path} --out_dir outputs/{backbone}")


if __name__ == "__main__":
    main()

#python train_all_models.py --models vgg16 --epochs 15 --batch_size 8 --lr 3e-4 --patience 4 --use_amp --num_workers 2
