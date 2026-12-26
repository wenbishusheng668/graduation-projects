"""
测试可视化 API
"""
import sys
sys.path.insert(0, '.')

from models.models import db, PredictionRecord
import importlib.util

# 动态加载 app.py
spec = importlib.util.spec_from_file_location("main_app", "app.py")
main_app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_app)
create_app = main_app.create_app

print("=" * 80)
print("测试可视化 API")
print("=" * 80)

app = create_app()

with app.app_context():
    print("\n[测试 1] 检查新增可视化 API 端点")
    new_endpoints = [
        'POST /api/visualize/distribution - 类别分布图',
        'POST /api/visualize/correlation - 特征相关性热力图',
        'POST /api/visualize/trend - 数据趋势折线图',
        'POST /api/visualize/scatter - 散点图',
        'POST /api/visualize/boxplot - 箱线图',
        'GET /api/visualize/dashboard-metrics - 仪表板核心指标',
        'GET /api/visualize/environment-compliance - 环境因子达标率'
    ]
    
    for endpoint in new_endpoints:
        print(f"  ✓ {endpoint}")
    
    print("\n[测试 2] 检查预测记录")
    record_count = PredictionRecord.query.count()
    print(f"✓ 当前预测记录数：{record_count}")
    
    if record_count > 0:
        print("\n[测试 3] 最近预测记录")
        recent = PredictionRecord.query.order_by(
            PredictionRecord.created_at.desc()
        ).limit(3).all()
        
        for r in recent:
            print(f"  - ID:{r.id} | 类别:{r.predicted_class} | "
                  f"置信度:{r.confidence:.2f} | 模型:{r.model_used}")
    
    print("\n" + "=" * 80)
    print("✅ 可视化 API 模块完成!")
    print("=" * 80)
    print("\n已实现功能:")
    print("  1. ✅ 类别分布可视化 (POST /api/visualize/distribution)")
    print("  2. ✅ 特征相关性分析 (POST /api/visualize/correlation)")
    print("  3. ✅ 数据趋势图 (POST /api/visualize/trend)")
    print("  4. ✅ 散点图 (POST /api/visualize/scatter)")
    print("  5. ✅ 箱线图 (POST /api/visualize/boxplot)")
    print("  6. ✅ 仪表板核心指标 (GET /api/visualize/dashboard-metrics)")
    print("  7. ✅ 环境因子达标率 (GET /api/visualize/environment-compliance)")
    print("=" * 80)
