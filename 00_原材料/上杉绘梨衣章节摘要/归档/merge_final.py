#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Merge summaries - final approach. Direct regex replacement."""

import re, os, sys

# Force UTF-8 output
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BASE = r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要'
INPUT = os.path.join(BASE, '绘梨衣章节提取_完整版.txt')
BATCHES = [
    'summaries_batch1.txt',
    'summaries_batch2.txt',
    'summaries_batch3.txt',
    'summaries_batch4.txt',
]

# Read all batch files and extract summaries
summary_map = {}
for bf in BATCHES:
    path = os.path.join(BASE, bf)
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()

    # Find all 【title】 blocks followed by summary text
    # Pattern: 【Chapter Name】【possibly - Part】\nSummary text (until empty line or next 【)
    pattern = r'【(.+?)】[^\n]*\n(.+?)(?=\n\n【|\n*$)'
    matches = re.findall(pattern, text, re.DOTALL)
    for title, summary in matches:
        title = title.strip()
        summary = summary.strip()
        if title and summary and len(summary) > 20:
            # Clean title: remove any "- Part" suffix that may have been included
            # but keep the chapter name as-is
            summary_map[title] = summary

print(f'Loaded {len(summary_map)} summaries')

# Read input file
with open(INPUT, 'r', encoding='utf-8') as f:
    content = f.read()

# Find all (待补充) sections and extract chapter titles
sections = content.split('\n————————————————\n\n')
replaced = 0

for i, section in enumerate(sections):
    if '（待补充）' not in section:
        continue

    # The section starts with chapter title
    first_line = section.split('\n')[0].strip()
    chap_title = first_line

    # Find matching summary
    matched = None
    for sum_title, sum_text in summary_map.items():
        # Normalize both for comparison
        s1 = sum_title.replace(' ', '').replace('　', '')
        s2 = chap_title.replace(' ', '').replace('　', '')
        if s1 == s2:
            matched = sum_text
            break

    if not matched:
        # Try matching just by number prefix
        num_match = re.match(r'第([一二三四五六七八九十百零]+)[章部]', chap_title)
        if num_match:
            prefix = num_match.group(0).replace(' ', '').replace('　', '')
            for sum_title, sum_text in summary_map.items():
                s1 = sum_title.replace(' ', '').replace('　', '')
                if s1.startswith(prefix):
                    matched = sum_text
                    print(f'Fuzzy matched: [{chap_title}] -> [{sum_title}]')
                    break

    if matched:
        # Replace
        sections[i] = section.replace('（待补充）', matched)
        replaced += 1
    else:
        print(f'NO MATCH: [{chap_title}]')

# Rejoin
content = '\n————————————————\n\n'.join(sections)

remaining = content.count('（待补充）')
print(f'\nReplaced: {replaced}, Remaining: {remaining}')

# Write
with open(INPUT, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'Written to: {INPUT}')
print(f'Total size: {len(content)} chars')
