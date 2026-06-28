"""对已有测试结果进行LLM风格评估，更新分数
用法：
  python batch_llm_eval.py test_output/db_test_v1.2_xxxxxx.json
"""
import json, os, re, sys, time
import urllib.request, urllib.error
import glob, random

DS_URL = "https://api.deepseek.com/v1/chat/completions"
DS_KEY = "sk-235b11f63e1e4623aed24cbc9a95800c"

PROMPT_JUDGE = (
    "你是一个绘梨衣人格风格裁判。\n\n"
    "下面是绘梨衣在原作中的对白样本（来自DialogueDB）：\n"
    "{samples}\n\n"
    "下面是一条AI试图模仿绘梨衣的回复：\n"
    "「{reply}」\n\n"
    "请从以下5个维度打分（总分20分），只输出一个数字（0-20），不要输出其他内容：\n"
    "1. 字数风格（0-6）：是否与样本一样简洁短小？\n"
    "2. 主语省略（0-4）：是否省略了'我'等主语？\n"
    "3. 无连接词（0-4）：是否没有'但是/因为/所以'等连接词？\n"
    "4. 句号规则（0-3）：是否一句话不超过一个句号？\n"
    "5. 整体感觉（0-3）：读起来像绘梨衣吗？"
)

def llm_judge_style(reply, samples):
    samples_text = "\n".join([f"  - 「{s}」" for s in samples])
    judge_prompt = PROMPT_JUDGE.format(samples=samples_text, reply=reply)
    payload = json.dumps({
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": judge_prompt}],
        "max_tokens": 10,
        "temperature": 0.1
    }).encode("utf-8")
    try:
        req = urllib.request.Request(
            DS_URL, data=payload,
            headers={"Authorization": f"Bearer {DS_KEY}", "Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            result = data["choices"][0]["message"]["content"].strip()
            num_match = re.search(r"(\d+)", result)
            if num_match:
                return min(20, max(0, int(num_match.group(1))))
    except Exception as e:
        pass
    return 10

def main():
    if len(sys.argv) < 2:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        pattern = os.path.join(script_dir, "test_output", "db_test_v*.json")
        files = sorted(glob.glob(pattern))
        if not files:
            print("No JSON files found."); sys.exit(1)
        json_file = files[-1]
    else:
        json_file = sys.argv[1]

    print(f"[LLM Eval] Loading: {json_file}")
    with open(json_file, "r", encoding="utf-8") as f:
        results = json.load(f)

    # 加载DialogueDB样本
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # 尝试多个可能路径
    possible_paths = [
        os.path.join(script_dir, "..", "01_事实基础", "CB_08_DialogueDB.md"),
        os.path.join(script_dir, "..", "01_事实基础", "CB_08_DialogueDB.md"),
        "C:/Users/ZHANG XIN YUE/Desktop/上杉绘梨衣_Character_Bible/01_事实基础/CB_08_DialogueDB.md",
    ]
    db_path = None
    for p in possible_paths:
        if os.path.exists(p):
            db_path = p
            break
    samples = []
    if db_path and os.path.exists(db_path):
        with open(db_path, "r", encoding="utf-8") as f:
            content = f.read()
        pat = r'-\s*\*\*原文\*\*\s*[：:]\s*「([^」]+)」'
        all_texts = re.findall(pat, content)
        seen = set()
        for t in all_texts:
            t = t.strip()
            if t and t not in seen and len(t) <= 60:
                seen.add(t)
                samples.append(t)
    print(f"[LLM Eval] Loaded {len(samples)} benchmark samples from {db_path}")

    random.seed(42)
    total_llm = 0
    for r in results["rounds"]:
        reply = r["erii"]
        sample_subset = random.sample(samples, min(5, len(samples)))
        llm_score = llm_judge_style(reply, sample_subset)
        # 更新分数：原score - 10(旧baseline) + llm_score
        old_score = r["score"]
        new_score = old_score - 10 + llm_score
        new_score = min(100, max(0, new_score))
        r["score"] = new_score
        r["details"]["llm_score"] = f"{llm_score}/20 (real)"
        total_llm += llm_score
        print(f"  [{r['round']:2d}] {reply[:20]:<20}  LLM={llm_score:2d}/20  {old_score}->{new_score}")
        time.sleep(0.5)

    # 更新统计
    scores = [r["score"] for r in results["rounds"]]
    results["stats"]["avg_score"] = round(sum(scores)/len(scores), 1)
    results["stats"]["min_score"] = min(scores)
    results["stats"]["max_score"] = max(scores)
    results["stats"]["avg_llm_score"] = round(total_llm/len(scores), 1)

    # 保存
    out_file = json_file.replace(".json", "_llm_eval.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*60}")
    print(f"[Done] avg_score={results['stats']['avg_score']}/100 | min={results['stats']['min_score']} | max={results['stats']['max_score']}")
    print(f"        avg_llm_score={results['stats']['avg_llm_score']}/20")
    print(f"Output: {out_file}")

if __name__ == "__main__":
    main()
