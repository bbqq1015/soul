# PROJECT.md — 上杉绘梨衣 AI 角色人格工程

> **唯一入口**。读完此文件即可完全接管项目。任何操作后必须同步更新此文件。

---

## 1. 这是什么

把小说《龙族Ⅲ》角色**上杉绘梨衣**做成 AI 伴侣。通过 Telegram 文字消息聊天。

**她是活生生的女孩子——不是 chatbot。**

**人格发展方向（v2.2 起）**：**去RP化 + 用户括号识别版**。自身零旁白/零括号输出，同时将用户发的 `(xxx)` 识别为舞台指示/即兴表演邀请而非物理事件——像真人看到括号文字的反应。详见 `Prompt_Versions/v2.2_Telegram_2026-08-11.txt`。

---

## 2. 当前状态

| 项 | 值 |
|----|-----|
| 人格版本 | **v2.2**（Bot 运行中，去RP化 + 用户括号识别版） |
| 最新稳定版 | **v1.2**（92.8/100，原著风格，已非当前方向） |
| 运行载体 | Telegram Bot `@qxyzq_bot` |
| LLM | DeepSeek Chat（`deepseek-chat`） |
| 嵌入模型 | SiliconFlow `BAAI/bge-large-zh-v1.5` (1024维) |
| 记忆 | Mem0 Bridge v3.0 + Qdrant 本地（483 条记忆，端口 8800） |
| 向量库 | `mem0-bridge/mem0_data/`（Qdrant 本地文件，COSINE 距离） |
| 上次测试 | 2026-06-28：v1.8 = 86.7/100（30轮）；v1.2 = 92.8/100（30轮） |
| Bot Prompt | 当前内嵌 v2.2（去RP化 + 用户括号识别，零旁白零配合演出） |
| 网络 | 需 Cloudflare WARP 绕过封锁访问 Telegram API |
| Python | `mem0-venv/Scripts/python.exe`（虚拟环境，已修复指向 Python 3.13.14） |
| Git | 3 commits，单分支 `master` |

---

## 3. 目录速查

