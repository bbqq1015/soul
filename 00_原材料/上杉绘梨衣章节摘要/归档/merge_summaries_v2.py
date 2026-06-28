#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Merge chapter summaries into the extracted file."""

INPUT_FILE = r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\绘梨衣章节提取_完整版.txt'
BATCH_FILES = [
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch1.txt',
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch2.txt',
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch3.txt',
    r'C:\Users\ZHANG XIN YUE\Desktop\上杉绘梨衣章节摘要\summaries_batch4.txt',
]

# Load all summaries from batch files
summaries = {}
for batch_file in BATCH_FILES:
    with open(batch_file, 'r', encoding='utf-8') as f:
        text = f.read()

    # Split by 【chapter title】 pattern
    # Each entry starts with 【title】
    entries = text.strip().split('\n\n【')
    for entry in entries:
        entry = entry.strip()
        if not entry:
            continue
        if entry.startswith('【'):
            entry = entry[1:]  # strip leading 【

        # First line is title, rest is summary
        lines = entry.split('\n', 1)
        if len(lines) >= 2:
            title = lines[0].strip()
            summary_text = lines[1].strip()
            summaries[title] = summary_text
            print(f'Loaded: {title}')

# Load the main file
with open(INPUT_FILE, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace (待补充) with actual summaries
count_replaced = 0
for title, summary in summaries.items():
    old_pattern = title + '\n\n【剧情概括】\n（待补充）'
    if old_pattern in content:
        new_pattern = title + '\n\n【剧情概括】\n' + summary
        content = content.replace(old_pattern, new_pattern)
        count_replaced += 1
        print(f'Replaced: {title}')
    else:
        # Try alternate patterns
        print(f'WARNING: Could not find pattern for [{title}]')

# Check remaining
remaining = content.count('（待补充）')
print(f'\nReplaced: {count_replaced}, Remaining (待补充): {remaining}')

# Write final output
with open(INPUT_FILE, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'File written: {INPUT_FILE}')
print(f'Total characters: {len(content)}')
