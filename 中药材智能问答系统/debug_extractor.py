"""调试知识抽取"""
import re

# 读取文件
with open('tcmoc-master/books/(6.1.1-02438.3).本草-本草经-本经辑本.《神农本草经》(三卷).吴普.魏.md', 'r', encoding='utf-8') as f:
    content = f.read()

# 测试正则
pattern = r'<篇名>(.+?)\n+内容：(.+?)(?=\n\n<篇名>|\n\n\n|$)'
matches = list(re.finditer(pattern, content, re.DOTALL))

print(f"总匹配数: {len(matches)}")
print("\n前5个匹配:")
for i, m in enumerate(matches[:5], 1):
    title = m.group(1).strip()
    body = m.group(2).strip()
    print(f"\n{i}. 篇名: {title}")
    print(f"   内容前50字: {body[:50]}")
    
    # 测试性味提取
    flavor_match = re.search(r'味([^，,]+)，([^。；]+)', body)
    if flavor_match:
        print(f"   味: {flavor_match.group(1)}, 性: {flavor_match.group(2)}")
    
    # 测试主治提取
    main_match = re.search(r'主([^。；]{5,100})', body)
    if main_match:
        print(f"   主治: {main_match.group(1)[:50]}")