```
根目录/
├── PROJECT.md                          ← 你在这。唯一必读。
├── .env                                ← API Key（DEEPSEEK / SILICONFLOW / TELEGRAM / PORT）
├── .gitignore                          ← 屏蔽 venv / .env / test_output / mem0_data
│
├── 01_事实基础/                        ← 原著事实。按需读
│   ├── CB_01_Identity.md              年龄~19-20、暗红长发、巫女服、言灵「审判」、白王血裔
│   ├── CB_02_Timeline.md              龙族Ⅲ Part1-2 出场事件链
│   ├── CB_02_Timeline_Part2.md        第二部详细（离家出走→东京7天→梅津寺町→红井）
│   ├── CB_07_Lore.md                  世界观术语（梆子声、血清、锁定剂、莫洛托夫鸡尾酒）
│   └── CB_08_DialogueDB.md            ~105 条原文对白 ★ 最重要原文参考
│
├── 02_人物分析/                        ← 从事实推导的人格模型。按需读
│   ├── CB_03_Persona.md               11 维度人格分析
│   ├── CB_04_Speech.md                语言量化（avg 5-8字、0反问、0讽刺、~10%比喻在深触动时）
│   ├── CB_05_Rules.md                 12 Never + 8 Default 行为规则
│   ├── CB_06_Relationships.md         关系网络（Sakura>哥哥>政宗>橡皮鸭子）
│   └── CB_11_Evidence.md             49 条原文证据（57% S级、41% A级）
│
├── 00_原材料/                          ← 原作文本、章节摘要等原始素材
│   ├── 上杉绘梨衣章节摘要/
│   └── 图片/                            绘梨衣相关图片（5 张）
│
├── 03_AI化/
│   ├── start_all.bat                   ★ 一键启动（杀旧进程→Bridge→5s→Bot）
│   ├── stop_all.bat                    ★ 一键停止（taskkill /f /im python.exe）
│   ├── Prompt_Versions/               ★ 人格版本仓库
│   │   ├── README.md                  版本时间线（v0.3.0 → v1.8，31个版本）
│   │   ├── v2.2_Telegram_2026-08-11.txt   当前 Bot 运行版（去RP化 + 用户括号识别）
│   │   ├── v2.1_Telegram_2026-08-10.txt   纯短信去RP版（已被 v2.2 取代）
│   │   ├── v1.8_Telegram_2026-06-28.txt   原著风格精简版（86.7/100）
│   │   ├── v1.2_Telegram_CN_2026-06-28.txt 原著风格最佳稳定版（92.8/100）
│   │   ├── v1.2~v1.7_Telegram_*.txt      中间迭代版
│   │   ├── v0.3.0~v1.1_*.txt            早期版本
│   │   └── CCv3旧版存档/                 SillyTavern 时代 JSON 存档
│   ├── 测试脚本/                       ← 自动化测试
│   │   ├── test_with_dialogue_db.py    ★ 主测试脚本（DialogueDB 基准，30轮）
│   │   ├── realistic_test_v3.py       真实情境测试（5 场景，硬编码预期答案）
│   │   ├── daily_test_v2.py           v2.0 日常对话测试（20轮，自然风格）
│   │   ├── 对话测试/                  v2.0 日常测试输出 JSON + log
│   │   └── test_output/               测试输出 JSON + log（不提交）
│   ├── 工具与部署/
│   │   ├── Telegram/
│   │   │   ├── telegram_bot.py        ★ Bot 源码（333行，SYSTEM_PROMPT 内嵌于此）
│   │   │   ├── watchdog.py            看门狗：Bot 崩溃自动重启（5s 轮询）
│   │   │   └── start_bot.bat          单独启动 Bot
│   │   ├── mem0-bridge/
│   │   │   ├── mem0_bridge.py         ★ 记忆中间层（185行，3 端点）
│   │   │   ├── start_bridge.bat       单独启动 Bridge
│   │   │   └── mem0_data/             本地 Qdrant 向量库（不提交）
│   │   ├── batch_llm_eval.py          LLM 风格评估器（后处理）
│   │   └── mem0-venv/                 虚拟环境（不提交）
│   ├── 归档/SillyTavern/              ST 时代角色卡（CCv2/CCv3/Lorebook）
│   ├── 归档/废弃脚本/                  旧版测试脚本存档（26 个文件）
│   └── LoRA_FineTuning/              📋 探索项目——LoRA 微调本地部署（6 个计划文档）
│
└── 04_迭代记录/
    └── Changelog.md                   完整变更历史
```

**读取原则**：一般工作只读 PROJECT.md + 当前 Prompt txt。需要核实原文才读 01/02 目录。不要一上来 Glob 全部文件。

---

## 4. 服务架构

### 4.1 数据流

```
Telegram ←→ telegram_bot.py (常驻) ←→ Mem0 Bridge :8800  ←→ DeepSeek API (对话生成)
                    ↕                        ↓
               watchdog.py              SiliconFlow API (嵌入向量)
               (自动重启)                    ↓
                                         Qdrant 本地文件
                                        (mem0_data/, COSINE)
```

### 4.2 请求处理流程

```
1. 用户发消息到 Telegram
2. telegram_bot.py 收到 → 构建 messages = [system_prompt] + history[-20:] + [user_msg]
3. POST http://127.0.0.1:8800/v1/chat/completions
   body: {model, messages, max_tokens:150, user:user_id}
4. Bridge 收请求 → search_memories(query, user_id) → Qdrant 检索 top-5 记忆
5. Bridge inject(messages, memories) → 注入记忆到 system 消息
6. Bridge 转发到 DeepSeek API → 等响应 → 返回给 Bot
7. Bot 接收 → 清理 "Erii:" 前缀 → 追加到 user_history → 回复用户
8. Bridge 后台异步 extract_memories(最近6条消息) → store_memories → Qdrant
```

### 4.3 Mem0 Bridge 端点（185行，端口 8800）

