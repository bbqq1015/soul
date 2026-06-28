#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Merge summaries v4 - fix title matching between summary files and main file."""

import re

INPUT_FILE = r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\绘梨衣章节提取_完整版.txt'
BATCH_FILES = [
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch1.txt',
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch2.txt',
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch3.txt',
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch4.txt',
]

# Load all summary texts
all_summary_text = ''
for f in BATCH_FILES:
    with open(f, 'r', encoding='utf-8') as fh:
        all_summary_text += fh.read() + '\n\n'

# Parse summaries: format is 【Chapter Title】- Part\nSummary text\n\n
parsed = {}
# Split by blank lines, then look for 【 pattern
blocks = all_summary_text.strip().split('\n\n')
i = 0
while i < len(blocks):
    block = blocks[i].strip()
    if not block:
        i += 1
        continue

    # Title line: starts with 【 and ends with a chapter title
    m = re.match(r'^【(.+?)】(?:\s*[-–—]\s*.+)?$', block)
    if m:
        full_title = m.group(1).strip()
        # The summary is the next block
        summary = ''
        if i + 1 < len(blocks):
            summary = blocks[i+1].strip()
            i += 2
        else:
            i += 1

        if summary and summary not in ('————————————————', ''):
            parsed[full_title] = summary
            print(f'Parsed: [{full_title}] => {len(summary)} chars')
        else:
            i += 1
    else:
        i += 1

print(f'\nParsed {len(parsed)} summaries')

# Load main file
with open(INPUT_FILE, 'r', encoding='utf-8') as f:
    content = f.read()

# Now: match each summary to chapters in the main file
# Extract chapter titles from summary lookups
chap_titles = list(parsed.keys())

# In the main file, find all (待补充) occurrences and their parent chapter titles
import re as ree
sections = content.split('————————————————\n\n')
print(f'\nTotal sections in file: {len(sections)}')

count_replaced = 0
for idx, section in enumerate(sections):
    if '（待补充）' not in section:
        continue

    # Extract chapter title from this section (first line)
    lines = section.split('\n')
    chap_title = lines[0].strip() if lines else ''

    # Find matching summary
    matched_summary = None
    for k, v in parsed.items():
        # Compare core chapter identifiers
        # e.g. "第七章 黄泉之路" matches "第七章黄泉之路"
        k_clean = k.replace(' ', '').replace('　', '').replace('（', '(').replace('）', ')')
        c_clean = chap_title.replace(' ', '').replace('　', '').replace('（', '(').replace('）', ')')
        if k_clean == c_clean:
            matched_summary = v
            break

        # Also try matching by chapter number as fallback
        k_num = re.match(r'第([一二三四五六七八九十百零]+)[章部]', k_clean)
        c_num = re.match(r'第([一二三四五六七八九十百零]+)[章部]', c_clean)
        if k_num and c_num and k_num.group(1) == c_num.group(1):
            # Same chapter number, check if remaining chars match
            k_rest = k_clean[k_num.end():]
            c_rest = c_clean[c_num.end():]
            if k_rest == c_rest or k_rest.rstrip('-') == c_rest.rstrip('-'):
                matched_summary = v
                break

    if matched_summary:
        old = chap_title + '\n\n【剧情概括】\n（待补充）'
        new = chap_title + '\n\n【剧情概括】\n' + matched_summary
        if old in section:
            sections[idx] = section.replace(old, new)
            count_replaced += 1
            print(f'  REPLACED: [{chap_title}]')
        else:
            # Try different pattern
            print(f'  PATTERN MISMATCH: [{chap_title}]')
            # Debug: find position
            idx_in_section = section.find('【剧情概括】\n（待补充）')
            if idx_in_section >= 0:
                before = section[max(0,idx_in_section-100):idx_in_section]
                print(f'    Before: ...{repr(before[-50:])}')
    else:
        print(f'  NO MATCH for: [{chap_title}]')
        # Show available titles
        for k in parsed.keys():
            k_clean = k.replace(' ', '').replace('　', '')
            c_clean = chap_title.replace(' ', '').replace('　', '')
            if k_clean[:6] == c_clean[:6]:
                print(f'    Close: [{k}]')

# Reassemble sections
content = '————————————————\n\n'.join(sections)

remaining = content.count('（待补充）')
print(f'\nReplaced: {count_replaced}, Remaining: {remaining}')

# Write
with open(INPUT_FILE, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'Written to: {INPUT_FILE}')
