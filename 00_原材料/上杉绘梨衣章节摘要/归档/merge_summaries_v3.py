#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Merge chapter summaries v3 - fix title matching."""

INPUT_FILE = r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\绘梨衣章节提取_完整版.txt'
BATCH_FILES = [
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch1.txt',
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch2.txt',
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch3.txt',
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch4.txt',
]

import re
import json

# Load main file
with open(INPUT_FILE, 'r', encoding='utf-8') as f:
    content = f.read()

# First, extract ALL chapter titles from the main file that have (待补充)
pattern = r'————————————————\n\n(第[^\n]+)\n\n【剧情概括】\n（待补充）'
matches = re.findall(pattern, content)
print('=== Chapters with 待补充 ===')
for m in matches:
    print(f'  [{m}]')

# Load all summary texts from batch files
summaries = {}
for batch_file in BATCH_FILES:
    with open(batch_file, 'r', encoding='utf-8') as f:
        text = f.read()

    # Split on 【】 markers
    blocks = text.strip().split('\n\n')
    current_title = None
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        # Check if this is a title line: starts with 【 and contains 章 or 传
        m = re.match(r'^【(.+?)】\s*(?:-.*)?$', block)
        if m:
            title = m.group(1).strip()
            # Clean the title - remove 第N部 suffix
            title = re.sub(r'\s*[-–—]\s*第[一二三四五六七八九十]+部.*$', '', title).strip()
            # Remove extra spaces
            title = title.replace('　', '').strip()
            if title not in summaries:
                summaries[title] = ''
            else:
                # The same title appears with different parts — keep track
                pass
            current_title = title
        elif current_title and current_title in summaries and not summaries[current_title]:
            summaries[current_title] = block.strip()

# Now clean the summaries dict - titles may have duplicates with/without spaces
clean_summaries = {}
for title, summary in summaries.items():
    if not summary:
        continue
    clean_summaries[title] = summary
    print(f'  Loaded summary: [{title}] ({len(summary)} chars)')

print(f'\nLoaded {len(clean_summaries)} summaries')

# Now try to match and replace
count_replaced = 0
for match_title in matches:
    clean_title = match_title.strip()
    # Try direct match first
    if clean_title in clean_summaries:
        summary = clean_summaries[clean_title]
    elif clean_title.replace('（', '(').replace('）', ')') in clean_summaries:
        summary = clean_summaries[clean_title.replace('（', '(').replace('）', ')')]
    else:
        # Try fuzzy match
        found = None
        for k, v in clean_summaries.items():
            # compare the first few chars
            if k[:6] == clean_title[:6] or k.replace('（','(') == clean_title.replace('（','('):
                found = v
                break
        if found:
            summary = found
        else:
            print(f'  NO MATCH: [{clean_title}]')
            for k in clean_summaries.keys():
                print(f'    vs [{k}]')
            continue

    old_pattern = '————————————————\n\n' + match_title + '\n\n【剧情概括】\n（待补充）'
    new_pattern = '————————————————\n\n' + match_title + '\n\n【剧情概括】\n' + summary
    if old_pattern in content:
        content = content.replace(old_pattern, new_pattern)
        count_replaced += 1
        print(f'  REPLACED: {match_title}')
    else:
        print(f'  PATTERN NOT FOUND: {match_title}')

print(f'\nReplaced: {count_replaced}, Remaining: {content.count("（待补充）")}')

# Write
with open(INPUT_FILE, 'w', encoding='utf-8') as f:
    f.write(content)
print(f'File written: {INPUT_FILE}')