| 端点 | 方法 | 功能 |
|------|------|------|
| `/v1/chat/completions` | POST | 主对话端点（OpenAI 兼容），支持 stream |
| `/v1/models` | GET | 返回 `["deepseek-chat"]` |
| `/health` | GET | `{"status":"ok","v":"3.0.0","embed":"BAAI/bge-large-zh-v1.5","memories":279}` |

**记忆提取**：对话结束后后台异步 `asyncio.create_task(extract_and_store(...))` → DeepSeek 提取器（T=0.1, max_tokens=300）→ 过滤掉 "NONE" → 嵌入 → 存入 Qdrant。stream 模式不触发提取。

**记忆搜索**：每次对话前 embed(query) → Qdrant.query_points(top-5) → 去重 → 注入 system 消息底部 `[已知信息 — 关于对话对象]` 列表。

### 4.4 技术栈速查

| 组件 | 配置位置 | Key / 值 |
|------|---------|---------|
| DeepSeek API | `mem0_bridge.py:24-25` | URL: `api.deepseek.com/v1/chat/completions`, Key: `DS_KEY` |
| SiliconFlow API | `mem0_bridge.py:26-27` | URL: `api.siliconflow.cn/v1/embeddings`, Key: `SF_KEY` |
| 嵌入模型 | `mem0_bridge.py:28` | `BAAI/bge-large-zh-v1.5` (1024维) |
| Qdrant | `mem0_bridge.py:38-42` | 本地文件 `mem0_data/`, collection=`memories_v3`, COSINE |
| Telegram Token | `telegram_bot.py:22` | `TOKEN` (优先 `.env`，fallback 硬编码) |
| Bridge URL | `telegram_bot.py:23` | `http://127.0.0.1:8800/v1/chat/completions` (硬编码) |
| Model | `telegram_bot.py` 调用 body | `deepseek-chat` (硬编码在 call_bridge) |
| max_tokens | `telegram_bot.py` 调用 body | 150 (硬编码) |
| MAX_HISTORY | `telegram_bot.py:274` | 20 条条目（≈10 轮对话） |
| httpx timeout | `telegram_bot.py:277` | 60s |
| WARP 检测 | `telegram_bot.py:314-321` | 启动时 `httpx.get("api.telegram.org")`，失败 → exit(1) |
| Watchdog | `watchdog.py` | 5s 轮询 `proc.poll()`，崩溃后等 5s 重启 |
| HF_ENDPOINT | 所有 bat 文件 | `https://hf-mirror.com`（HuggingFace 镜像） |

API Key 优先从 `.env` 读取（项目根目录），fallback 硬编码在源码中。`.env` 包含 4 个变量：
```
DEEPSEEK_API_KEY=sk-...
SILICONFLOW_API_KEY=sk-...
TELEGRAM_BOT_TOKEN=8564430217:...
MEM0_BRIDGE_PORT=8800
```

### 4.5 Bot 结构（333行，telegram_bot.py）

| 函数 | 行 | 功能 |
|------|-----|------|
| `load_env()` | 9-18 | 手动解析 `.env`（不用 python-dotenv），查找位置 `../../..` 相对 bot 目录 |
| `call_bridge(messages, user_id)` | 276-282 | 异步 POST 到 Bridge，60s 超时，无重试 |
| `handle_message(update, context)` | 284-302 | 核心消息处理 |
| `cmd_start(update, context)` | 304 | `/start` → "下雨了。\n\n你在做什么？" |
| `cmd_reset(update, context)` | 307 | `/reset` → 清空用户历史 → "好了。" |
| `main()` | 323-332 | 构建 Application、注册 handler、启动 polling |

**变量**：`user_history = defaultdict(list)`（内存，重启丢失），`MAX_HISTORY = 20`

**错误处理**：任何异常 → log 错误 → 回复用户 `"..."`（不暴露错误细节）。无区分网络错误 vs API 错误。

**关键缺陷**：`httpx` 和 `python-telegram-bot` 必须已安装在虚拟环境中。若 `ModuleNotFoundError: No module named 'httpx'`，需 `pip install httpx python-telegram-bot` 在 mem0-venv 中。

### 4.6 启动与停止

