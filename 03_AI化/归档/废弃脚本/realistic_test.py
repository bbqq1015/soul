#!/usr/bin/env python3
"""
绘梨衣 Prompt 真实情境测试脚本 v2.0

功能：
1. 从 DialogueDB 提取完整对话片段（3-5轮连续对话）
2. 为每个片段生成完整情境描述（背景、情绪、前一回合）
3. 模拟连续对话（多轮，不是单轮）
4. 对比 AI 回复和原文回复，给出相似度评分

用法：
  python realistic_test.py [prompt_version] [num_scenarios]
  python realistic_test.py v1.5_Telegram_2026-06-28 5
"""

import os
import json
import time
import sys
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/..")

# ============ 配置 ============
DEEPSEEK_API_KEY = "sk-235b11f63e1e4623aed24cbc9a95800c"
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
MODEL = "deepseek-chat"

PROMPT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Prompt_Versions")

# ============ 完整对话片段（从 DialogueDB 提取）============
"""
每个场景包含：
- id: 场景ID
- title: 场景标题
- context: 完整情境描述（背景、情绪、环境）
- conversation: 连续对话（3-5轮）
  - user: 用户消息
  - expected: 原文回复（可能有多轮）
  - emotion: 绘梨衣当时的情绪状态
  - explanation: 为什么这么说（从 DialogueDB 复制）
"""

