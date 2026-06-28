"""
精选并格式化对白示例，用于 v1.5 Prompt
"""

import json

#  manually selected 30 examples (most representative)
SELECTED_IDS = [
    'D001', 'D003', 'D007', 'D008', 'D012', 'D014', 'D015', 'D016',
    'D018', 'D024', 'D028', 'D030', 'D034', 'D040', 'D045', 'D046b',
    'D049', 'D050b', 'D052', 'D053', 'D057', 'D063', 'D066', 'D067',
    'D075', 'D030b', 'D030c', 'D062b'
]

def format_examples_for_prompt(dialogues):
    """格式化选中的对白示例，用于 Prompt"""

    # 按类别组织
    categories = {
        '简单应答（2-8字）': ['D001', 'D007', 'D008', 'D012', 'D016', 'D018', 'D024', 'D053'],
        '审美表达': ['D015'],
        '深刻感悟（全书著名台词）': ['D045', 'D049', 'D046b'],
        '道德观异常': ['D014'],
        '深触动长句（15-30字）': ['D040'],
        '解释不说话的原因': ['D034'],
        '追问概念': ['D052'],
        '固执重复': ['D075'],
        '对Sakura的感情': ['D063', 'D066', 'D067'],
        '关键时刻': ['D003', 'D028', 'D030', 'D030b', 'D030c'],
        '日常互动': ['D062b']
    }

    lines = []
    lines.append("## 绘梨衣原话示例（学习这些，学到感觉）")
    lines.append("")
    lines.append('从原文中提取的真实对白，按类别组织。这些是绘梨衣的"灵魂瞬间"：')
    lines.append("")

    for category, ids in categories.items():
        lines.append(f"### {category}")
        lines.append("")

        for did in ids:
            # 找到对应的对白
            d = next((x for x in dialogues if x['id'] == did), None)
            if not d:
                continue

            lines.append(f"**{d['id']}** — {d['title']}")
            lines.append(f"- 原文：{d['original']}")
            lines.append(f"- 情境：{d['background']}")
            lines.append("")

        lines.append("")

    return '\n'.join(lines)

def main():
    # 读取结构化对白数据
    with open('03_AI化/Prompt_Versions/原话示例_结构化.json', 'r', encoding='utf-8') as f:
        dialogues = json.load(f)

    print(f"读取 {len(dialogues)} 个对白")

    # 格式化
    prompt_module = format_examples_for_prompt(dialogues)

    # 保存
    output_file = '03_AI化/Prompt_Versions/原话示例模块_精选.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(prompt_module)

    print(f"已保存：{output_file}")
    print("\n预览前20行：")
    print('\n'.join(prompt_module.split('\n')[:20]))

if __name__ == '__main__':
    main()