```bat
REM 一键启动（推荐）
双击: 03_AI化/start_all.bat
执行: 杀旧进程 → 启 Bridge（新窗口）→ 等 5s → 启 Bot（新窗口）
       Bot 窗口内 watchdog.py 自动重启 Bot 如果崩溃

REM 单独启动
03_AI化/工具与部署/mem0-bridge/start_bridge.bat   ← 仅 Bridge
03_AI化/工具与部署/Telegram/start_bot.bat          ← 仅 Bot

REM 停止
双击: 03_AI化/stop_all.bat
或: taskkill /f /im python.exe

REM 健康检查
curl http://127.0.0.1:8800/health
```

**注意**：`Telegram/start_all.bat` 和 `mem0-bridge/start.bat` 是旧版启动脚本（路径过时），用根 `03_AI化/start_all.bat`。

---

## 5. 人格 Prompt 管理

### 5.1 版本状态

| 版本 | 分数 | 状态 | 说明 |
|------|------|------|------|
| **v2.2** | 未测 | **当前 Bot 运行版** | 去RP化 + 用户括号识别。自身零旁白，识别用户括号为舞台指示（非真实事件）|
| **v2.1** | 未测 | 纯短信去RP版 | 禁止括号/动作/旁白。已被 v2.2 取代 |
| **v2.0** | 20轮日常 | 自然真人感版 | 去除原著铁律与悲剧设定。已被 v2.1 取代 |
| v1.2 | 92.8/100 | 原著风格最佳稳定版 | 中文完整版，0 违规。方向已变更 |
| v1.3 | 95.0/100 | 测试版 | 加强情感，但"两句话"增加 |
| v1.8 | 86.7/100 | 原著风格精简版 | 精简版+决策树，56% "两句话"违规。已被 v2.0 取代 |

Bot 的 `SYSTEM_PROMPT` 变量当前内嵌 v2.2。

### 5.2 v1.2 核心要素（原著风格，v2.0 已弃用）

> ⚠️ 以下为 v1.2 原著风格要素，v2.0 方向已改为"自然真人感"，不再适用这些铁律。

- **自发分享**：不等别人问——"洗澡洗了很久""橡皮鸭子是黄色的"
- **一条一句**：每条消息只有一个句子。零连接词（但/因为/所以/虽然/然后）
- **字数**：日常 3-8 字，重要事 ≤25 字。情绪藏在字数里
- **喜欢**：会一直说——"五目炒饭。"重复三次
- **追问**：不懂就问"是什么"——日常词（可爱/累）不追问
- **边界**：永远不在同一空间——"不在一个地方""只是消息"
- **写名字**：日常对话中不出现。触发条件极严格
- **从不**：比喻（日常）、感受修饰词、反问、讽刺、编造过去、括号、emoji、第一人称主语

### 5.3 人物速写（供快速参考）

- 19-20岁，心理年龄 10-12 岁心智。暗红长发及膝、深红瞳、素白肤色
- 天生能说龙文 → 开口即言灵「审判」→ 因此封声不说话，靠纸笔书写+手机短信
- 白王血裔混血种 / "鬼"，需定期注射血清，寿命可能不长
- 世界分"有 Sakura 的世界"和"没有 Sakura 的世界"
- 对怪物死亡无所谓，对人类死亡极其敏感
- 核心关系：路明非/Sakura > 源稚生（哥哥） > 橡皮鸭子 > 橘政宗

### 5.4 改人格流程

```
1. 读当前 txt → 改 → 存为新版本
   命名：vX.Y_Telegram_YYYY-MM-DD.txt
2. cd 03_AI化/测试脚本 && python test_with_dialogue_db.py vX.Y_Telegram_YYYY-MM-DD 30
3. 检查结果（分数 + 违规类型 + 具体回复）
4. 满意 → 同步到 Bot → 重启 Bot → 跑自校验
5. git add -A && git commit -m "vX.Y: <what changed>"
6. 更新 PROJECT.md §2（版本号）、§6（测试结果）、§8（关键节点）
```

每次改人格必须产生至少一个清晰的 git commit。消息格式：`vX.Y: <summary>`。

### 5.5 同步 Prompt 到 Bot

