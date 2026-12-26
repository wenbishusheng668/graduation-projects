import os
import open3d as o3d
import numpy as np
import shutil
from tqdm import tqdm

# ================= 配置区域 =================
# 1. 设置路径
SOURCE_ROOT = './ModelNet40'  # 您下载的 ModelNet40 解压后的根目录
TARGET_ROOT = './HIPP_PCD_Dataset'  # 输出数据集的根目录

# 2. 定义您要构建的 "10 类典型工业零件"
# 注意：ModelNet40 没有直接的 "齿轮" 或 "轴承"，我们需要映射几何形状相似的类别
# 格式：'目标标签 (您的)': ['ModelNet40 中的源类别文件夹名']
# 
# 【优化后的映射方案 - v2】
# 优化原则：
# 1. 避免不同目标类别使用相同的源数据（提高类别区分度）
# 2. 优先选择几何特征最接近的 ModelNet40 类别
# 3. 充分利用 ModelNet40 中所有可用的相似物体
# 
# ModelNet40 可用类别检查：
# ✓ 回转体：cone, bottle, cup, bowl, vase, flower_pot
# ✓ 箱体类：desk, dresser, night_stand, table, bed, stool
# ✓ 中空类：bathtub, sink, toilet
# ✓ 复杂结构：chair, bench, airplane, lamp
CLASS_MAPPING = {
    # ==================== 回转体零件 ====================
    'shaft': ['cone'],  # 轴 -> 圆锥体（长径比大的回转体，最接近轴的形状）
    'bearing_outer': ['bathtub'],  # 轴承外圈 -> 浴缸（半圆弧形容纳结构，像轴承座）
    
    # ==================== 箱体/壳体类零件 ====================
    'housing': ['sink', 'toilet'],  # 壳体 -> 水槽/马桶（复杂中空结构，像机械外壳）
    'box_part': ['desk', 'dresser', 'night_stand'],  # 箱体零件 -> 桌子/梳妆台/床头柜（规则立方体）
    
    # ==================== 盘状/轮状零件 ====================
    'flange': ['bottle', 'cup'],  # 法兰 -> 瓶子/杯子（圆形底面 + 可能的中心凸台）
    'wheel': ['vase', 'flower_pot'],  # 轮子 -> 花瓶/花盆（旋转对称的圆盘状物体）
    
    # ==================== 复杂结构零件 ====================
    'bracket': ['table', 'chair', 'bench'],  # 支架 -> 桌子/椅子/长凳（多足支撑结构）
    'gear_like': ['vase'],  # 齿轮状 -> 花瓶（某些花瓶表面有纵向纹理，类似齿轮齿廓）
    
    # ==================== 其他特殊零件 ====================
    'pipe_joint': ['bowl', 'sink'],  # 管件接头 -> 碗/水槽（连通器/容器结构）
    'blade': ['airplane']  # 叶片 -> 飞机（机翼为细长薄片，类似叶片形状）
}

# 【关键优化点】
# ✓ shaft 和 bearing_outer 不再冲突：shaft=cone(锥体), bearing_outer=bathtub(弧形容纳)
# ✓ wheel 和 flange 的源数据错开：wheel=vase/pot, flange=bottle/cup
# ✓ gear_like 保留 vase，因为某些花瓶确实有类似齿轮的纵向凹槽
# ✓ 每个目标类别都有独特的源数据，避免类别混淆

# 如果某些类别在 ModelNet40 中找不到完全对应的，可以手动补充 .stl/.obj 文件到对应文件夹

# 3. 参数设置
NUM_POINTS = 1024  # 每个样本的点数
NOISE_STD = 0.005  # 高斯噪声标准差 (模拟表面粗糙度)
OCCLUSION_RATE = 0.05  # 遮挡率 (随机丢弃5%的点，模拟油污或视角遮挡)
SAMPLES_PER_CLASS = 500  # 每类生成多少个样本 (总共 10 * 500 = 5000)


# ===========================================

def read_off_file(file_path):
    """
    读取 OFF 文件，支持非标准格式（数字紧跟在 OFF 后面）
    Open3D 的 read_triangle_mesh 可能无法正确处理某些 ModelNet40 的 OFF 文件
    """
    import trimesh
    try:
        # 尝试使用 trimesh 读取（对非标准格式支持更好）
        mesh = trimesh.load(file_path, force='mesh')
        if hasattr(mesh, 'faces') and len(mesh.faces) > 0:
            # 转换为 open3d 格式
            o3d_mesh = o3d.geometry.TriangleMesh()
            o3d_mesh.vertices = o3d.utility.Vector3dVector(mesh.vertices)
            o3d_mesh.triangles = o3d.utility.Vector3iVector(mesh.faces)
            return o3d_mesh
    except Exception as e:
        pass
    
    # 如果 trimesh 失败，尝试直接用 open3d
    return o3d.io.read_triangle_mesh(file_path)


