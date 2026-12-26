import torch
import time
import numpy as np
from train import SimplePointNet, DEVICE, NUM_CLASSES

# 加载模型
model = SimplePointNet(num_classes=NUM_CLASSES)
model.load_state_dict(torch.load('best_model.pth', map_location='cpu'))
model.to('cpu') # 强制在 CPU 上测试
model.eval()

# 模拟输入 (1, 3, 1024)
dummy_input = torch.randn(1, 3, 1024)

# 预热
for _ in range(10):
    with torch.no_grad():
        model(dummy_input)

# 正式测试
num_runs = 1000
start_time = time.time()
with torch.no_grad():
    for _ in range(num_runs):
        _ = model(dummy_input)
end_time = time.time()

avg_time_ms = (end_time - start_time) / num_runs * 1000
print(f"⏱️ CPU 平均推理时间: {avg_time_ms:.2f} ms")
print(f"✅ 达标情况: {'通过 (<20ms)' if avg_time_ms < 20 else '未达标 (>20ms)'}")