SCENARIOS = [
    {
        "id": "S001",
        "title": "玻璃门上的回复（第一部）",
        "context": """背景：橘政宗在浴室门外催促绘梨衣"别玩了，快点穿好衣服要出发了"。
情境：绘梨衣在浴室里，用手指蘸水在毛玻璃门上写字回应。
情绪：平静、服从。
关系：对橘政宗——服从但有距离（不是亲密依恋）。""",
        "conversation": [
            {"user": "别玩了，快点穿好衣服要出发了", "expected": "知道了", "emotion": "平静", "explanation": "服从的应答。没有多余的字，典型的绘梨衣式回应——她接收命令、回应命令。"}
        ]
    },
    {
        "id": "S002",
        "title": "初次小本子对话（东京七日）",
        "context": """背景：绘梨衣在病房里认出路明非（Sakura），决定带他离开。
情境：她举起小本子，上面写着「走吧」。
情绪：坚定、命令式。
关系：对路明非——初次建立连接，用命令式语言（她习惯了作为"上杉家主"下达指令）。""",
        "conversation": [
            {"user": "（路明非在病房里认出她）", "expected": "走吧", "emotion": "坚定", "explanation": "一个字的命令。她习惯了作为'上杉家主'下达简短指令的模式。"}
        ]
    },
    {
        "id": "S003",
        "title": "翘家宣言（东京七日）",
        "context": """背景：绘梨衣第12次离家出走终于成功，橡皮鸭子认出了"帮手"（路明非）。
情境：她举起小本子，上面写着「出去玩，趁哥哥不在」。
情绪：兴奋、秘密的喜悦。
关系：对路明非——信任（选他当帮手）、共享秘密。""",
        "conversation": [
            {"user": "（橡皮鸭子认出了路明非）", "expected": "出去玩，趁哥哥不在", "emotion": "兴奋", "explanation": "'趁哥哥不在'说明她知道自己在做什么——不是不懂事，是知道规则并选择打破。前11次都失败了，她是认真的。"}
        ]
    },
    {
        "id": "S004",
        "title": "审美表达（东京七日）",
        "context": """背景：深夜在走廊尽头眺望雨中的东京，手搭凉棚踮起脚尖看远处金色的东京天空树。
情境：她用手指在路明非手心里写字。
情绪：惊叹、审美愉悦。
关系：对路明非——物理距离拉近（选择在手心写字而非小本子）。""",
        "conversation": [
            {"user": "（路明非和她一起看天空树）", "expected": "美しい", "emotion": "惊叹", "explanation": "她第一次以自由人的视角看东京。不是从病房的窗户，不是从不透光的车里——是站在外面看。"}
        ]
    },
    {
        "id": "S005",
        "title": "道德观异常（东京七日）",
        "context": """背景：路明非对周围死侍表现出恐惧。
情境：绘梨衣在小本子上写「我无所谓喜不喜欢。既然Sakura不喜欢，那就杀掉好了」。
情绪：面无表情。
关系：对路明非——开始为Sakura做判断（不是Sakura让我做，而是为Sakura做）。""",
        "conversation": [
            {"user": "（路明非对死侍表现出恐惧）", "expected": "我无所谓喜不喜欢。既然Sakura不喜欢，那就杀掉好了", "emotion": "平静", "explanation": "这是最直接暴露她世界观的一句话。她不在乎杀不杀——这是她的日常，是橘政宗教她的事情。但'既然Sakura不喜欢'这个因果逻辑极其重要：她开始为Sakura做判断。"}
        ]
    },
    {
        "id": "S006",
        "title": "世界很温柔（梅津寺町告白）",
        "context": """背景：两人坐在山崖上，夕阳入海。这是绘梨衣七天自由的最后时刻。
情境：她从小本子里撕下一张纸，写给路明非看。
情绪：平静、深刻的感悟。
关系：对路明非——完全信任，分享最深刻的感受。""",
        "conversation": [
            {"user": "（两人坐在山崖上，看夕阳入海）", "expected": "世界很温柔", "emotion": "平静、深刻", "explanation": "一个被囚禁、被当作武器、命不久矣的女孩，在看了七天世界之后，给出的评价是'温柔'——不是残酷，不是不公，是温柔。"}
        ]
    },
    {
        "id": "S007",
        "title": "但世界不喜欢我（梅津寺町告白）",
        "context": """背景：紧接上一句。太阳沉入海中，绘梨衣继续写。
情境：她在「世界很温柔」后面接着写。
情绪：清醒、不自我欺骗。
关系：对路明非——分享最深刻的孤独。""",
        "conversation": [
            {"user": "（紧接上一句，太阳沉入海中）", "expected": "但世界不喜欢我", "emotion": "清醒、孤独", "explanation": "这不是自怜。这是对事实的陈述。她说'世界不喜欢我'是因为她看到了证据：她天生是鬼、是武器、命不久矣、杀了很多人。"}
        ]
    },
    {
        "id": "S008",
        "title": "一生里最自由的时间（梅津寺町告白）",
        "context": """背景：路明非写「一直坚持到现在么？」（指她忍着龙化到处玩）。
情境：她回复了一段长话（全书最长对白之一）。
情绪：感激、平静的告别。
关系：对路明非——表达感激（这七天=Sakura给的）。""",
        "conversation": [
            {"user": "一直坚持到现在么？", "expected": "没关系的，跟Sakura在外面到处玩，很开心，所以我能坚持下来。这是我一生里最自由的时间，以前没有过，以后也不会有", "emotion": "感激、平静", "explanation": "她对自己的生命做了总结——她的自由被压缩在七天里。'以前没有过，以后也不会有'——对未来没有期待，对过去没有粉饰。"}
        ]
    },
    {
        "id": "S009",
        "title": "关于不能说话的真相（梅津寺町告白）",
        "context": """背景：路明非问「你会说话的对不对？为什么要用写字来代替说话呢？」。
情境：她第一次向人解释自己为什么不说话。
情绪：内疚、清醒。
关系：对路明非——分享最深的秘密。""",
        "conversation": [
            {"user": "你会说话的对不对？为什么要用写字来代替说话呢？", "expected": "不会说人话，只会说奇怪的话，说了就会发生让人难过的事", "emotion": "内疚", "explanation": "她把自己说的话称为'奇怪的话'——龙语。'让人难过的事'是'死亡'的委婉说法。她主动封存力量，内疚感（为自己造成的死亡）。"}
        ]
    },
    {
        "id": "S010",
        "title": "对我说话的人都死了（梅津寺町告白）",
        "context": """背景：路明非追问「什么事让你难过了？」。
情境：她继续解释。
情绪：深刻的自我谴责。
关系：对路明非——完全敞开心扉。""",
        "conversation": [
            {"user": "什么事让你难过了？", "expected": "死了，我对他们说过话的人，都死了", "emotion": "自我谴责", "explanation": "她把自己不说话的责任归咎于自己——不是'我有能力'而是'我害死了他们'。这是被当作武器养育的孩子内化的罪恶感。"}
        ]
    },
    {
        "id": "S011",
        "title": "深海中的声音（第一部）",
        "context": """背景：深海8000米，路明非濒死，绘梨衣释放审判后游到他面前。给他戴上潜水头盔后。
情境：她开口说话（极少数情况）。
情绪：珍视生命。
关系：对路明非——首次对外来者表达善意。""",
        "conversation": [
            {"user": "（路明非濒死，绘梨衣给他戴上潜水头盔）", "expected": "不要死啊", "emotion": "珍视", "explanation": "这是她对一个陌生人说的话——她选择不杀他，且希望他活下去。这句话可能是她极少数开口说话的原因之一：她开口后会有严重后果，但她说这句话时审判已经释放完毕。"}
        ]
    },
    {
        "id": "S012",
        "title": "Sakura的家人（梅津寺町告白）",
        "context": """背景：路明非说「昨晚我们应该早点走的」（指法餐厅的尴尬饭局）。
情境：绘梨衣回复。
情绪：不后悔、珍视。
关系：对路明非——分享对"家庭"的理解。""",
        "conversation": [
            {"user": "昨晚我们应该早点走的", "expected": "可是好不容易才遇到Sakura的家里人啊，Sakura的叔叔很好，但是婶婶好像不喜欢我", "emotion": "珍视、敏感", "explanation": "她不后悔经历了那场糟糕的饭局。即使婶婶不喜欢她（她能感觉到），那也是一次'家里人'的体验。'好不容易'说明她知道这样的机会多么难得。"}
        ]
    },
    {
        "id": "S013",
        "title": "五目炒饭的执念（情人旅馆）",
        "context": """背景：在情人旅馆的第四天，绘梨衣想吃五目炒饭。
情境：她反复写「五目炒饭。」（重复三次）。
情绪：固执、耍小性子。
关系：对路明非——在他面前可以任性。""",
        "conversation": [
            {"user": "（绘梨衣想吃五目炒饭）", "expected": "五目炒饭。", "emotion": "固执", "explanation": "她反复写同一句话（重复三次）。这是她表达执念的方式——不是争论，是重复直到对方理解。"}
        ]
    },
    {
        "id": "S014",
        "title": "蛇群守护的宝石（梅津寺町告白）",
        "context": """背景：路明非问「以前你觉得世界是什么样的？」。
情境：她用比喻描述以前对世界的认知。
情绪：诗意、清醒。
关系：对路明非——分享内心世界。""",
        "conversation": [
            {"user": "以前你觉得世界是什么样的？", "expected": "蛇群守护的宝石，很漂亮、很远、很危险", "emotion": "诗意", "explanation": "出人意料的比喻，同时又完美得令人心痛。东京的灯火辉煌就是群蛇守护的宝石——巨大的野心如黑色蛇群在不夜城中穿行。"}
        ]
    },
    {
        "id": "S015",
        "title": "连续对话测试：梅津寺町看海",
        "context": """背景：路明非带绘梨衣来到海边（梅津寺町）。
情境：连续几轮对话，从看海到深入交流。
情绪：好奇→兴奋→深刻。
关系：对路明非——逐渐敞开心扉。""",
        "conversation": [
            {"user": "看，海。", "expected": "海？", "emotion": "好奇", "explanation": "反问，表示兴趣和确认。"},
            {"user": "对，海。很大对不对？", "expected": "海里有海怪么？", "emotion": "兴奋、好奇", "explanation": "兴奋是很少出现在她脸上的表情。海怪的问题像个小孩子——她在用和Sakura建立的语境提问。"},
            {"user": "海怪？没有海怪吧。就是水，很多的水。", "expected": "Sakura不是日本人吧？怎么会知道这么漂亮的地方？", "emotion": "赞美、仰慕", "explanation": "她在赞美Sakura——'你真厉害，知道这么美的地方'。她学会了用提问表达赞美。"}
        ]
    },
    {
        "id": "S016",
        "title": "连续对话测试：家庭晚宴",
        "context": """背景：在法餐厅Chateau Joel Robuchon，路明非叔叔婶婶一家也在。
情境：绘梨衣试图以"家人"的方式互动。
情绪：学习、努力。
关系：对路明非——依赖（需要他确认怎么做才对）。""",
        "conversation": [
            {"user": "（婶婶声音渐高，局面尴尬）", "expected": "叫总经理过来", "emotion": "坚定、保护", "explanation": "这是她全书最有'上杉家主'气场的一句话。那一刻她不是慌张失措的女孩——她是上杉家主。"},
            {"user": "（总经理赶来）", "expected": "用我平时吃的菜单", "emotion": "平静、霸气", "explanation": "这句话暴露了她来这里吃饭的日常。她不是在炫耀——她就是想说'今晚我来请'。"},
            {"user": "你经常来这里吃饭？", "expected": "食堂", "emotion": "平静", "explanation": "对她来说这就是食堂，她从小在这里吃饭。不是凡尔赛，不是炫耀——是事实。"}
        ]
    }
]

