"""
从 CB_08_DialogueDB.md 提取对白（改进版 - 逐行解析）
"""

import re
import json

def extract_dialogues_v2(file_path):
    """逐行解析，提取对白"""
    dialogues = []
    current = None

    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # 检测新的对白条目（以 ### 开头）
        if line.startswith('### D'):
            # 保存上一个对白
            if current and current.get('original'):
                dialogues.append(current)

            # 解析标题行
            # 格式：### D001 — 玻璃门上的回复
            match = re.match(r'### (D\d+[a-z]*) — (.+)', line)
            if match:
                current = {
                    'id': match.group(1),
                    'title': match.group(2)
                }

        # 解析字段
        elif current:
            if line.startswith('- **原文**'):
                current['original'] = line.replace('- **原文**: ', '').strip()
            elif line.startswith('- **媒介**'):
                current['medium'] = line.replace('- **媒介**: ', '').strip()
            elif line.startswith('- **背景**'):
                current['background'] = line.replace('- **背景**: ', '').strip()
            elif line.startswith('- **为什么这么说**'):
                current['why'] = line.replace('- **为什么这么说**: ', '').strip()
            elif line.startswith('- **体现人格**'):
                current['personality'] = line.replace('- **体现人格**: ', '').strip()
            elif line.startswith('- **出处**'):
                current['source'] = line.replace('- **出处**: ', '').strip()

        i += 1

    # 保存最后一个对白
    if current and current.get('original'):
        dialogues.append(current)

    return dialogues

def format_for_prompt(dialogues, max_count=50):
    """格式化成 Prompt 可用的"原话示例"模块"""

    # 按重要性排序
    scored = []
    for d in dialogues:
        score = 0
        why = d.get('why', '')
        if '全书最' in why or '**' in why:
            score += 10
        if len(why) > 100:
            score += 5
        if len(d.get('background', '')) > 50:
            score += 3
        scored.append((score, d))

    scored.sort(key=lambda x: x[0], reverse=True)

    # 取前 max_count 个
    selected = [d for _, d in scored[:max_count]]

    # 格式化
    lines = []
    lines.append("## 绘梨衣原话示例（学习这些，学到感觉）")
    lines.append("")
    lines.append('从原文中提取的真实对白，这些是绘梨衣的"灵魂瞬间"：')
    lines.append("")

    for d in selected:
        lines.append(f"### {d['id']} — {d['title']}")
        lines.append(f"- **原文**：{d['original']}")
        lines.append(f"- **情境**：{d['background']}")
        why = d.get('why', '')
        if len(why) > 150:
            lines.append(f"- **为什么这么说**：{why[:150]}...")
        else:
            lines.append(f"- **为什么这么说**：{why}")
        lines.append(f"- **体现人格**：{d.get('personality', '')}")
        lines.append("")

    return '\n'.join(lines)

def main():
    # 提取对白
    dialogues = extract_dialogues_v2('01_事实基础/CB_08_DialogueDB.md')

    print(f"共提取 {len(dialogues)} 个对白")

    if len(dialogues) == 0:
        print("错误：未提取到任何对白，请检查文件格式")
        return

    # 生成 Prompt 模块
    prompt_module = format_for_prompt(dialogues, max_count=50)

    # 保存
    output_file = '03_AI化/Prompt_Versions/原话示例模块_v2.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(prompt_module)

    print(f"已保存：{output_file}")

    # 同时保存 JSON
    json_file = '03_AI化/Prompt_Versions/原话示例_结构化.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(dialogues, f, ensure_ascii=False, indent=2)

    print(f"已保存：{json_file}")

    # 打印前5个示例
    print("\n前5个示例：")
    for d in dialogues[:5]:
        print(f"  {d['id']}: {d['original']}")

if __name__ == '__main__':
    main()
