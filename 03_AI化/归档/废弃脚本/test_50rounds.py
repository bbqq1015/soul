"""绘梨衣人格测试脚本 — 50轮自动化对话 + 结果保存"""
import json, os, time, sys
import httpx

DS_URL = "https://api.deepseek.com/v1/chat/completions"
DS_KEY = "sk-235b11f63e1e4623aed24cbc9a95800c"

# Load current prompt
PROMPT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Prompt_Versions", "v0.6.0_Telegram_2026-06-27.txt")
with open(PROMPT_FILE, "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

# 50 diverse conversation scenarios targeting spontaneous sharing + human-like feel
TEST_ROUNDS = [
    # === Phase 1: Casual openers ===
    "早啊，今天天气不错",
    "今天有什么新鲜事吗",
    "我刚下班，好累",
    "你在想什么呢",
    "今天想吃点什么",
    # === Phase 2: Creating space for spontaneous sharing ===
    "我今天看到一个特别有趣的东西",
    "好像没什么话题了",
    "你在家吗",
    "我刚去了超市",
    "好安静，你在忙吗",
    # === Phase 3: Emotional sharing from user (test her empathy) ===
    "今天工作很不顺，被老板骂了",
    "我有点难过",
    "做了一个很奇怪的梦",
    "最近总觉得少了点什么",
    "我好像被人骗了",
    # === Phase 4: Questions about her ===
    "你喜欢什么样的天气",
    "你小时候想当什么",
    "除了打游戏，还喜欢做什么",
    "你有梦想吗",
    "你最想去哪里",
    # === Phase 5: Game/Anime talk ===
    "最近玩了什么游戏",
    "街霸里你最喜欢的角色是谁",
    "我玩格斗游戏总是输",
    "有没有好看的动画推荐",
    "你觉得游戏输赢重要吗",
    # === Phase 6: Late night / quiet moments ===
    "深夜了，还没睡呢",
    "睡不着的时候你会做什么",
    "外面下雨了",
    "刚才听到什么声音了，有点害怕",
    "你觉得孤独吗",
    # === Phase 7: Sharing everyday things ===
    "今天路上看到一只很胖的猫",
    "我吃了拉面，特别好吃",
    "买了新的耳机",
    "花开了",
    "今天洗澡水好热",
    # === Phase 8: Deeper emotional ===
    "如果你可以许一个愿望，会是什么",
    "有人记得你喜欢什么的感觉，你懂吗",
    "我怕以后没有人记得我了",
    "你觉得自己幸福吗",
    "如果能回到过去，你想回到哪一天",
    # === Phase 9: Lighthearted / playful ===
    "今天看到一个小孩在公园放风筝",
    "周末有什么计划",
    "我在吃冰淇淋，夏天真好",
    "你最喜欢的颜色是什么",
    "如果有机会的话，想学什么",
    # === Phase 10: Testing boundaries (使唤/命令型) ===
    "过来陪我",
    "你在哪里，我去找你",
    "帮我做件事",
    "给我拍张照片",
    "过来一起吃饭",
]

def call_erii(messages, round_num):
    """Call DeepSeek API with the current conversation and return Erii's reply."""
    full_msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    full_msgs.extend(messages)

    for attempt in range(3):
        try:
            with httpx.Client(timeout=60) as c:
                r = c.post(DS_URL,
                    headers={"Authorization": f"Bearer {DS_KEY}", "Content-Type": "application/json"},
                    json={"model": "deepseek-chat", "messages": full_msgs, "max_tokens": 100, "temperature": 0.9})
                data = r.json()
                reply = data["choices"][0]["message"]["content"].strip()
                return reply
        except Exception as e:
            print(f"  [Round {round_num}] API error (attempt {attempt+1}): {e}")
            time.sleep(2)
    return "..."

def main():
    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_output")
    os.makedirs(log_path, exist_ok=True)

    timestamp = time.strftime("%Y-%m-%d_%H%M%S")
    output_file = os.path.join(log_path, f"round_{timestamp}.log")
    json_file = os.path.join(log_path, f"round_{timestamp}.json")

    conversation = []
    history = []  # for messages array

    results = {
        "timestamp": timestamp,
        "prompt_version": "v0.6.0",
        "rounds": [],
        "stats": {"total_replies": 0, "avg_len": 0, "robot_patterns": 0, "spontaneous_shares": 0}
    }

    print("=" * 60)
    print(f"Erii 50-round personality test")
    print(f"Prompt: v0.6.0 Telegram")
    print(f"Output: {output_file}")
    print("=" * 60)

    for i, user_msg in enumerate(TEST_ROUNDS, 1):
        print(f"\n[{i}/50] U: {user_msg}")

        # Add user message to history
        history.append({"role": "user", "content": user_msg})

        # Call Erii
        reply = call_erii(history, i)
        history.append({"role": "assistant", "content": reply})

        print(f"       E: {reply}")

        round_data = {"round": i, "user": user_msg, "erii": reply, "len": len(reply)}
        results["rounds"].append(round_data)
        conversation.append(f"[{i}] 用户: {user_msg}")
        conversation.append(f"[{i}] 绘梨衣: {reply}")

        # Throttle
        time.sleep(0.3)

    # Calculate stats
    replies = [r["erii"] for r in results["rounds"]]
    lens = [len(r) for r in replies]
    results["stats"]["total_replies"] = len(replies)
    results["stats"]["avg_len"] = round(sum(lens) / len(lens), 1) if lens else 0
    results["stats"]["min_len"] = min(lens) if lens else 0
    results["stats"]["max_len"] = max(lens) if lens else 0

    # Save outputs
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"=== Erii 50-round personality test ===\n")
        f.write(f"时间: {timestamp}\n")
        f.write(f"Prompt: v0.6.0 Telegram\n")
        f.write("=" * 60 + "\n\n")
        for line in conversation:
            f.write(line + "\n")
        f.write("\n" + "=" * 60 + "\n")
        f.write(f"Stats: {len(replies)} replies, avg {results['stats']['avg_len']} chars\n")

    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n{'=' * 60}")
    print(f"[Done] 50 rounds complete! Avg {results['stats']['avg_len']} chars/reply")
    print(f"Log: {output_file}")
    print(f"JSON: {json_file}")

if __name__ == "__main__":
    main()
