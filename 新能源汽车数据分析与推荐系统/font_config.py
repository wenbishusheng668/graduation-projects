"""
字体和上标字符统一配置模块
解决中文显示和上标（如R²）显示问题
"""
import matplotlib
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# ==================== 中文字体配置 ====================
# 配置中文字体 - 使用多个备选确保兼容性
plt.rcParams['font.sans-serif'] = [
    'Microsoft YaHei',  # 微软雅黑（现代，推荐）
    'SimHei',           # 黑体（Windows默认）
    'SimSun',           # 宋体
    'KaiTi',            # 楷体
    'FangSong',         # 仿宋
    'STHeiti',          # 华文黑体
]

# 解决负号显示问题
plt.rcParams['axes.unicode_minus'] = False

# 设置默认字体大小
plt.rcParams['font.size'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['xtick.labelsize'] = 11
plt.rcParams['ytick.labelsize'] = 11
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['figure.dpi'] = 100

# ==================== 上标字符处理 ====================
def fix_superscript(text):
    """
    将上标字符替换为LaTeX数学模式格式
    例如: 'R² Score' -> r'R$^2$ Score'
    """
    replacements = {
        '²': r'$^2$',
        '³': r'$^3$',
        '¹': r'$^1$',
        '⁰': r'$^0$',
        '⁴': r'$^4$',
        '⁵': r'$^5$',
        '⁶': r'$^6$',
        '⁷': r'$^7$',
        '⁸': r'$^8$',
        '⁹': r'$^9$',
    }
    
    for old, new in replacements.items():
        text = str(text).replace(old, new)
    
    return text

def safe_title(text, **kwargs):
    """
    安全设置标题（自动处理上标）
    使用示例: safe_title(ax, 'R² Score = 0.85')
    """
    fixed_text = fix_superscript(text)
    # 如果包含$，添加r前缀处理
    if '$' in fixed_text and not text.startswith('r'):
        return fixed_text
    return fixed_text

# ==================== 使用说明 ====================
print("="*80)
print("✓ 字体配置模块已加载")
print("="*80)
print(f"中文字体: {plt.rcParams['font.sans-serif'][0]}")
print(f"负号处理: 已启用")
print(f"上标处理: 自动转换为LaTeX格式")
print("\n" + "="*80)
print("重要：上标字符正确用法")
print("="*80)
print("""
问题: 'R² Score' 显示为 'R□ Score' (字体不支持上标²)

解决方案 - 使用fix_superscript()函数:

方法1: 自动处理（推荐）
  from font_config import fix_superscript
  title = fix_superscript('R² Score = 0.85')
  ax.set_title(title)

方法2: 手动使用LaTeX格式
  ax.set_title(r'R$^2$ Score = 0.85')  # 注意r前缀

方法3: 使用Unicode转义
  ax.set_title('R\\u00b2 Score = 0.85')

常见替换:
  R² → r'R$^2$' 或 fix_superscript('R²')
  m² → r'$m^2$'
  km² → r'$km^2$'
  x² → r'$x^2$'
  速度m/s² → r'速度$m/s^2$'
""")
print("="*80)
