# -*- coding: utf-8 -*-
"""
Extract chapters with 绘梨衣 from 龙族3·黑月之潮.
For chapters WITH 绘梨衣: include full original text
For chapters WITHOUT 绘梨衣: just note "本章未出场"
Generate output file with all chapters in order.
"""
import re
import json

INPUT = r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\龙族3_utf8.txt'
OUTPUT = r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\绘梨衣章节提取_完整版.txt'
OUTPUT_SIMPLE = r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\绘梨衣章节提取_仅出场章节.txt'

with open(INPUT, 'r', encoding='utf-8') as f:
    content = f.read()

lines = content.split('\n')

# Find chapter headings
chapters_raw = []
for i, line in enumerate(lines):
    line_stripped = line.strip()
    m = re.match(r'^(第[一二三四五六七八九十百零]+(章|部).*)$|^(前传.*)$|^(楔子)$', line_stripped)
    if m:
        chapters_raw.append({'start_line': i, 'title': line_stripped})

# Compute end lines
for idx in range(len(chapters_raw)):
    if idx < len(chapters_raw) - 1:
        chapters_raw[idx]['end_line'] = chapters_raw[idx+1]['start_line']
    else:
        chapters_raw[idx]['end_line'] = len(lines)

# Determine part structure
chapters = []
current_part = None
for ch in chapters_raw:
    title = ch['title']
    # Check if this is a part indicator
    part_match = re.match(r'^(第[一二三四五六七八九十]+部)', title)
    if part_match and len(title) < 8:
        current_part = title
    else:
        ch['part'] = current_part
        chapters.append(ch)

print(f"Total chapters parsed: {len(chapters)}")

# For each chapter, extract text and check 绘梨衣
with open(OUTPUT, 'w', encoding='utf-8') as out_all:
    with open(OUTPUT_SIMPLE, 'w', encoding='utf-8') as out_simple:
        for idx, ch in enumerate(chapters):
            start = ch['start_line']
            end = ch['end_line']
            chap_lines = lines[start:end]
            chap_text = '\n'.join(chap_lines)
            title = ch['title']

            has_eiryi = '绘梨衣' in chap_text
            mentions = chap_text.count('绘梨衣') if has_eiryi else 0

            # Write to complete version
            out_all.write('————————————————\n\n')

            if has_eiryi:
                out_all.write(f'{title}\n\n')
                out_all.write('【剧情概括】\n')
                out_all.write('（待补充）\n\n')
                out_all.write('【原文】\n')
                # Write full chapter text (skip the title line since we already wrote it)
                out_all.write(chap_text)
                out_all.write('\n\n')

                out_simple.write('————————————————\n\n')
                out_simple.write(f'{title}\n\n')
                out_simple.write('【剧情概括】\n（待补充）\n\n')
                out_simple.write('【原文】\n')
                out_simple.write(chap_text)
                out_simple.write('\n\n')

                print(f"[{idx+1}/{len(chapters)}] {title} - 绘梨衣出场 ({mentions}次提及)")
            else:
                out_all.write(f'{title}\n\n')
                out_all.write('本章未出场\n\n')
                print(f"[{idx+1}/{len(chapters)}] {title} - 未出场")

print(f"\nOutput files written:")
print(f"  Complete: {OUTPUT}")
print(f"  Simple: {OUTPUT_SIMPLE}")
