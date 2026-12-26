"""
检查系统中可用的中文字体
"""
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt

print("="*80)
print("系统中可用的中文字体")
print("="*80)

# 获取所有字体
fonts = fm.fontManager.ttflist

# 筛选常见中文字体
chinese_fonts = []
common_chinese = ['SimHei', 'Microsoft YaHei', 'SimSun', 'KaiTi', 'FangSong', 
                  'YouYuan', 'STHeiti', 'STKaiti', 'STFangsong', 'STXihei',
                  'PingFang', 'Hei', 'Song', 'Kai', 'Fang']

for font in fonts:
    font_name = font.name
    # 检查是否包含中文字体关键词
    if any(keyword in font_name for keyword in ['hei', 'song', 'kai', 'fang', 'yahei', 'ming', 'gothic', 'sun']):
        chinese_fonts.append((font_name, font.fname))

# 去重并排序
chinese_fonts = sorted(set(chinese_fonts), key=lambda x: x[0])

print(f"\n找到 {len(chinese_fonts)} 个可能的中文字体:\n")
for i, (name, path) in enumerate(chinese_fonts[:20], 1):
    print(f"{i:2d}. {name:30s} - {path}")

# 测试几个常用字体
print("\n" + "="*80)
print("测试常用字体显示效果")
print("="*80)

test_fonts = ['SimHei', 'Microsoft YaHei', 'SimSun', 'KaiTi']

for font_name in test_fonts:
    try:
        plt.figure(figsize=(6, 2))
        plt.title(f'测试字体: {font_name}\nR² Score = 0.8564 (含上标)', 
                 fontname=font_name if font_name in [f[0] for f in chinese_fonts] else 'sans-serif',
                 fontsize=14)
        plt.text(0.5, 0.5, f'R² Score = 0.8564\n新能源汽车购买行为研究', 
                fontsize=12, ha='center', fontname=font_name if font_name in [f[0] for f in chinese_fonts] else 'sans-serif')
        plt.axis('off')
        filename = f'test_font_{font_name.replace(" ", "_")}.png'
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ {font_name:20s} - 已生成测试图: {filename}")
    except Exception as e:
        print(f"✗ {font_name:20s} - 错误: {e}")

print("\n请查看生成的图片，选择显示效果最好的字体！")
print("\n推荐配置（在代码开头添加）:")
print("""
# 方案1: 使用SimHei（黑体）- Windows系统默认
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 方案2: 使用Microsoft YaHei（微软雅黑）- 更现代
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

# 方案3: 多个字体备选（推荐）
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'SimSun', 'KaiTi']
plt.rcParams['axes.unicode_minus'] = False
""")
