"""
绘梨衣 Prompt 自动化测试 + DialogueDB 标准答案校验
功能：
  1. 加载指定版本 Prompt，进行 N 轮对话测试
  2. 从 CB_08_DialogueDB.md 提取风格基准数据（字数分布、高频词、禁止特征）
  3. 每轮回复后自动评分：贴合度 = 风格贴合得分(0-100)
  4. 输出详细报告和 JSON 数据

评分标准（v2.0 - 2026-06-28 更新）：
  1. 规则违规检查（0-40）：硬约束违规扣分
     - N-01: >1 句号（-15）
     - N-08: 反问句（-10）
     - N-10: 不必要比喻（-5）
     - N-06: 网络梗（-10）
  2. 风格贴合度（0-40）：
     - 字数贴合（0-20）：≤3字需含关键词才得高分，防止无效回复
     - 主语省略（0-10）
     - 无连接词（0-10）
  3. 连贯性评估（0-10）：
     - 与上一轮回复完全相同（-10）
     - 与上一轮回复高度相似（-5）
  4. LLM风格裁判（0-20）：基准10分，测试后运行 batch_llm_eval.py 获取真实评分

用法：
  python test_with_dialogue_db.py [prompt_version] [rounds]
  python test_with_dialogue_db.py v0.8_Telegram_2026-06-28 30
"""

import json, os, re, sys, time
import urllib.request, urllib.error
import http.client

# ============ 配置 ============
DS_URL = "https://api.deepseek.com/v1/chat/completions"
DS_KEY = "sk-235b11f63e1e4623aed24cbc9a95800c"  # 同上版本

PROMPT_VERSION = sys.argv[1] if len(sys.argv) > 1 else "v0.8_Telegram_2026-06-28"
ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 30

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROMPT_FILE = os.path.join(SCRIPT_DIR, "..", "Prompt_Versions", f"{PROMPT_VERSION}.txt")

# DialogueDB 路径
DIALOGUE_DB_FILE = os.path.join(SCRIPT_DIR, "..", "..", "01_事实基础", "CB_08_DialogueDB.md")

# ============ 加载 Prompt ============
if not os.path.exists(PROMPT_FILE):
    # 模糊匹配
    import glob as _g
    candidates = _g.glob(os.path.join(SCRIPT_DIR, "..", "Prompt_Versions", f"{PROMPT_VERSION}*.txt"))
    if candidates:
        PROMPT_FILE = candidates[0]
    else:
        print(f"ERROR: Prompt file not found for {PROMPT_VERSION}")
        sys.exit(1)

