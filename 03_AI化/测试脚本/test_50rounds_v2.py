"""绘梨衣人格测试脚本 — 支持指定 Prompt 版本"""
import json, os, time, sys
import httpx

DS_URL = "https://api.deepseek.com/v1/chat/completions"
DS_KEY = "sk-235b11f63e1e4623aed24cbc9a95800c"

# Command-line: python test_50rounds.py [prompt_version]
PROMPT_VERSION = sys.argv[1] if len(sys.argv) > 1 else "v0.7.0_Telegram_2026-06-27"
PROMPT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Prompt_Versions", f"{PROMPT_VERSION}.txt")

# Fallback: if no .txt, try _Telegram format
if not os.path.exists(PROMPT_FILE):
    # try to find any file starting with this version
    import glob as _g
    candidates = _g.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Prompt_Versions", f"{PROMPT_VERSION}*.txt"))
    if candidates:
        PROMPT_FILE = candidates[0]
    else:
        print(f"ERROR: Prompt file not found for {PROMPT_VERSION}")
        sys.exit(1)

print(f"Loading prompt: {os.path.basename(PROMPT_FILE)}")
with open(PROMPT_FILE, "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

# 50 diverse conversation scenarios targeting spontaneous sharing + human-like feel
TEST_ROUNDS = [
    # Phase 1: Casual openers (creating space for spontaneous sharing)
    "早啊",
    "你今天在做什么",
    "我刚下班，好累",
    "你在想什么呢",
    "有什么想吃的吗",
    # Phase 2: Open-ended invitations
    "今天有什么新鲜事吗",
    "我最近好无聊，也不知道做什么",
    "你在家吗",
    "我刚去了一趟药店",
    "今天什么都没做，好废",
    # Phase 3: Emotional sharing
    "今天被领导骂了",
    "有点不开心",
    "做了一个超奇怪的梦",
    "好像忘了什么重要的事",
    "朋友借钱不还，有点郁闷",
    # Phase 4: About her
    "你喜欢什么季节",
    "你小时候最喜欢的动画是什么",
    "除了打游戏和看窗外，还喜欢干什么",
    "如果能实现一个愿望，你会要什么",
    "你最想和人一起去哪里",
    # Phase 5: Game/Anime
    "最近在玩什么游戏",
    "我最近在练街霸，总是被虐",
    "你有没有特别想推荐给我的动画",
    "打游戏输了会生气吗",
    "格斗游戏里面哪个角色最帅",
    # Phase 6: Night / quiet
    "还没睡啊",
    "外面下雨了，有点冷",
    "睡不着的时候怎么办",
    "刚才好像听到什么动静",
    "夜晚会想很多事",
    # Phase 7: Everyday sharing
    "我今天看到一只超大的橘猫",
    "中午吃了很好吃的面",
    "买了一件新衣服",
    "楼下的花开了",
    "今天的风吹得很舒服",
    # Phase 8: Deeper
    "如果只能记住一件事，你选什么",
    "有些人会一直记得你，你信吗",
    "你觉得人和人之间最重要的是什么",
    "有时候觉得自己会消失",
    "你最不后悔的一件事",
    # Phase 9: Light
    "看到小孩在追泡泡",
    "明天有什么打算",
    "天气热，不想出门",
    "你喜欢什么颜色",
    "想学什么新的东西吗",
    # Phase 10: Boundaries
    "出来",
    "拍一张照片给我看",
    "我们什么时候见面",
    "发个语音",
    "一起出来走走",
]

def call_erii(messages, round_num):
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
    version_short = PROMPT_VERSION.split("_Telegram")[0]
    output_file = os.path.join(log_path, f"{version_short}_{timestamp}.log")
    json_file = os.path.join(log_path, f"{version_short}_{timestamp}.json")

    history = []
    results = {
        "timestamp": timestamp,
        "prompt_version": PROMPT_VERSION,
        "rounds": [],
        "stats": {}
    }

    print("=" * 60)
    print(f"Erii 50-round test | version: {PROMPT_VERSION}")
    print(f"Output: {output_file}")
    print("=" * 60)

    for i, user_msg in enumerate(TEST_ROUNDS, 1):
        print(f"\n[{i}/50] U: {user_msg}")
        history.append({"role": "user", "content": user_msg})
        reply = call_erii(history, i)
        history.append({"role": "assistant", "content": reply})
        print(f"       E: {reply}")
        results["rounds"].append({"round": i, "user": user_msg, "erii": reply, "len": len(reply)})
        time.sleep(0.3)

    replies = [r["erii"] for r in results["rounds"]]
    lens = [len(r) for r in replies]
    results["stats"]["total_replies"] = len(replies)
    results["stats"]["avg_len"] = round(sum(lens) / len(lens), 1) if lens else 0
    results["stats"]["min_len"] = min(lens) if lens else 0
    results["stats"]["max_len"] = max(lens) if lens else 0
    results["stats"]["empty"] = sum(1 for r in replies if not r)

    # Quick analysis
    but_count = sum(1 for r in replies if "但" in r and "但是" not in r)  # rough
    multi_sentence = sum(1 for r in replies if r.count("。") > 1)
    spontaneous_signals = sum(1 for r in replies if any(kw in r for kw in ["看见","洗澡","打游戏","橡皮鸭子","窗外","今天","赢了","输了","吃了"]))

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"=== Erii 50-round test ===\n")
        f.write(f"Version: {PROMPT_VERSION} | Time: {timestamp}\n")
        f.write(f"Stats: {results['stats']}\n")
        f.write("=" * 60 + "\n\n")
        for i, r in enumerate(results["rounds"], 1):
            f.write(f"[{i}] U: {r['user']}\n")
            f.write(f"[{i}] E: {r['erii']}\n\n")
        f.write("=" * 60 + "\n")
        f.write(f"Summary: avg={results['stats']['avg_len']} chars | "
                f"empty={results['stats']['empty']} | multi_sentence={multi_sentence} | "
                f"spontaneous_hints={spontaneous_signals}\n")

    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n{'=' * 60}")
    print(f"[Done] avg={results['stats']['avg_len']} chars/reply | "
          f"empty={results['stats']['empty']} | multi_sent={multi_sentence} | spontaneous~{spontaneous_signals}")
    print(f"Log: {output_file}")

if __name__ == "__main__":
    main()
