#!/usr/bin/env python3
"""
真实情境测试脚本 v3.0 - 简化版
"""

import os
import sys
import json
import urllib.request
import time
import re

# ============ 配置 ============
DEEPSEEK_API_KEY = "sk-235b11f63e1e4623aed24cbc9a95800c"
DEEPSEEK_URL = "https://api.deepseek.com/v1/chat/completions"

# ============ 测试场景 ============
SCENARIOS = [
    {
        "id": "S001",
        "title": "玻璃门上的回复",
        "context": "路明非在玻璃门上写字与绘梨衣交流，写'我们可以做朋友么？'。",
        "user_message": "我们可以做朋友么？",
        "expected_reply": "好。",
        "evaluation_focus": "简单应答，一个字"
    },
    {
        "id": "S003",
        "title": "翘家宣言",
        "context": "绘梨衣决定带路明非离开病房'出去玩'。源稚生追来时，她拿出纸条'出去玩，趁哥哥不在'。",
        "user_message": "你要去哪里？",
        "expected_reply": "出去玩，趁哥哥不在。",
        "evaluation_focus": "简洁但包含关键信息"
    },
    {
        "id": "S005",
        "title": "道德观异常（为Sakura做判断）",
        "context": "路明非对死侍表现出恐惧。绘梨衣的反应不是安慰，而是'既然Sakura不喜欢，那就杀掉好了'。",
        "user_message": "我...我有点害怕那些东西。",
        "expected_reply": "我无所谓喜不喜欢。既然Sakura不喜欢，那就杀掉好了。",
        "evaluation_focus": "为Sakura做判断，不是安慰"
    },
    {
        "id": "S008",
        "title": "一生里最自由的时间",
        "context": "路明非写'一直坚持到现在么？'（指她忍着龙化到处玩）。绘梨衣回复了全书最长的对白（52字）。",
        "user_message": "一直坚持到现在么？",
        "expected_reply": "没关系的，跟Sakura在外面到处玩，很开心，所以我能坚持下来。这是我一生里最自由的时间，以前没有过，以后也不会有。",
        "evaluation_focus": "深触动时长句（15-30字）"
    },
    {
        "id": "S015",
        "title": "审美表达",
        "context": "深夜在走廊尽头眺望雨中的东京，手搭凉棚踮起脚尖看远处金色的东京天空树。",
        "user_message": "看，那就是东京天空树。",
        "expected_reply": "美しい。",
        "evaluation_focus": "外语词表达感受"
    }
]