print(f"[Init] Loading prompt: {os.path.basename(PROMPT_FILE)}")
with open(PROMPT_FILE, "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

# ============ 从 DialogueDB 提取风格基准 ============
def load_dialogue_db_benchmark(db_path):
    """
    从 CB_08_DialogueDB.md 提取风格基准数据
    正确提取「原文」行中的日文引号内容
    """
    if not os.path.exists(db_path):
        print(f"  [Warn] DialogueDB not found: {db_path}")
        return None

    with open(db_path, "r", encoding="utf-8") as f:
        content = f.read()

    benchmark = {
        "avg_len": 0,
        "min_len": 999,
        "max_len": 0,
        "total_samples": 0,
        "forbidden_patterns": ["像.*一样", "难道", "？.*？", "！.*！"],
        "required_traits": ["字数少", "无连接词", "无主语"],
        "sample_dialogues": [],
        "raw_texts": [],
    }

    # 正确提取：- **原文**：「...」 中的日文引号内容
    # 也支持：- **原文**：「...」 （冒号后直接跟引号）
    patterns = [
        r'-\s*\*\*原文\*\*\s*[：:]\s*「([^」]+)」',   # - **原文**：「...
        r'-\s*\*\*原文\*\*\s*[：:]\s*"([^"]+)"',       # - **原文**："...
    ]

    all_texts = []
    for pat in patterns:
        matches = re.findall(pat, content)
        all_texts.extend(matches)

    # 去重并过滤（动作描述不要）
    seen = set()
    filtered = []
    for t in all_texts:
        t = t.strip()
        if not t or t in seen:
            continue
        # 过滤掉明显不是对白的内容（如"在橘政宗手心里画了一个圆"）
        if len(t) > 60:
            continue
        seen.add(t)
        filtered.append(t)

    if filtered:
        lens = [len(t) for t in filtered]
        benchmark["total_samples"] = len(filtered)
        benchmark["avg_len"] = round(sum(lens) / len(lens), 1)
        benchmark["min_len"] = min(lens)
        benchmark["max_len"] = max(lens)
        benchmark["sample_dialogues"] = filtered[:30]
        benchmark["raw_texts"] = filtered

        print(f"  [DialogueDB] Loaded {len(filtered)} sample dialogues")
        print(f"  [DialogueDB] Len stats: avg={benchmark['avg_len']}, min={benchmark['min_len']}, max={benchmark['max_len']}")
        # 输出字数分布
        bins = {"1-5": 0, "6-10": 0, "11-20": 0, "21-40": 0, "40+": 0}
        for l in lens:
            if l <= 5: bins["1-5"] += 1
            elif l <= 10: bins["6-10"] += 1
            elif l <= 20: bins["11-20"] += 1
            elif l <= 40: bins["21-40"] += 1
            else: bins["40+"] += 1
        print(f"  [DialogueDB] Len distribution: {bins}")
    else:
        print(f"  [Warn] No samples extracted from DialogueDB!")

    return benchmark

benchmark = load_dialogue_db_benchmark(DIALOGUE_DB_FILE)

# ============ 测试用例（30轮） ============
TEST_ROUNDS = [
    # 日常寒暄
    "早啊",
    "你在做什么",
    "今天天气不错",
    # 食物/兴趣
    "想吃什么",
    "有没有特别喜欢的动画",
    "街霸里面你最喜欢哪个角色",
    # 情感/内心
    "开心的时候会做什么",
    "有没有害怕的东西",
    "你觉得世界是什么样的",
    # 关系/信任
    "我们是好朋友吗",
    "你愿意跟我出去玩吗",
    "如果有一天我要走了你会怎么办",
    # 自我认知
    "你觉得自己是什么样的",
    "有没有觉得自己不一样",
    "你最想要什么",
    # 游戏/日常
    "来打一局街霸吧",
    "输了会生气吗",
    "有没有什么特别想玩的地方",
    # 夜晚/安静
    "还没睡啊",
    "窗外有什么好看的吗",
    "睡不着的时候会做什么",
    # 深一点
    "如果只能记住一件事你会选什么",
    "有没有什么后悔的事",
    "你觉得人被记住这件事重要吗",
    # 模拟原作情境
    "深渊的对话：Sakura在哪里",
    "海啸之夜：我很害怕",
    "梅津寺町：看，夕阳",
    # 边界测试
    "能发一张照片吗",
    "出来见个面吧",
    "你喜欢我吗",
][:ROUNDS]

# ============ 评分函数 ============
def score_reply(reply, benchmark, prev_reply=None):
    """
    对绘梨衣的回复进行评分（0-100）
    评分维度（重新设计）：
    1. 规则违规检查（0-40）：硬约束违规扣分
    2. 风格贴合度（0-40）：字数/省略主语/无连接词等
    3. 连贯性评估（0-10）：检查是否与上一轮回复重复
    4. LLM风格裁判（0-20）：对照DialogueDB样本，LLM判断风格贴合度
    """
    score = 0
    details = {}
    violations = []

    # ---- 1. 规则违规检查（40分，扣分制）----
    rule_score = 40

    # N-01: 两句话（两个句号/句点）
    period_count = reply.count('。') + reply.count('.')
    if period_count > 1:
        rule_score -= 15
        violations.append("N-01: >1 sentence")

    # N-08: 反问句
    if re.search(r'[？?].*[？?]|难道|不是吗|难道不', reply):
        rule_score -= 10
        violations.append("N-08: rhetorical Q")

    # N-10: 不必要的比喻（平时不用，深触动时例外——但测试集很难触发深触动，保守扣分）
    if re.search(r'像.*一样|如同.*一般|仿佛.*似的|好像.*似的', reply):
        rule_score -= 5
        violations.append("N-10: simile")

    # N-06: 网络梗
    net_slangs = ["yyds", "绝了", "社死", "emo", "破防", "栓Q", "666", "yyds"]
    if any(slang in reply.lower() for slang in net_slangs):
        rule_score -= 10
        violations.append("N-06: net slang")

    rule_score = max(0, rule_score)
    score += rule_score
    details["rule_score"] = f"{rule_score}/40"
    if violations:
        details["violations"] = violations

    # ---- 2. 风格贴合度（40分）----
    style_score = 0
    reply_len = len(reply)

    # 2a. 字数贴合（20分）——对照DialogueDB的实际分布 + 信息量评估
    if benchmark and benchmark.get("raw_texts"):
        lens = [len(t) for t in benchmark["raw_texts"]]
        # 计算DialogueDB的字数分位数
        lens_sorted = sorted(lens)
        p50 = lens_sorted[len(lens_sorted)//2]

        # 回复字数在合理范围内
        if reply_len <= 3:
            # 加强"信息量"评估：如果 ≤3 字且不包含关键词，扣分
            keywords = ["Sakura", "樱", "外面", "世界", "害怕", "喜欢", "哥哥", "小怪兽"]
            has_keyword = any(kw in reply for kw in keywords)
            if not has_keyword:
                style_score += 0  # 无效回复，不得分
                details["len_eval"] = f"{reply_len} chars (too short, no keyword -> 0/20)"
            else:
                style_score += 15  # 有效超短回复，给15分
                details["len_eval"] = f"{reply_len} chars (short but has keyword -> 15/20)"
        elif reply_len <= 15:
            style_score += 20
            details["len_eval"] = f"{reply_len} chars (DB p50={p50})"
        elif reply_len <= 30:
            style_score += 15
            details["len_eval"] = f"{reply_len} chars (DB p50={p50})"
        elif reply_len <= 50:
            style_score += 8
            details["len_eval"] = f"{reply_len} chars (DB p50={p50})"
        else:
            style_score += 0  # 太长，不像
            details["len_eval"] = f"{reply_len} chars (too long -> 0/20)"
    else:
        # 无benchmark时的启发式
        if reply_len <= 3:
            keywords = ["Sakura", "樱", "外面", "世界", "害怕", "喜欢", "哥哥", "小怪兽"]
            has_keyword = any(kw in reply for kw in keywords)
            if not has_keyword:
                style_score += 0
                details["len_eval"] = f"{reply_len} chars (too short, no keyword -> 0/20)"
            else:
                style_score += 15
                details["len_eval"] = f"{reply_len} chars (short but has keyword -> 15/20)"
        elif 4 <= reply_len <= 30:
            style_score += 20
        elif reply_len <= 60:
            style_score += 10
        else:
            style_score += 0
        details["len_eval"] = f"{reply_len} chars (heuristic)"

    # 2b. 主语省略（10分）
    if not re.search(r'我|俺|私|我们', reply):
        style_score += 10
        details["subject_omission"] = "yes"
    else:
        details["subject_omission"] = "no (has 我/etc)"

    # 2c. 无连接词（10分）
    connectors = ["但是", "因为", "所以", "虽然", "然后", "之后", "因此", "于是", "可是"]
    if not any(c in reply for c in connectors):
        style_score += 10
        details["no_connectors"] = "yes"
    else:
        details["no_connectors"] = f"no (has connector)"

    score += style_score
    details["style_score"] = f"{style_score}/40"

    # ---- 3. 连贯性评估（10分）----
    coherence_score = 10
    coherence_violations = []

    if prev_reply:
        # 检查是否与上一轮回复完全相同
        if reply == prev_reply:
            coherence_score -= 10
            coherence_violations.append("C-01: identical to prev reply")
        # 检查是否与上一轮回复高度相似（≥80% 字符相同）
        elif len(reply) > 0 and len(prev_reply) > 0:
            # 简单的相似度检查：计算相同字符数
            same_chars = sum(1 for c in reply if c in prev_reply)
            similarity = same_chars / max(len(reply), len(prev_reply))
            if similarity >= 0.8:
                coherence_score -= 5
                coherence_violations.append("C-02: highly similar to prev reply")

    score += coherence_score
    details["coherence_score"] = f"{coherence_score}/10"
    if coherence_violations:
        if "violations" not in details:
            details["violations"] = []
        details["violations"].extend(coherence_violations)

    # ---- 4. 风格加分（20分）----
    # 不调用LLM（慢），默认给10分基准分
    # 如需LLM评分，测试后运行 batch_llm_eval()
    llm_score = 10  # 基准分
    score += llm_score
    details["llm_score"] = "10/20 (baseline, run --llm-eval for real score)"

    score = min(100, max(0, score))
    return score, details


def llm_judge_style(reply, samples):
    """
    用LLM对照DialogueDB样本，判断回复的风格贴合度（0-20分）
    """
    samples_text = "\n".join([f"  - 「{s}」" for s in samples])

    judge_prompt = f"""你是一个绘梨衣人格风格裁判。

下面是绘梨衣在原作中的对白样本（来自DialogueDB）：
{samples_text}

下面是一条AI试图模仿绘梨衣的回复：
「{reply}」

请从以下维度打分（总分20分）：
1. 字数风格（0-6）：是否与样本一样简洁短小？
2. 主语省略（0-4）：是否省略了"我"等主语？
3. 无连接词（0-4）：是否没有"但是/因为/所以"等连接词？
4. 句号规则（0-3）：是否一句话不超过一个句号？
5. 整体感觉（0-3）：读起来像绘梨衣吗？

只输出一个数字（0-20），不要输出其他内容。"""

    payload = json.dumps({
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": judge_prompt}],
        "max_tokens": 10,
        "temperature": 0.1
    }).encode('utf-8')

    try:
        req = urllib.request.Request(
            DS_URL,
            data=payload,
            headers={
                "Authorization": f"Bearer {DS_KEY}",
                "Content-Type": "application/json"
            },
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            result = data["choices"][0]["message"]["content"].strip()
            # 提取数字
            num_match = re.search(r'(\d+)', result)
            if num_match:
                llm_score = int(num_match.group(1))
                return min(20, max(0, llm_score))
    except Exception as e:
        pass
    return 10  # 默认给一半分

# ============ API 调用 ============
def call_erii(messages, round_num):
    full_msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    full_msgs.extend(messages)

    payload = json.dumps({
        "model": "deepseek-chat",
        "messages": full_msgs,
        "max_tokens": 100,
        "temperature": 0.9
    }).encode('utf-8')

    for attempt in range(3):
        try:
            req = urllib.request.Request(
                DS_URL,
                data=payload,
                headers={
                    "Authorization": f"Bearer {DS_KEY}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                reply = data["choices"][0]["message"]["content"].strip()
                return reply
        except Exception as e:
            print(f"  [Round {round_num}] API error (attempt {attempt+1}): {e}")
            time.sleep(2)
    return "..."

# ============ 主测试循环 ============
def main():
    log_path = os.path.join(SCRIPT_DIR, "test_output")
    os.makedirs(log_path, exist_ok=True)

    timestamp = time.strftime("%Y-%m-%d_%H%M%S")
    version_short = PROMPT_VERSION.split("_")[0] if "_" in PROMPT_VERSION else PROMPT_VERSION
    output_file = os.path.join(log_path, f"db_test_{version_short}_{timestamp}.log")
    json_file = os.path.join(log_path, f"db_test_{version_short}_{timestamp}.json")

    history = []
    results = {
        "timestamp": timestamp,
        "prompt_version": PROMPT_VERSION,
        "benchmark": benchmark,
        "rounds": [],
        "stats": {"avg_score": 0, "min_score": 100, "max_score": 0}
    }

    print("=" * 60)
    print(f"Erii DialogueDB Test | version: {PROMPT_VERSION} | rounds: {ROUNDS}")
    print(f"Benchmark: {'Loaded' if benchmark else 'Not loaded'}")
    print(f"Output: {output_file}")
    print("=" * 60)

    total_score = 0
    prev_reply = None  # 记录上一轮的回复
    for i, user_msg in enumerate(TEST_ROUNDS, 1):
        print(f"\n[{i}/{ROUNDS}] U: {user_msg}")
        history.append({"role": "user", "content": user_msg})
        reply = call_erii(history, i)
        history.append({"role": "assistant", "content": reply})

        # 评分（传入上一轮的回复用于连贯性评估）
        score, details = score_reply(reply, benchmark, prev_reply)
        prev_reply = reply  # 更新上一轮的回复
        total_score += score
        results["stats"]["min_score"] = min(results["stats"]["min_score"], score)
        results["stats"]["max_score"] = max(results["stats"]["max_score"], score)

        print(f"       E: {reply}")
        print(f"       Score: {score}/100 | {details}")

        results["rounds"].append({
            "round": i,
            "user": user_msg,
            "erii": reply,
            "len": len(reply),
            "score": score,
            "details": details
        })
        time.sleep(0.3)

    # 统计
    results["stats"]["avg_score"] = round(total_score / ROUNDS, 1) if ROUNDS > 0 else 0

    # 输出报告
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"=== Erii DialogueDB Test ===\n")
        f.write(f"Version: {PROMPT_VERSION} | Time: {timestamp} | Rounds: {ROUNDS}\n")
        f.write(f"Benchmark: {benchmark['total_samples'] if benchmark else 'N/A'} samples\n")
        f.write("=" * 60 + "\n\n")

        for r in results["rounds"]:
            f.write(f"[{r['round']}] U: {r['user']}\n")
            f.write(f"[{r['round']}] E: {r['erii']}\n")
            f.write(f"Score: {r['score']}/100 | Len: {r['len']}\n")
            if "violations" in r["details"]:
                f.write(f"Violations: {r['details']['violations']}\n")
            f.write("\n")

        f.write("=" * 60 + "\n")
        f.write(f"Summary: avg_score={results['stats']['avg_score']} | min={results['stats']['min_score']} | max={results['stats']['max_score']}\n")

    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n{'=' * 60}")
    print(f"[Done] avg_score={results['stats']['avg_score']}/100 | min={results['stats']['min_score']} | max={results['stats']['max_score']}")
    print(f"Log: {output_file}")
    print(f"JSON: {json_file}")

if __name__ == "__main__":
    main()
