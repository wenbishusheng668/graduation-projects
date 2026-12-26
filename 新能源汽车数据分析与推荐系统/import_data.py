"""
数据导入脚本 - 将CSV数据导入到SQLite数据库
"""
import os
import sys
import django
import pandas as pd

# 设置Django环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', '新能源汽车数据可视化推荐系统.settings')
django.setup()

from myApp.models import carInfo, carDetail, Article, User

def import_car_info():
    """导入汽车基本信息"""
    print("开始导入汽车基本信息...")
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spiders', 'carInfo.csv')
    
    if not os.path.exists(csv_path):
        print(f"文件不存在: {csv_path}")
        return
    
    try:
        df = pd.read_csv(csv_path)
        print(f"读取到 {len(df)} 条汽车信息记录")
        
        # 清空现有数据
        carInfo.objects.all().delete()
        
        # 导入数据
        count = 0
        for _, row in df.iterrows():
            try:
                carInfo.objects.create(
                    carName=str(row.get('carName', '')),
                    carImage=str(row.get('carImage', '')),
                    detailLink=str(row.get('detailLink', '')),
                    carTags=str(row.get('carTags', '')),
                    totalTags=str(row.get('totalTags', '')),
                    money=str(row.get('money', '')),
                    quickly=str(row.get('quickly', '')),
                    speed100=str(row.get('speed100', '')),
                    OTA=str(row.get('OTA', '')),
                    batteryTotal=str(row.get('batteryTotal', '')),
                    autoPlay=str(row.get('autoPlay', '')),
                    fuel=str(row.get('fuel', ''))
                )
                count += 1
            except Exception as e:
                print(f"导入第{count+1}条记录时出错: {e}")
                continue
        
        print(f"成功导入 {count} 条汽车基本信息")
    except Exception as e:
        print(f"导入汽车基本信息失败: {e}")

def import_car_detail():
    """导入汽车详细信息"""
    print("\n开始导入汽车详细信息...")
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spiders', 'carDetail.csv')
    
    if not os.path.exists(csv_path):
        print(f"文件不存在: {csv_path}")
        return
    
    try:
        df = pd.read_csv(csv_path)
        print(f"读取到 {len(df)} 条汽车详细记录")
        
        # 清空现有数据
        carDetail.objects.all().delete()
        
        # 导入数据
        count = 0
        for _, row in df.iterrows():
            try:
                carDetail.objects.create(
                    carName=str(row.get('carName', '')),
                    fuel=str(row.get('fuel', '')),
                    batteryTotal=str(row.get('batteryTotal', '')),
                    money=str(row.get('money', '')),
                    configuration=str(row.get('configuration', '')),
                    tags=str(row.get('tags', '')),
                    c_id=str(row.get('c_id', ''))
                )
                count += 1
            except Exception as e:
                print(f"导入第{count+1}条记录时出错: {e}")
                continue
        
        print(f"成功导入 {count} 条汽车详细信息")
    except Exception as e:
        print(f"导入汽车详细信息失败: {e}")

def import_articles():
    """导入文章/评论数据"""
    print("\n开始导入文章数据...")
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spiders', 'article.csv')
    
    if not os.path.exists(csv_path):
        print(f"文件不存在: {csv_path}")
        return
    
    try:
        df = pd.read_csv(csv_path)
        print(f"读取到 {len(df)} 条文章记录")
        
        # 清空现有数据
        Article.objects.all().delete()
        
        # 导入数据
        count = 0
        for _, row in df.iterrows():
            try:
                Article.objects.create(
                    title=str(row.get('title', '')),
                    content=str(row.get('content', '')),
                    img=str(row.get('img', '')),
                    likeNum=str(row.get('likeNum', '')),
                    commentsLen=str(row.get('commentsLen', '')),
                    authorName=str(row.get('authorName', '')),
                    authorAvatar=str(row.get('authorAvatar', ''))
                )
                count += 1
            except Exception as e:
                print(f"导入第{count+1}条记录时出错: {e}")
                continue
        
        print(f"成功导入 {count} 条文章数据")
    except Exception as e:
        print(f"导入文章数据失败: {e}")

def main():
    print("="*60)
    print("新能源汽车数据导入工具")
    print("="*60)
    
    import_car_info()
    import_car_detail()
    import_articles()
    
    print("\n" + "="*60)
    print("数据导入完成！")
    print("="*60)
    
    # 显示统计信息
    print(f"\n数据统计:")
    print(f"  - 汽车基本信息: {carInfo.objects.count()} 条")
    print(f"  - 汽车详细信息: {carDetail.objects.count()} 条")
    print(f"  - 文章数据: {Article.objects.count()} 条")
    print(f"  - 用户数据: {User.objects.count()} 条")

if __name__ == '__main__':
    main()
