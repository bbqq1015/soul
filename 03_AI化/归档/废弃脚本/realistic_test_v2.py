#!/usr/bin/env python3
"""
真实情境测试脚本 v2.1 - 修复版
功能：
  1. 测试 AI 在真实情境下的回复
  2. 使用 LLM 评估相似度
  3. 支持命令行参数：python realistic_test_v2.py <prompt_version> <num_scenarios>
"""

import os
import sys
import json
import urllib.request
import time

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
                DEEPSEEK_URL,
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

# ============ LLM 评估 ============
def llm_evaluate(ai_reply, expected_reply, context, scenario_title):
    """使用 LLM 评估 AI 回复与原文回复的相似度"""
    eval_prompt = f"""你是一个专业的角色扮演评估专家。请评估 AI 的回复与原文回复的相似度。

## 情境
{context}

## 原文回复
{expected_reply}

## AI 回复
{ai_reply}

## 评估维度
1. **情境理解**（0-30分）：AI 是否理解了情境？
2. **语言风格**（0-30分）：AI 的回复是否符合角色的语言风格（简洁、零连接词、省略主语）？
3. **情感表达**（0-20分）：AI 的情感表达是否与原文一致？
4. **关键信息**（0-20分）：AI 的回复是否包含了原文中的关键信息？

## 输出格式（JSON）
只输出 JSON，不要输出其他内容。
{{
    "total_score": 0-100,
    "breakdown": {{
        "situation_understanding": 0-30,
        "language_style": 0-30,
        "emotion_expression": 0-20,
        "key_information": 0-20
    }},
    "analysis": "简要分析 AI 回复的优缺点",
    "suggestion": "如何改进 AI 回复，使其更接近原文"
}}
"""
    
    messages = [
        {"role": "system", "content": "你是专业的角色扮演评估专家。"},
        {"role": "user", "content": eval_prompt}
    ]
    
    response = call_deepseek(messages)
    if not response:
        return 0, {"error": "LLM 评估失败"}
    
    try:
        # 提取 JSON
        import re
        json_match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group(1))
        else:
            result = json.loads(response)
        
        return result.get("total_score", 0), result
    except:
        return 0, {"error": "LLM 评估解析失败", "raw_response": response}

# ============ 主测试流程 ============
def test_prompt_version(prompt_version, num_scenarios=5):
    """测试指定版本的 Prompt"""
    
    # 读取 prompt
    prompt_file = os.path.join(
        os.path.dirname(__file__),
        f"../Prompt_Versions/{prompt_version}_Telegram_2026-06-28.txt"
    )
    
    if not os.path.exists(prompt_file):
        # 尝试不带日期的
        prompt_file = os.path.join(
            os.path.dirname(__file__),
            f"../Prompt_Versions/{prompt_version}_Telegram.txt"
        )
    
    if not os.path.exists(prompt_file):
        print(f"❌ 找不到 prompt 文件: {prompt_version}")
        print("可用的 prompt 文件:")
        prompt_dir = os.path.join(os.path.dirname(__file__), "../Prompt_Versions")
        for f in sorted(os.listdir(prompt_dir)):
            if f.endswith(".txt"):
                print(f"  - {f}")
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
        
        # 构建对话历史（只有用户消息，不需要历史）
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
        
        # LLM 评估
        print(f"    🔄 正在 LLM 评估...")
        score, details = llm_evaluate(
            ai_reply,
            scenario['expected_reply'],
            scenario['context'],
            scenario['title']
        )
        
        print(f"\n    📊 LLM 评估得分: {score}/100")
        if isinstance(details, dict) and "breakdown" in details:
            print(f"      情境理解: {details['breakdown'].get('situation_understanding', 0)}/30")
            print(f"      语言风格: {details['breakdown'].get('language_style', 0)}/30")
            print(f"      情感表达: {details['breakdown'].get('emotion_expression', 0)}/20")
            print(f"      关键信息: {details['breakdown'].get('key_information', 0)}/20")
            print(f"\n    分析: {details.get('analysis', '无')}")
        
        results.append({
            "scenario_id": scenario["id"],
            "title": scenario["title"],
            "user_message": scenario["user_message"],
            "expected_reply": scenario["expected_reply"],
            "ai_reply": ai_reply,
            "score": score,
            "details": details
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