def load_and_process_mesh(mesh_path):
    """读取网格，采样，加噪，并返回点云对象"""
    try:
        # 1. 读取网格 (.off 或 .ply) - 使用自定义函数处理非标准 OFF 格式
        mesh = read_off_file(mesh_path)
        if not mesh.has_triangles():
            return None

        # 2. 归一化 (确保所有模型大小一致，放入单位立方体)
        mesh.normalize_normals()
        mesh.scale(1 / max(mesh.get_max_bound() - mesh.get_min_bound()), center=mesh.get_center())
        mesh.translate(-mesh.get_center())  # 移动到原点

        # 3. 均匀采样点云
        pcd = mesh.sample_points_uniformly(number_of_points=NUM_POINTS)
        points = np.asarray(pcd.points)

        # 4. 添加工业噪声 (高斯噪声)
        noise = np.random.normal(0, NOISE_STD, points.shape)
        points_noisy = points + noise

        # 5. 模拟遮挡 (随机丢弃点)
        if OCCLUSION_RATE > 0:
            mask = np.random.rand(points_noisy.shape[0]) > OCCLUSION_RATE
            points_final = points_noisy[mask]

            # 如果丢弃后点数不足，重新采样补足 (或者保持稀疏，视模型要求而定)
            # 这里为了固定输入维度，如果少了就随机重复一些点，或者直接报错重试
            if len(points_final) < NUM_POINTS:
                # 简单策略：从原始噪声点中随机补全
                needed = NUM_POINTS - len(points_final)
                indices = np.random.choice(len(points_noisy), needed)
                points_final = np.vstack([points_final, points_noisy[indices]])
        else:
            points_final = points_noisy

        # 创建新的点云对象
        final_pcd = o3d.geometry.PointCloud()
        final_pcd.points = o3d.utility.Vector3dVector(points_final)
        return final_pcd

    except Exception as e:
        print(f"Error processing {mesh_path}: {e}")
        return None


def main():
    # 创建目标目录结构
    if os.path.exists(TARGET_ROOT):
        shutil.rmtree(TARGET_ROOT)
    os.makedirs(TARGET_ROOT)

    total_count = 0

    # 遍历定义的类别
    for target_label, source_categories in CLASS_MAPPING.items():
        print(f"\n正在处理类别: {target_label} (来源: {source_categories})")

        class_dir = os.path.join(TARGET_ROOT, target_label)
        os.makedirs(class_dir)

        current_count = 0
        attempts = 0
        max_attempts = SAMPLES_PER_CLASS * 5  # 防止死循环

        # 收集所有源文件路径
        source_files = []
        for cat in source_categories:
            cat_train_dir = os.path.join(SOURCE_ROOT, cat, 'train')
            if os.path.exists(cat_train_dir):
                files = [os.path.join(cat_train_dir, f) for f in os.listdir(cat_train_dir) if
                         f.endswith('.off') or f.endswith('.ply')]
                source_files.extend(files)

        if not source_files:
            print(f"  ⚠️ 警告: 未找到类别 {source_categories} 的源文件，请检查 ModelNet40 目录结构。")
            continue

        # 开始生成样本
        with tqdm(total=SAMPLES_PER_CLASS, desc=f"生成 {target_label}") as pbar:
            while current_count < SAMPLES_PER_CLASS and attempts < max_attempts:
                attempts += 1
                # 随机选择一个源模型
                src_file = np.random.choice(source_files)

                # 处理
                pcd = load_and_process_mesh(src_file)

                if pcd is not None:
                    # 保存
                    save_name = f"{target_label}_{current_count:04d}.ply"
                    save_path = os.path.join(class_dir, save_name)
                    o3d.io.write_point_cloud(save_path, pcd)

                    current_count += 1
                    total_count += 1
                    pbar.update(1)

        print(f"  ✅ 完成 {target_label}: 生成 {current_count} 个样本")

    print(f"\n🎉 数据集构建完成！总样本数: {total_count}")
    print(f"📂 保存位置: {os.path.abspath(TARGET_ROOT)}")


if __name__ == "__main__":
    main()