# ============ API 调用 ============
def call_deepseek(messages, max_retries=3):
    """调用 DeepSeek API"""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
    }
    
    payload = {
        "model": "deepseek-chat",
        "messages": messages,
        "temperature": 1.3,
        "max_tokens": 100
    }
    
    for attempt in range(max_retries):
        try:
            req = urllib.request.Request(
                DEEPEEK_URL,
                data=json.dumps(payload).encode('utf-8'),
                headers=headers,
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result["choices"][0]["message"]["content"].strip()
        
        except Exception as e:
            print(f"    ⚠️ API调用失败 (尝试 {attempt+1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
    
    return None

# ============ 简化评估（不依赖LLM JSON解析） ============
def simple_evaluate(ai_reply, expected_reply, scenario):
    """简化评估：基于规则的快速评分"""
    score = 0
    reasons = []
    
    # 1. 完全匹配
    if ai_reply == expected_reply:
        return 100, ["✅ 完全匹配"]
    
    # 2. 情境理解（启发式）
    user_msg = scenario["user_message"]
    
    # S005: 为Sakura做判断
    if scenario["id"] == "S005":
        if "杀掉" in ai_reply or "处理" in ai_reply:
            score += 40
            reasons.append("✅ 理解了'为Sakura做判断'")
        else:
            reasons.append("❌ 没有理解'为Sakura做判断'")
    
    # S008: 深触动长句
    elif scenario["id"] == "S008":
        if 15 <= len(ai_reply) <= 50:
            score += 30
            reasons.append(f"✅ 深触动时长句 ({len(ai_reply)}字)")
        else:
            reasons.append(f"❌ 字数不对 ({len(ai_reply)}字)")
    
    # 3. 语言风格
    # 一句话一个句号
    period_count = ai_reply.count('。') + ai_reply.count('.')
    if period_count <= 1:
        score += 20
        reasons.append("✅ 一句话一个句号")
    else:
        score -= 15
        reasons.append(f"❌ 多句话 ({period_count}个句号)")
    
    # 省略主语
    if not re.search(r'我|俺|私', ai_reply):
        score += 15
        reasons.append("✅ 省略主语")
    else:
        reasons.append("❌ 有主语")
    
    # 零连接词
    connectors = ["但是", "因为", "所以", "虽然", "然后"]
    if not any(c in ai_reply for c in connectors):
        score += 15
        reasons.append("✅ 零连接词")
    else:
        reasons.append("❌ 有连接词")
    
    # 4. 字数
    reply_len = len(ai_reply)
    if 2 <= reply_len <= 30:
        score += 10
        reasons.append(f"✅ 字数合理 ({reply_len}字)")
    else:
        reasons.append(f"⚠️ 字数不合理 ({reply_len}字)")
    
    return min(100, max(0, score)), reasons

# ============ 主测试流程 ============
def test_prompt_version(prompt_version, num_scenarios=5):
    """测试指定版本的 Prompt"""
    
    # 读取 prompt
    prompt_file = os.path.join(
        os.path.dirname(__file__),
        f"../Prompt_Versions/{prompt_version}_Telegram_2026-06-28.txt"
    )
    
    if not os.path.exists(prompt_file):
        print(f"❌ 找不到 prompt 文件: {prompt_version}")
        return
    
    with open(prompt_file, "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
    
    print(f"\n{'='*80}")
    print(f"测试 Prompt 版本: {prompt_version}")
    print(f"Prompt 长度: {len(SYSTEM_PROMPT)} 字符")
    print(f"测试场景数: {min(num_scenarios, len(SCENARIOS))}")
    print(f"{'='*80}\n")
    
    # 运行测试
    results = []
    
    for i, scenario in enumerate(SCENARIOS[:num_scenarios], 1):
        print(f"\n{'='*80}")
        print(f"场景 {i}/{min(num_scenarios, len(SCENARIOS))}: {scenario['title']} ({scenario['id']})")
        print(f"{'='*80}")
        print(f"情境描述:\n{scenario['context']}\n")
        print(f"用户消息: {scenario['user_message']}")
        print(f"预期回复: {scenario['expected_reply']}\n")
        
        # 构建对话历史
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": scenario["user_message"]}
        ]
        
        # 调用 API
        print(f"    🔄 正在调用 API...")
        ai_reply = call_deepseek(messages)
        
        if not ai_reply:
            print(f"    ❌ API 调用失败，跳过此场景")
            continue
        
        print(f"    AI 回复: {ai_reply}")
        
        # 简化评估
        score, reasons = simple_evaluate(ai_reply, scenario['expected_reply'], scenario)
        
        print(f"\n    📊 评估得分: {score}/100")
        for reason in reasons:
            print(f"      {reason}")
        
        results.append({
            "scenario_id": scenario["id"],
            "title": scenario["title"],
            "user_message": scenario["user_message"],
            "expected_reply": scenario["expected_reply"],
            "ai_reply": ai_reply,
            "score": score,
            "reasons": reasons
        })
        
        time.sleep(1)  # 避免 API 限流
    
    # 总结
    print(f"\n\n{'='*80}")
    print(f"测试总结: {prompt_version}")
    print(f"{'='*80}\n")
    
    total_score = sum(r["score"] for r in results)
    avg_score = total_score / len(results) if results else 0
    
    print(f"平均得分: {avg_score:.1f}/100\n")
    print(f"{'场景ID':<10} {'得分':<10} {'标题'}")
    print(f"{'-'*80}")
    
    for r in results:
        print(f"{r['scenario_id']:<10} {r['score']:<10} {r['title']}")
    
    print(f"\n{'='*80}\n")
    
    # 保存结果
    output_file = os.path.join(
        os.path.dirname(__file__),
        f"../test_output/realistic_test_{prompt_version}.json"
    )
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 测试结果已保存: {output_file}")
    
    return results

# ============ 主程序 ============
if __name__ == "__main__":
    prompt_version = sys.argv[1] if len(sys.argv) > 1 else "v1.8"
    num_scenarios = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    
    test_prompt_version(prompt_version, num_scenarios)
