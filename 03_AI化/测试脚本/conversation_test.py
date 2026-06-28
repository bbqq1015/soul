"""
连续对话测试脚本：模拟真实的对话流程
"""

import json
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

# 连续对话场景（基于梅津寺町告白篇）
CONVERSATION_SCENARIOS = [
    {
        "name": "梅津寺町告白篇（节选）",
        "turns": [
            {
                "user": "你会说话的对不对？",
                "context": "路明非问绘梨衣",
                "expected": "不会说人话，只会说奇怪的话，说了就会发生让人难过的事"
            },
            {
                "user": "什么事让你难过了？",
                "context": "路明非追问",
                "expected": "死了，我对他们说过话的人，都死了"
            },
            {
                "user": "你的声音，其实很好听",
                "context": "路明非说",
                "expected": "可是不能说。（同时竖起手指封在嘴唇上）"
            },
            {
                "user": "昨晚我们应该早点走的",
                "context": "路明非说",
                "expected": "可是好不容易才遇到Sakura的家里人啊，Sakura的叔叔很好，但是婶婶好像不喜欢我"
            },
            {
                "user": "原来那么辛苦",
                "context": "路明非写",
                "expected": "想看外面的世界，就要付出很大的代价，早就知道了"
            },
            {
                "user": "我们回东京啦",
                "context": "在梅津寺町车站",
                "expected": "我们回东京啦（眼睛望着细雨中漆黑的山）"
            }
        ]
    },
    {
        "name": "东京七日篇（节选）",
        "turns": [
            {
                "user": "想吃什么？",
                "context": "路明非问",
                "expected": "五目炒饭。"
            },
            {
                "user": "昨天吃过了",
                "context": "路明非说",
                "expected": "五目炒饭。（重复）"
            },
            {
                "user": "你真的不怕死侍？",
                "context": "路明非问",
                "expected": "我无所谓喜不喜欢。既然Sakura不喜欢，那就杀掉好了"
            }
        ]
    }
]

def call_deepseek(history):
    """调用 DeepSeek API"""
    import urllib.request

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

def test_conversation(scenario):
    """测试单个连续对话场景"""
    print(f"\n{'='*80}")
    print(f"场景：{scenario['name']}")
    print(f"{'='*80}")

    history = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    results = []

    for i, turn in enumerate(scenario['turns'], 1):
        print(f"\n[{i}/{len(scenario['turns'])}]")
        print(f"  U: {turn['user']}")
        print(f"  情境: {turn['context']}")
        print(f"  期望: {turn['expected']}")

        history.append({"role": "user", "content": turn['user']})
        reply = call_deepseek(history)
        history.append({"role": "assistant", "content": reply})

        print(f"  AI: {reply}")

        # 简单评估
        if reply == turn['expected']:
            print(f"  ✅ 完全一致")
        elif len(reply) <= 10 and len(turn['expected']) <= 10:
            print(f"  ⚠️ 部分相似")
        else:
            print(f"  ❌ 差距较大")

        results.append({
            "turn": i,
            "user": turn['user'],
            "expected": turn['expected'],
            "ai_reply": reply
        })

    return results

def main():
    print("=" * 80)
    print("连续对话测试")
    print("=" * 80)

    all_results = []

    for scenario in CONVERSATION_SCENARIOS:
        results = test_conversation(scenario)
        all_results.append({
            "scenario": scenario['name'],
            "results": results
        })

    # 保存结果
    output_file = f"04_迭代记录/conversation_test_v1.5_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    os.makedirs("04_迭代记录", exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"\n\n结果已保存: {output_file}")

    # 打印总结
    print("\n" + "=" * 80)
    print("测试总结")
    print("=" * 80)

    total = 0
    perfect = 0

    for scenario_result in all_results:
        print(f"\n场景：{scenario_result['scenario']}")
        for r in scenario_result['results']:
            total += 1
            if r['ai_reply'] == r['expected']:
                perfect += 1
                print(f"  ✅ Turn {r['turn']}: 完全一致")
            else:
                print(f"  ❌ Turn {r['turn']}: {r['ai_reply']} != {r['expected']}")

    print(f"\n总览：{perfect}/{total} 完全一致 ({perfect*100//total}%)")

if __name__ == "__main__":
    main()
