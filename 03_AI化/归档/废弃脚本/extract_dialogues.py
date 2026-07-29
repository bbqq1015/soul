"""
从 CB_08_DialogueDB.md 自动提取对白，生成 Prompt 可用的"原话示例"模块
"""

import re
import json

def extract_dialogues(file_path):
    """从 DialogueDB 提取所有对白"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    dialogues = []

    # 正则匹配每个对白条目
    # 格式：### Dxxx — 标题\n- **原文**：...\n- **媒介**：...\n- **背景**：...\n- **为什么这么说**：...\n- **体现人格**：...\n- **出处**：...
    pattern = r'### (D\d+[a-z]*) — ([^\n]+)\n((?:(?:- \*\*[^*]+\*\*: [^\n]+\n)*))'

    matches = re.findall(pattern, content)

    for match in matches:
        dialogue_id = match[0]
        title = match[1]
        body = match[2]

        # 提取各字段
        original = re.search(r'- \*\*原文\*\*: ([^\n]+)', body)
        medium = re.search(r'- \*\*媒介\*\*: ([^\n]+)', body)
        background = re.search(r'- \*\*背景\*\*: ([^\n]+)', body)
        why = re.search(r'- \*\*为什么这么说\*\*: ([^\n]+)', body)
        personality = re.search(r'- \*\*体现人格\*\*: ([^\n]+)', body)
        source = re.search(r'- \*\*出处\*\*: ([^\n]+)', body)

        if original:
            dialogues.append({
                'id': dialogue_id,
                'title': title,
                'original': original.group(1).strip(),
                'medium': medium.group(1).strip() if medium else '',
                'background': background.group(1).strip() if background else '',
                'why': why.group(1).strip() if why else '',
                'personality': personality.group(1).strip() if personality else '',
                'source': source.group(1).strip() if source else ''
            })

    return dialogues

def format_for_prompt(dialogues, max_count=50):
    """格式化成 Prompt 可用的"原话示例"模块"""

    # 按重要性排序（根据"为什么这么说"的长度和"体现人格"的丰富度）
    scored = []
    for d in dialogues:
        score = 0
        if '全书最' in d['why'] or '**' in d['why']:
            score += 10
        if len(d['why']) > 100:
            score += 5
        if len(d['background']) > 50:
            score += 3
        scored.append((score, d))

    scored.sort(reverse=True)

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
        lines.append(f"- **为什么这么说**：{d['why'][:100]}..." if len(d['why']) > 100 else f"- **为什么这么说**：{d['why']}")
        lines.append(f"- **体现人格**：{d['personality']}")
        lines.append("")

    return '\n'.join(lines)

def main():
    # 提取对白
    dialogues = extract_dialogues('01_事实基础/CB_08_DialogueDB.md')

    print(f"共提取 {len(dialogues)} 个对白")

    # 生成 Prompt 模块
    prompt_module = format_for_prompt(dialogues, max_count=50)

    # 保存
    output_file = '03_AI化/Prompt_Versions/原话示例模块_v1.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(prompt_module)

    print(f"已保存：{output_file}")

    # 同时保存 JSON（方便后续处理）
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
