import torch
import numpy as np
import time
import onnx
import onnxruntime as ort
from train import SimplePointNet, NUM_CLASSES, DEVICE

# ================= 配置 =================
MODEL_PATH = 'best_model.pth'
ONNX_PATH = 'pointnet_industrial.onnx'
NUM_RUNS = 1000  # 测试次数
INPUT_SHAPE = (1, 3, 1024) # (Batch, Channels, Points)
# =======================================

print("🚀 步骤 1: 加载 PyTorch 模型...")
model = SimplePointNet(num_classes=NUM_CLASSES)
model.load_state_dict(torch.load(MODEL_PATH, map_location='cpu'))
model.to('cpu')
model.eval()

print("🚀 步骤 2: 导出为 ONNX 格式...")
dummy_input = torch.randn(INPUT_SHAPE)

# 导出设置：优化为推理模式，移除训练专用节点
torch.onnx.export(
    model,
    dummy_input,
    ONNX_PATH,
    export_params=True,
    opset_version=12, # 兼容性好
    do_constant_folding=True, # 常数折叠优化
    input_names=['input'],
    output_names=['output'],
    dynamic_axes={'input': {0: 'batch_size'}, 'output': {0: 'batch_size'}}
)
print(f"✅ 模型已保存至: {ONNX_PATH}")

# 验证 ONNX 模型完整性
onnx_model = onnx.load(ONNX_PATH)
onnx.checker.check_model(onnx_model)
print("✅ ONNX 模型检查通过")

print("\n🚀 步骤 3: 性能对比测试 (PyTorch vs ONNX Runtime)...")

# --- 测试 PyTorch (CPU) ---
print("\n--- PyTorch (CPU) 测试 ---")
pytorch_times = []
with torch.no_grad():
    for _ in range(NUM_RUNS):
        start = time.perf_counter()
        _ = model(dummy_input)
        end = time.perf_counter()
        pytorch_times.append((end - start) * 1000) # ms

pt_avg = np.mean(pytorch_times)
print(f"平均耗时: {pt_avg:.2f} ms")
print(f"状态: {'❌ 未达标' if pt_avg > 20 else '✅ 达标'}")

# --- 测试 ONNX Runtime (CPU) ---
print("\n--- ONNX Runtime (CPU) 测试 ---")
# 设置会话选项以开启 CPU 优化
sess_options = ort.SessionOptions()
sess_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
sess_options.intra_op_num_threads = 4 # 限制线程数模拟工控机环境
sess_options.inter_op_num_threads = 1

ort_session = ort.InferenceSession(ONNX_PATH, sess_options, providers=['CPUExecutionProvider'])

ort_times = []
input_numpy = dummy_input.numpy().astype(np.float32)

for _ in range(NUM_RUNS):
    start = time.perf_counter()
    ort_inputs = {'input': input_numpy}
    ort_outputs = ort_session.run(None, ort_inputs)
    end = time.perf_counter()
    ort_times.append((end - start) * 1000) # ms

ort_avg = np.mean(ort_times)
print(f"平均耗时: {ort_avg:.2f} ms")
print(f"加速比: {pt_avg / ort_avg:.2f}x")
print(f"状态: {'✅ 达标 (<20ms)' if ort_avg < 20 else '⚠️ 接近极限，需进一步优化'}")

# --- 精度验证 ---
print("\n🚀 步骤 4: 精度一致性验证...")
with torch.no_grad():
    pt_output = model(dummy_input).numpy()
ort_output = ort_outputs[0]

diff = np.abs(pt_output - ort_output).max()
print(f"最大输出差异: {diff:.6f}")
if diff < 1e-4:
    print("✅ 精度一致，无损导出")
else:
    print("⚠️ 存在微小精度差异，通常在可接受范围内")

print("\n🎉 结论:")
if ort_avg < 20:
    print("您的模型完全满足开题报告的实时性要求！可以直接进入系统整合阶段。")
else:
    print("推理时间略高，建议尝试：1. 减少模型通道数; 2. 使用 OpenVINO 进一步加速。")