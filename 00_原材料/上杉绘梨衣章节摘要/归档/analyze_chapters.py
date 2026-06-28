import re
import json
import os

with open(r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\龙族3_utf8.txt', 'r', encoding='utf-8') as f:
    content = f.read()

lines = content.split('\n')

# Find all chapter headings
chapters_info = []
for i, line in enumerate(lines):
    line_stripped = line.strip()
    m = re.match(r'^(第[一二三四五六七八九十百零]+(章|部).*)$|^(前传.*)$|^(楔子)$', line_stripped)
    if m:
        chapters_info.append({
            'line': i,  # 0-based
            'title': line_stripped
        })

# Identify parts and chapters
# The structure seems to be: 前传, 第一部 (with chapters), 第二部, 第三部, etc.
print("=== 全部章节/部分 ===")
for idx, ch in enumerate(chapters_info):
    print(f"{idx+1}. Line {ch['line']+1}: {ch['title']}")

# Save for later use
with open(r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\chapters_info.json', 'w', encoding='utf-8') as f:
    json.dump(chapters_info, f, ensure_ascii=False, indent=2)
