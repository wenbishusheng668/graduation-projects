import open3d as o3d
pcd = o3d.io.read_point_cloud('./HIPP_PCD_Dataset/shaft/shaft_0000.ply')
o3d.visualization.draw_geometries([pcd])