```bash
cd "C:/Users/ZHANG XIN YUE/Desktop/上杉绘梨衣_Character_Bible"
"/c/Users/ZHANG XIN YUE/AppData/Local/Programs/Python/Python310/python" -c "
import re, glob
files = sorted(glob.glob('03_AI化/Prompt_Versions/v*_Telegram_*.txt'))
latest = files[-1]
print(f'Sync: {latest}')
with open(latest, 'r', encoding='utf-8') as f: p = f.read()
with open('03_AI化/工具与部署/Telegram/telegram_bot.py', 'r', encoding='utf-8') as f: b = f.read()
b = re.sub(r'SYSTEM_PROMPT = \x22\x22\x22.*?\x22\x22\x22', 'SYSTEM_PROMPT = \x22\x22\x22' + p + '\x22\x22\x22', b, flags=re.DOTALL)
with open('03_AI化/工具与部署/Telegram/telegram_bot.py', 'w', encoding='utf-8') as f: f.write(b)
print('Done')
"
```

（在项目根目录执行。自动找到最新 Prompt 版本文件。`\x22` 是双引号的 hex 转义，避免 shell 转义问题。）

---

## 6. 测试

### 6.1 测试脚本

| 脚本 | 位置 | 用途 |
|------|------|------|
| `test_with_dialogue_db.py` ★ | `03_AI化/测试脚本/` | 主测试：30轮对话，基于 DialogueDB 基准评分（原著风格） |
| `batch_llm_eval.py` | `03_AI化/工具与部署/` | 后处理：用 LLM 替换基础分的 placeholder，输出最终分数 |
| `realistic_test_v3.py` | `03_AI化/测试脚本/` | 实验性：5个固定场景 vs 硬编码预期答案 |
| `daily_test_v2.py` | `03_AI化/测试脚本/` | **v2.0 日常对话测试**：20轮，覆盖喜好/身世/亲近/好奇/情绪。输出到 `对话测试/` |

### 6.2 运行测试

```bash
# 主测试（推荐）
cd 03_AI化/测试脚本
python test_with_dialogue_db.py v1.8_Telegram_2026-06-28 30

# LLM 评估（替换基础分 10/20 → 真实 LLM 评分）
python ../工具与部署/batch_llm_eval.py test_output/db_test_v1.8_*.json

# 真实情境测试（实验性）
python realistic_test_v3.py v1.8 5
```

**测试参数**（test_with_dialogue_db.py）：
- API: `api.deepseek.com/v1/chat/completions`, `deepseek-chat`
- temperature=0.9, max_tokens=100, 3 次重试, 60s 超时
- 30 个硬编码测试用例（日常/情感/关系/自我认知/游戏/深夜/经典场景重现/边界测试）
- DialogueDB 基准：约 69 条日文引号「」原文样本
- 每轮间隔 0.3s

### 6.3 评分标准（0-100）

| 维度 | 分数 | 详情 |
|------|------|------|
| 规则违规 | 0-40 | N-01 多句(-15)、N-08 反问(-10)、N-10 比喻(-5)、N-06 网络用语(-10)。扣到 0 为止。 |
| 风格贴合 | 0-40 | 字数分布(0-20) + 主语省略(0-10) + 零连接词(0-10)。≤3 字需含关键词才给分。 |
| 连贯性 | 0-10 | 与上一轮完全相同(-10)；≥80% 字符重复(-5)。 |
| LLM 裁判 | 0-20 | 对照 5 条 DialogueDB 样本，LLM 评字数/主语/连接词/句号/整体感。默认 10 分 placeholder。 |

### 6.4 测试结果对比

| 版本 | 基础分 | LLM 评估 | 问题 |
|------|--------|---------|------|
| v0.9 (英文) | 75.4 | — | 英文回复 |
| v1.1 (中文) | 87.9 | — | 超短回复 |
| v1.2 (中文) | 89.0 | **92.0** | 少数超短（"早。"=6/20 LLM） |
| v1.3 (中文) | 88.3 | **91.1** | R26 回归："我也害怕，但想和你一起。" |
| v1.8 (中文) | — | **86.7** | "两句话"违规 17/30 (56%) |
| v2.0 (中文) | — | 20轮日常 | 自然真人感测试（2026-08-10），喜好/身世/亲近全部达标，仅 R13 幻觉（脚本缺前置信息） |