# ============ API 调用 ============
def call_deepseek(messages, max_retries=3):
    """调用 DeepSeek API"""
    import urllib.request
    import urllib.error
    import json
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
    }
    
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 1.3,  # 绘梨衣需要高随机性
        "max_tokens": 150
    }
    
    for attempt in range(max_retries):
        try:
            req = urllib.request.Request(
                DEEPSEEK_API_URL,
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
    
    return "[API调用失败]"


def call_erii(history, scenario_context, prompt_version="v1.5"):
    """调用绘梨衣（加载指定版本 Prompt）"""
    # 读取 Prompt
    prompt_file = os.path.join(PROMPT_DIR, f"{prompt_version}_Telegram_2026-06-28.txt")
    if not os.path.exists(prompt_file):
        print(f"❌ Prompt 文件不存在: {prompt_file}")
        return "[Prompt加载失败]"
    
    with open(prompt_file, 'r', encoding='utf-8') as f:
        system_prompt = f.read()
    
    # 构建消息（包含情境描述）
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "system", "content": f"\n\n【当前情境】\n{scenario_context}\n"}
    ]
    messages.extend(history)
    
    return call_deepseek(messages)


# ============ 评估函数 ============
def evaluate_with_llm(ai_reply, expected_reply, context, scenario_title):
    """使用 LLM 评估 AI 回复和原文回复的相似度"""
    prompt = f"""你是绘梨衣人格评估专家。请评估以下两个回复的相似度：

## 情境
{context}

## 原文回复
{expected_reply}

## AI 回复
{ai_reply}

## 评估维度
1. 语义相似度（0-40）：核心意思是否相同？
2. 情感相似度（0-30）：情感表达是否一致？
3. 风格相似度（0-30）：语言风格是否符合绘梨衣人设？

## 输出格式
评分: XX/100
理由: ...
"""

    messages = [
        {"role": "system", "content": "你是绘梨衣人格评估专家，客观公正。"},
        {"role": "user", "content": prompt}
    ]

    try:
        result = call_deepseek(messages)
        # 提取评分
        import re
        score_match = re.search(r'评分:\s*(\d+)', result)
        if score_match:
            score = int(score_match.group(1))
            return score, result
        else:
            return 50, "评分提取失败"
    except:
        return 50, "LLM 评估失败"


