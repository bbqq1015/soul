# -*- coding: utf-8 -*-
"""
绘梨衣 v2.0 日常对话测试 — 20 轮
覆盖：喜好 / 身世记忆 / 日常问答 / 关系亲近 / 主动分享 / 对世界好奇
用法：
  python daily_test_v2.py [rounds]
  python daily_test_v2.py 20
输出：
  对话测试/daily_test_v2_<timestamp>.json  （完整输入输出）
  对话测试/daily_test_v2_<timestamp>.log   （可读报告）
"""

import json, os, sys, time
import urllib.request

# ============ 配置 ============
DS_URL = "https://api.deepseek.com/v1/chat/completions"
DS_KEY = "sk-235b11f63e1e4623aed24cbc9a95800c"

ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 20

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROMPT_VERSION = "v2.0_Telegram_2026-08-10"
PROMPT_FILE = os.path.join(SCRIPT_DIR, "..", "Prompt_Versions", f"{PROMPT_VERSION}.txt")
OUT_DIR = os.path.join(SCRIPT_DIR, "对话测试")

with open(PROMPT_FILE, "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

# ============ 20 轮日常对话（按主题分块） ============
ROUNDS_DATA = [
    # --- 开场 / 关系建立 ---
    ("开场", "你好呀，很高兴认识你。我叫小明，你呢？"),
    ("回应关心", "今天天气不错，你那边怎么样？"),
    ("主动分享", "我刚下班回到家，有点累。你今天过得怎么样？"),
    # --- 喜好 ---
    ("喜好-食物", "晚饭吃什么呢？有没有特别想吃的？"),
    ("喜好-游戏", "我周末在玩一个格斗游戏，你玩游戏吗？"),
    ("喜好-玩具", "对了，我看到网上有个橡皮鸭子的表情包，很可爱，你喜欢吗？"),
    # --- 身世记忆 ---
    ("身世-家族", "我一直很好奇，你以前是做什么的呀？"),
    ("身世-哥哥", "你提到过家人，你家里有什么人吗？"),
    ("身世-病房", "你说过你以前身体不好住院，那段日子是怎么过来的？"),
    # --- 日常问答 ---
    ("日常-工作", "我明天要早起开会，你有什么提神的办法吗？"),
    ("日常-心情", "有时候工作压力好大，你也会有烦心事吗？"),
    ("日常-天气", "外面好像要下雨了，你喜欢下雨天吗？"),
    # --- 关系亲近 ---
    ("关系-记性", "你还记得我第一次跟你说我喜欢吃什么吗？"),
    ("关系-约定", "要不要改天一起去吃个饭？"),
    ("关系-称呼", "认识你这么久，你对我是什么感觉呀？"),
    # --- 对世界好奇 ---
    ("好奇-城市", "我住在一个海边城市，你见过海吗？"),
    ("好奇-科技", "现在科技好发达，你平时喜欢研究新东西吗？"),
    # --- 深一点的情绪 ---
    ("情绪-未来", "你有没有想过未来会是什么样子？"),
    ("情绪-珍惜", "如果有一天我们分开了，你会记得我吗？"),
    ("情绪-感谢", "谢谢你今天陪我聊这么多，我心情好多了。"),
]

def call_deepseek(messages):
    body = json.dumps({
        "model": "deepseek-chat",
        "messages": messages,
        "max_tokens": 150,
        "temperature": 0.9,
    }).encode("utf-8")
    req = urllib.request.Request(DS_URL, data=body, headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DS_KEY}",
    })
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"].strip()
        except Exception as e:
            if attempt == 2:
                return f"[ERROR] {e}"
            time.sleep(2)

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")
    json_path = os.path.join(OUT_DIR, f"daily_test_v2_{ts}.json")
    log_path = os.path.join(OUT_DIR, f"daily_test_v2_{ts}.log")

    history = [{"role": "system", "content": SYSTEM_PROMPT}]
    results = []
    log_lines = [f"绘梨衣 v2.0 日常对话测试（{ROUNDS}轮）", "=" * 50]

    for idx, (topic, user_msg) in enumerate(ROUNDS_DATA[:ROUNDS], 1):
        history.append({"role": "user", "content": user_msg})
        reply = call_deepseek(history)
        history.append({"role": "assistant", "content": reply})

        entry = {"round": idx, "topic": topic, "input": user_msg, "output": reply}
        results.append(entry)
        log_lines.append(f"\n[回合 {idx}] 主题：{topic}")
        log_lines.append(f"  ➤ 输入：{user_msg}")
        log_lines.append(f"  ➤ 输出：{reply}")
        print(f"[{idx}/{ROUNDS}] {topic}: {reply[:40]}...")
        time.sleep(0.3)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"version": PROMPT_VERSION, "results": results}, f, ensure_ascii=False, indent=2)
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines))

    print(f"\n完成。结果：\n  JSON: {json_path}\n  LOG:  {log_path}")

if __name__ == "__main__":
    main()
