# -*- coding: utf-8 -*-
import re
import json

with open(r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\龙族3_utf8.txt', 'r', encoding='utf-8') as f:
    content = f.read()

lines = content.split('\n')

# Find all chapter heading positions
chapters = []
for i, line in enumerate(lines):
    line_stripped = line.strip()
    m = re.match(r'^(第[一二三四五六七八九十百零]+(章|部).*)$|^(前传.*)$|^(楔子)$', line_stripped)
    if m:
        chapters.append({
            'start_line': i,
            'title': line_stripped
        })

# Add end position for each chapter
for idx in range(len(chapters)):
    if idx < len(chapters) - 1:
        chapters[idx]['end_line'] = chapters[idx+1]['start_line']
    else:
        chapters[idx]['end_line'] = len(lines)

# Save chapter metadata
with open(r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\chapter_meta.json', 'w', encoding='utf-8') as f:
    json.dump(chapters, f, ensure_ascii=False, indent=2)

# Check each chapter for 绘梨衣
print("=== Chapters with 绘梨衣 ===")
has_eiryi = []
no_eiryi = []
with open(r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\eiryi_check.txt', 'w', encoding='utf-8') as report:
    report.write("=== Chapters with 绘梨衣 ===\n")
    for ch in chapters:
        start = ch['start_line']
        end = ch['end_line']
        chap_text = '\n'.join(lines[start:end])
        if '绘梨衣' in chap_text:
            has_eiryi.append(ch)
            count = chap_text.count('绘梨衣')
            line = f"  YES: {ch['title']} (lines {start+1}-{end}, mentions: {count})\n"
            report.write(line)
            print(line)
        else:
            no_eiryi.append(ch)
            line = f"  NO: {ch['title']}\n"
            report.write(line)
            print(line)

    summary = f"\nTotal chapters with 绘梨衣: {len(has_eiryi)}\n"
    summary += f"Total chapters without 绘梨衣: {len(no_eiryi)}\n"
    report.write(summary)
    print(summary)

# Save results
with open(r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\has_eiryi.json', 'w', encoding='utf-8') as f:
    json.dump(has_eiryi, f, ensure_ascii=False, indent=2)
with open(r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\no_eiryi.json', 'w', encoding='utf-8') as f:
    json.dump(no_eiryi, f, ensure_ascii=False, indent=2)