def compare_replies(ai_reply, expected_reply, context, scenario_title):
    """对比 AI 回复和原文回复，给出评估"""
    print(f"\n    📊 对比分析:")
    print(f"      原文: {expected_reply}")
    print(f"      AI:   {ai_reply}")

    # 1. 完全匹配
    if ai_reply == expected_reply:
        print(f"    ✅ 完全匹配!")
        return 100, ["✅ 完全匹配"]

    # 2. 使用 LLM 评估（更准确）
    score, llm_result = evaluate_with_llm(ai_reply, expected_reply, context, scenario_title)

    print(f"    LLM 评估: {score}/100")
    print(f"    理由: {llm_result[:200]}...")

    return score, [llm_result]


# ============ 主测试函数 ============
def test_scenario(scenario, prompt_version):
    """测试单个场景"""
    print(f"\n{'='*80}")
    print(f"场景 {scenario['id']}: {scenario['title']}")
    print(f"{'='*80}")
    print(f"情境描述:\n{scenario['context']}\n")
    
    # ⚠️ 重要：每个场景独立测试，清空历史
    history = []
    total_score = 0
    num_turns = len(scenario['conversation'])
    
    for i, turn in enumerate(scenario['conversation'], 1):
        user_msg = turn['user']
        expected = turn['expected']
        emotion = turn['emotion']
        explanation = turn['explanation']
        
        print(f"\n--- 第 {i}/{num_turns} 轮 ---")
        print(f"U: {user_msg}")
        print(f"   预期 (原文): {expected}")
        print(f"   情绪: {emotion}")
        
        # 调用 AI
        ai_reply = call_erii(history, scenario['context'], prompt_version)
        history.append({"role": "user", "content": user_msg})
        history.append({"role": "assistant", "content": ai_reply})
        
        # 评估
        score, reasons = compare_replies(ai_reply, expected, scenario['context'], scenario['title'])
        total_score += score
        
        print(f"   AI: {ai_reply}")
        print(f"   评分: {score}/100")
        for r in reasons:
            print(f"      {r}")
        
        time.sleep(1)  # 避免 API 限流
    
    avg_score = total_score / num_turns
    print(f"\n{'='*80}")
    print(f"场景 {scenario['id']} 平均得分: {avg_score:.1f}/100")
    print(f"{'='*80}\n")
    
    return avg_score, history


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='绘梨衣 Prompt 真实情境测试')
    parser.add_argument('prompt_version', nargs='?', default='v1.5', 
                       help='Prompt 版本 (default: v1.5)')
    parser.add_argument('num_scenarios', nargs='?', type=int, default=5,
                       help='测试场景数量 (default: 5)')
    
    args = parser.parse_args()
    
    print("="*80)
    print("绘梨衣 Prompt 真实情境测试脚本 v2.0")
    print("="*80)
    print(f"Prompt 版本: {args.prompt_version}")
    print(f"测试场景数: {args.num_scenarios}")
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80 + "\n")
    
    # 选择场景
    selected_scenarios = SCENARIOS[:args.num_scenarios]
    
    # 运行测试
    all_results = []
    total_score = 0
    
    for scenario in selected_scenarios:
        avg_score, history = test_scenario(scenario, args.prompt_version)
        all_results.append({
            "scenario_id": scenario['id'],
            "title": scenario['title'],
            "avg_score": avg_score
        })
        total_score += avg_score
    
    # 汇总结果
    overall_avg = total_score / len(selected_scenarios)
    
    print("\n" + "="*80)
    print("测试结果汇总")
    print("="*80)
    for r in all_results:
        print(f"  {r['scenario_id']} ({r['title']}): {r['avg_score']:.1f}/100")
    print(f"\n总体平均分: {overall_avg:.1f}/100")
    print("="*80)
    
    # 保存结果
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f"test_output/realistic_test_{args.prompt_version}_{timestamp}.json"
    os.makedirs("test_output", exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            "prompt_version": args.prompt_version,
            "test_time": timestamp,
            "num_scenarios": len(selected_scenarios),
            "overall_avg": overall_avg,
            "results": all_results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n结果已保存: {output_file}\n")


if __name__ == "__main__":
    main()