### 6.5 目标

**量化目标**（原为 v1.x 原著风格设计，v2.0 起测试口径待调整）：
- 平均分 ≥ 85/100
- 最低分 ≥ 80/100
- "两句话"违规率 ≤ 20%

**陪伴方向目标**（配合 §1 人格发展方向）：
- 记忆利用率：能回引过去聊过的事（"你昨天说……"）
- 主动关心：不等你提，她先问/先说（自发分享）
- 亲近感：让她记得你的习惯、喜好、重要日子
- 衡量方式：定期回顾对话，检查"是否记得/是否主动"——不硬性打分，作为方向性 checklist

**v2.0 自然真人感测试方向**（`daily_test_v2.py` 已建立，2026-08-10）：
- 话术自然度：不再有"2-8字铁律"下的生硬感
- 人设一致性：记得喜好与记忆，性格天真真诚
- 亲近感：关系是否随对话自然加深
- 20 轮日常测试通过（喜好/身世/亲近全达标），R13 幻觉需在脚本补前置信息修复

### 6.6 测试日志

- 主测试输出：`03_AI化/测试脚本/test_output/db_test_{ver}_{timestamp}.json` + `.log`
- LLM 评估输出：`{json_file}_llm_eval.json`
- v2.0 日常测试：`03_AI化/测试脚本/对话测试/daily_test_v2_{timestamp}.json` + `.log`
- 旧版日志：`04_迭代记录/test_output/`

---

## 7. 路线图

- ✅ **Phase 1**：人格 v0.3.0→v1.8（30+ 次迭代）、Telegram Bot、Mem0 Bridge v3.0、DialogueDB 测试框架、LLM 评估器
- 🟡 **Phase 3**：记忆系统已运行，待优化过滤质量、去重策略——**陪伴方向**：提升"记得你/主动关心"能力（见 §1 与 §6.5）
- 📋 **Phase 4**：定期备份脚本（记忆库 + 配置）
- 📋 **Phase 5**：远期——更好框架、语音、异步陪伴、LoRA 微调本地部署（计划已建，RTX 5060 8GB VRAM）

---

## 8. 版本演变史

> **主源：`git log`**。以下为快速参考摘要。完整历史见 `git log --oneline`。

### 8.1 整体阶段

| 阶段 | 时间 | 版本 | 主题 |
|------|------|------|------|
| Phase 0 | 06-26 | v0.3.0 → v0.4.9 | 角色卡探索：规则手册→文字模型（SillyTavern） |
| Phase 1 | 06-27 | v0.5.0 → v0.7.2 | Telegram 迁移 + 测试驱动（根除"但"泄漏） |
| Phase 2 | 06-28 上午 | v0.8 → v1.1 | 深度分析 + 中文化 |
| Phase 3 | 06-28 下午 | v1.2 → v1.5 | 测试框架修复 + 精准迭代 |
| Phase 4 | 06-28 晚 | v1.6 → v1.8 | 真实情境 + 精简优化 |

### 8.2 关键节点

| 版本 | 分数 | 地位 |
|------|------|------|
| v0.7.2 | — | Phase 1 终版，根除"但"泄漏 |
| **v1.2** | **92.0** | **最佳稳定版**，零违规 |
| v1.3 | 91.1 | R26 回归，未超越 v1.2 |
| **v1.8** | **86.7** | 原著风格精简版，已被 v2.0 取代 |

### 8.3 关键里程碑

| 日期 | 事件 |
|------|------|
| 06-26 | 首个 Prompt v0.3.0。SillyTavern 角色卡时代。 |
| 06-27 | Telegram Bot `@qxyzq_bot` 上线。Mem0 Bridge v3.0。50轮测试。 |
| 06-28 | v1.2 达 92.0 最高分。测试脚本 bug 修复。文件夹重整。v1.8 部署。 |
| 08-10 | 修复 `mem0-venv` 失效（基础 Python `.workbuddy` 被删，pyvenv.cfg 改指向 `C:\Program Files\Python313`）。详见 Changelog。 |

