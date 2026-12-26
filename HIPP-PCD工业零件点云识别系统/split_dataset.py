# split_dataset.py
import os
import random

DATASET_ROOT = './HIPP_PCD_Dataset'
TRAIN_RATIO = 0.8

train_list = []
test_list = []

classes = sorted([d for d in os.listdir(DATASET_ROOT) if os.path.isdir(os.path.join(DATASET_ROOT, d))])

for label_idx, class_name in enumerate(classes):
    class_path = os.path.join(DATASET_ROOT, class_name)
    files = sorted([f for f in os.listdir(class_path) if f.endswith('.ply')])

    random.shuffle(files)
    split_idx = int(len(files) * TRAIN_RATIO)

    train_files = files[:split_idx]
    test_files = files[split_idx:]

    # 格式: "相对路径 标签索引"
    for f in train_files:
        train_list.append(f"{class_name}/{f} {label_idx}")
    for f in test_files:
        test_list.append(f"{class_name}/{f} {label_idx}")

# 保存列表
with open('train.txt', 'w') as f:
    f.write('\n'.join(train_list))
with open('test.txt', 'w') as f:
    f.write('\n'.join(test_list))

print("数据集划分完成：train.txt 和 test.txt 已生成。")