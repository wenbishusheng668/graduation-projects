import open3d as o3d
import numpy as np
import time
import onnxruntime as ort
import random

# 配置
ONNX_PATH = 'pointnet_industrial.onnx'
NUM_POINTS = 1024
SIMULATE_NOISE = True

# 初始化推理会话
sess_options = ort.SessionOptions()
sess_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
ort_session = ort.InferenceSession(ONNX_PATH, sess_options, providers=['CPUExecutionProvider'])


def preprocess_point_cloud(raw_points):
    """模拟真实的预处理流程：去噪 -> 下采样 -> 归一化"""
    start = time.perf_counter()

    # 1. 模拟去噪 (统计离群点移除 - 简化版)
    # 真实场景中这一步最耗时，这里用简单的阈值过滤模拟
    if SIMULATE_NOISE:
        mean = np.mean(raw_points, axis=0)
        dist = np.linalg.norm(raw_points - mean, axis=1)
        mask = dist < (np.mean(dist) + 2 * np.std(dist))
        points = raw_points[mask]
    else:
        points = raw_points

    # 2. 下采样/重采样到 1024 点
    if len(points) > NUM_POINTS:
        indices = np.random.choice(len(points), NUM_POINTS, replace=False)
        points = points[indices]
    elif len(points) < NUM_POINTS:
        indices = np.random.choice(len(points), NUM_POINTS - len(points), replace=True)
        padding = points[indices]
        points = np.vstack([points, padding])

    # 3. 归一化 (假设原始数据范围较大)
    # 简单中心化
    centroid = np.mean(points, axis=0)
    points = points - centroid
    # 缩放到单位球
    furthest_distance = np.max(np.linalg.norm(points, axis=1))
    if furthest_distance > 0:
        points = points / furthest_distance

    # 转置为 (3, 1024) 并转为 float32
    points = points.T.astype(np.float32)

    end = time.perf_counter()
    return points, (end - start) * 1000


def simulate_pipeline():
    total_times = []
    pre_times = []
    infer_times = []

    print("🔄 开始模拟 100 次端到端流水线...")

    for i in range(100):
        # 0. 模拟数据采集 (读取文件或相机帧，这里用随机生成模拟耗时)
        # 假设原始点云有 5000 个点，带噪声
        raw_data = np.random.randn(5000, 3).astype(np.float32) * 0.5

        loop_start = time.perf_counter()

        # 1. 预处理
        input_data, pre_time = preprocess_point_cloud(raw_data)
        pre_times.append(pre_time)

        # 2. 推理
        infer_start = time.perf_counter()
        ort_inputs = {'input': input_data[np.newaxis, :, :]}  # 增加 Batch 维度
        outputs = ort_session.run(None, ort_inputs)
        infer_time = (time.perf_counter() - infer_start) * 1000
        infer_times.append(infer_time)

        # 3. 后处理 (Argmax)
        label = np.argmax(outputs[0])
        # 后处理耗时忽略不计 (<0.1ms)

        total_time = (time.perf_counter() - loop_start) * 1000
        total_times.append(total_time)

    avg_total = np.mean(total_times)
    avg_pre = np.mean(pre_times)
    avg_infer = np.mean(infer_times)

    print("-" * 30)
    print(f"📊 平均预处理耗时: {avg_pre:.2f} ms")
    print(f"📊 平均推理耗时:   {avg_infer:.2f} ms")
    print(f"📊 平均总耗时:     {avg_total:.2f} ms")
    print("-" * 30)

    if avg_total <= 50:
        print("✅ 恭喜！端到端延迟满足 ≤ 50ms 的指标要求！")
    else:
        print("⚠️ 警告：总延迟超标。瓶颈通常在预处理阶段。")
        print("💡 优化建议：使用 C++ 重写预处理部分，或使用 Open3D 的 C++ 接口。")


if __name__ == "__main__":
    simulate_pipeline()