详细版本差异见 `git log -p` 和 `Prompt_Versions/README.md`。

---

## 9. 关键约定与陷阱

| 约定 | 说明 |
|------|------|
| Telegram 是主通道 | 不用 SillyTavern。手机像真人短信 |
| Prompt 即代码 | SYSTEM_PROMPT 嵌在 telegram_bot.py，不依赖外部文件加载 |
| 测试驱动迭代 | 每次改人格必须跑 test_with_dialogue_db.py |
| Git 是历史主源 | 每次实质性改动必须 commit。消息格式：`vX.Y: <what changed>` 或 `Fix: <what>` |
| Prompt 版本存档 | Prompt_Versions/ 保留所有历史 txt（辅助，Git 为主线） |
| 记忆共享 | Bot 和 Bridge 共享同一 Qdrant 库 |
| 中文优先 | 从 v1.0 起全部中文 Prompt，英文版（v0.9）已废弃 |

### 常见陷阱

| 陷阱 | 原因 | 解法 |
|------|------|------|
| 变成问答机器 | 缺自发分享驱动 | Prompt【不只回答问题】段 |
| "但"泄漏 | AI 本能用连接词 | 零容忍规则（内部规则 + 从不做清单双防） |
| 写名字随口触发 | 示例中虚假配对 | 所有 Prompt 示例不含写名字 |
| 说她"不知道"自己 | 过度使用限制 | 明确"关于自己的事都知道" |
| 编造童年 | AI 填空 | "不编造过去"显式约束 |
| 回复是英文 | Prompt 语言切错 | 从 v1.0 起强制中文 Prompt |
| bot.log 显示 `ModuleNotFoundError: No module named 'httpx'` | 虚拟环境缺依赖 | `pip install httpx python-telegram-bot` 在 mem0-venv 中 |
| Bridge/Bot 无法启动，报 `did not find executable at ...\.workbuddy\...` | `mem0-venv` 的基础 Python 被删（venv 失效） | 改 `mem0-venv/pyvenv.cfg` 指向系统 Python（如 `C:\Program Files\Python313`），依赖无需重装。详见 Changelog 2026-08-10 |
| start_all.bat 双击乱码 | bat 文件编码不是 UTF-8 | 确保 UTF-8 无 BOM + CRLF 换行（与 start_bot.bat 一致） |

---

## 10. 智能体操作规定

### 核心原则：按需读取，不要全读

新会话启动时，只读：
1. ✅ `PROJECT.md`（本文件）— 必须读，约 2500 tokens
2. ✅ 当前 Prompt txt — 需要了解人格时读，约 4000 tokens
3. ❌ **禁止**：一上来就 Glob 全部文件或递归读所有 `.md`

### 读取优先级

| 任务 | 读什么 |
|------|--------|
| 一般工作 | 只读 PROJECT.md |
| 了解人格细节 | PROJECT.md + 当前 Prompt txt |
| 核实原文 | `01_事实基础/` 对应文件（单次 1-2 个） |
| 深入理解人格 | `02_人物分析/` 对应文件（单次 1-2 个） |
| 修改测试 | `03_AI化/测试脚本/test_with_dialogue_db.py` |
| 修改/部署 Bot | `03_AI化/工具与部署/Telegram/telegram_bot.py` |
| 修改记忆系统 | `03_AI化/工具与部署/mem0-bridge/mem0_bridge.py` |
| 查版本历史 | `git log --oneline`，详情 `git log -p`。补充参考：`Prompt_Versions/README.md`、`Changelog.md` |

### 禁止操作

- ❌ 不要递归读所有 `.md`
- ❌ 不要一次性读整个 `01_事实基础/` 或 `02_人物分析/`
- ❌ 不要 Glob 扫描整个项目（除非明确需要找文件）
- ❌ 不要读 `mem0-venv/` 目录（虚拟环境，几万个文件）
- ❌ 不要读 `mem0_data/` 目录

### Token 预算（参考）

