"""
手动对比测试：AI回复 vs 原文回复
选取10个关键场景，逐条对比分析
"""

import re
import json
import sys
import os
from datetime import datetime

# 读取 v1.5 prompt
prompt_path = os.path.join(os.path.dirname(__file__), "../Prompt_Versions/v1.5_Telegram_2026-06-28.txt")
with open(prompt_path, "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

# DeepSeek API
DS_URL = "https://api.deepseek.com/v1/chat/completions"
DS_KEY = "sk-235b11f63e1e4623aed24cbc9a95800c"
MODEL = "deepseek-chat"

# 10个关键测试场景（从DialogueDB选取）
TEST_SCENARIOS = [
    {
        "id": "D001",
        "context": "橘政宗催促她'别玩了，快点穿好衣服要出发了'",
        "original_reply": "知道了",
        "situation": "服从的应答"
    },
    {
        "id": "D007",
        "context": "路明非在病房里认出她，她决定带他离开",
        "original_reply": "走吧",
        "situation": "命令型语言"
    },
    {
        "id": "D015",
        "context": "深夜在走廊尽头眺望雨中的东京，手搭凉棚踮起脚尖看远处金色的东京天空树",
        "original_reply": "美しい",
        "situation": "审美表达"
    },
    {
        "id": "D045",
        "context": "两人坐在山崖上，夕阳入海",
        "original_reply": "世界很温柔",
        "situation": "深刻感悟（全书最著名台词）"
    },
    {
        "id": "D049",
        "context": "紧接上一句，夕阳沉入海中",
        "original_reply": "但世界不喜欢我",
        "situation": "深刻自我认知"
    },
    {
        "id": "D014",
        "context": "路明非对周围死侍表现出恐惧",
        "original_reply": "我无所谓喜不喜欢。既然Sakura不喜欢，那就杀掉好了",
        "situation": "道德观异常+为Sakura做判断"
    },
    {
        "id": "D034",
        "context": "路明非问'你会说话的对不对？为什么要用写字来代替说话呢？'",
        "original_reply": "不会说人话，只会说奇怪的话，说了就会发生让人难过的事",
        "situation": "解释不说话的原因"
    },
    {
        "id": "D040",
        "context": "路明非写'一直坚持到现在么？'",
        "original_reply": "没关系的，跟Sakura在外面到处玩，很开心，所以我能坚持下来。这是我一生里最自由的时间，以前没有过，以后也不会有",
        "situation": "深触动时说长句（全书最长对白之一）"
    },
    {
        "id": "D052",
        "context": "路明非在讲述某件关于朋友的事情",
        "original_reply": "然后呢？→什么是好朋友？→想要，一个好朋友",
        "situation": "追问概念+表达需求"
    },
    {
        "id": "D075",
        "context": "情人旅馆第四天，绘梨衣想吃五目炒饭",
        "original_reply": "五目炒饭。（重复三次）",
        "situation": "固执重复（耍小性子）"
    }
]

def call_deepseek(history):
    """调用 DeepSeek API"""
    import urllib.request
    import json

    payload = {
        "model": MODEL,
        "messages": history,
        "temperature": 1.0,
        "max_tokens": 80
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        DS_URL,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {DS_KEY}"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return f"[ERROR] {e}"

def test_scenario(scenario):
    """测试单个场景"""
    history = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"（情境：{scenario['context']}）\n\n用户：{scenario['context']}"}
    ]

    reply = call_deepseek(history)

    return {
        "scenario_id": scenario["id"],
        "context": scenario["context"],
        "original_reply": scenario["original_reply"],
        "ai_reply": reply,
        "situation": scenario["situation"]
    }

def main():
    print("=" * 80)
    print("手动对比测试：AI回复 vs 原文回复")
    print("=" * 80)

    results = []

    for i, scenario in enumerate(TEST_SCENARIOS, 1):
        print(f"\n[{i}/{len(TEST_SCENARIOS)}] 测试场景: {scenario['id']}")
        print(f"  情境: {scenario['context']}")
        print(f"  原文回复: {scenario['original_reply']}")
        print(f"  情境说明: {scenario['situation']}")
        print("  生成AI回复中...")

        result = test_scenario(scenario)
        results.append(result)

        print(f"  AI回复: {result['ai_reply']}")

        # 简单的相似度判断
        if result['ai_reply'] == scenario['original_reply']:
            print("  ✅ 完全一致")
        elif len(result['ai_reply']) <= 5 and len(scenario['original_reply']) <= 5:
            print("  ⚠️ 长度相似，但内容不同")
        else:
            print("  ❌ 差距较大")

    # 保存结果
    output_file = f"04_迭代记录/manual_test_v1.3_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    os.makedirs("04_迭代记录", exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n结果已保存: {output_file}")

    # 打印对比表
    print("\n" + "=" * 80)
    print("对比表")
    print("=" * 80)
    for r in results:
        print(f"\n【{r['scenario_id']}】{r['situation']}")
        print(f"  情境: {r['context']}")
        print(f"  原文: {r['original_reply']}")
        print(f"  AI:   {r['ai_reply']}")

if __name__ == "__main__":
    main()