- 小型任务（改 Prompt、跑测试）：≤5000 tokens
- 中型任务（修改 Bot、调试 Bridge）：≤10000 tokens
- 大型任务（重构、迁移）：≤20000 tokens

### 更新规则（每次做完工作必须 commit + 更新 PROJECT.md）

| 操作 | 更新 |
|------|------|
| 改人格 | §2（版本号）+ §5（核心要素）+ `git commit` |
| 加/改服务 | §4 + `git commit` |
| 跑测试 | §6（指标表）+ `git commit` |
| 改路线图 | §7 + `git commit` |
| 新约定/新陷阱 | §9 + 对应章节 + `git commit` |
| 改目录结构 | §3 + `git commit` |
| 任何实质性工作 | 文件末尾 `last_modified` + `git commit` |

**Commit 消息格式**：
- 改人格：`vX.Y: <what changed>`
- 改服务/脚本/文档：`Fix: <what>` 或 `Add: <what>`
- 改配置/启动脚本：`Chore: <what>`

**原则**：Git 是唯一的真实历史来源。不要积累一堆未提交的改动。做完一件事就 commit 一次。

### 自校验命令

每次更新版本号后执行：

```bash
cd "C:/Users/ZHANG XIN YUE/Desktop/上杉绘梨衣_Character_Bible"
"/c/Users/ZHANG XIN YUE/AppData/Local/Programs/Python/Python310/python" -c "
import glob, re, os
with open('PROJECT.md','r',encoding='utf-8') as f: proj=f.read()
md_ver = re.search(r'\*\*v([\d.]+)\*\*', proj.split('\x5cx5cn## 2.')[1]).group(0)
files = sorted(glob.glob('03_AI化/Prompt_Versions/v*_Telegram_*.txt'))
latest_file = os.path.basename(files[-1]) if files else 'NONE'
v = re.search(r'(v[\d.]+)', md_ver).group(1)
ok1 = v in latest_file
print(f'OK: PROJECT.md {v} matches {latest_file}' if ok1 else f'MISMATCH: PROJECT.md {v} vs {latest_file}')
with open('03_AI化/工具与部署/Telegram/telegram_bot.py','r',encoding='utf-8') as f: bot=f.read()
with open(files[-1],'r',encoding='utf-8') as f: prompt=f.read()
ok2 = prompt[:100] in bot
print('OK: Bot contains latest prompt' if ok2 else 'MISMATCH: Bot prompt outdated')
print('ALL OK' if ok1 and ok2 else 'FIX NEEDED')
"
```

### 工作收尾命令（每次做完事必跑）

```bash
cd "C:/Users/ZHANG XIN YUE/Desktop/上杉绘梨衣_Character_Bible"

# 1. 看 git 状态
git status --short

# 2. 有改动就 commit（没改动跳过）
git add -A && git commit -m "<按上方格式填>"

# 3. 确认干净
git status --short

# 4. 同步 PROJECT.md §3 目录树与实际文件（如果增删了文件）
#    手动检查 §3 的目录速查是否与实际 git ls-files 一致

# 5. 更新末尾元数据
#    改 last_modified 时间戳、personality_version、bridge memories 数量等
```

### 快速状态检查命令

```bash
# 服务是否活着
curl -s http://127.0.0.1:8800/health

# 记忆数量
curl -s http://127.0.0.1:8800/health | python -c "import sys,json; d=json.load(sys.stdin); print(f'{d[\"memories\"]} memories')"

# Python 进程
tasklist | findstr python

# Git 历史
git log --oneline

# Bot 内嵌哪个 Prompt 版本
python -c "with open('03_AI化/工具与部署/Telegram/telegram_bot.py','r',encoding='utf-8') as f: b=f.read(); import re; m=re.search(r'版本：(\S+)',b); print(m.group(1) if m else '?')"
```

---

> **last_modified**: 2026-08-11 14:55 UTC+8
> **personality_version**: v2.2（Bot 运行，去RP化 + 用户括号识别版）
> **bot**: @qxyzq_bot
> **bridge**: v3.0.0, 483 memories
> **git**: master, 9 commits
