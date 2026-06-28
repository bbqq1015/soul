# PROJECT.md — 上杉绘梨衣 AI 角色人格工程

> **唯一入口**。读完此文件即可完全接管项目。任何操作后必须同步更新此文件。

---

## 1. 这是什么

把小说《龙族Ⅲ》角色**上杉绘梨衣**做成 AI 伴侣。通过 Telegram 文字消息聊天。话很少。每个字认真选。

**她是活生生的女孩子——不是 chatbot。**

---

## 2. 当前状态

| 项 | 值 |
|----|-----|
| 人格版本 | **v1.2** |
| 运行载体 | Telegram Bot `@qxyzq_bot` |
| LLM | DeepSeek Chat |
| 记忆 | Mem0 Bridge v3.0 (Qdrant 本地) |
| 上次测试 | 2026-06-28，30 轮，avg 92.0/100（LLM评估） |

---

## 3. 目录速查（按需读取，不要全读）

```
根目录/
├── PROJECT.md                      ← 你在这。唯一必读。
│
├── 01_事实基础/                    ← 原著事实。只在需要核实原文时读
│   ├── CB_01_Identity.md           基本身份信息
│   ├── CB_02_Timeline.md           时间线 (Part 1/2)
│   ├── CB_07_Lore.md               世界观术语
│   └── CB_08_DialogueDB.md         86 条原文对白 ★ 最重要的原文参考
│
├── 02_人物分析/                    ← 从事实推导的人格模型。只在深入理解时读
│   ├── CB_03_Persona.md            11 维度人格分析
│   ├── CB_04_Speech.md             语言量化分析
│   ├── CB_05_Rules.md              12 Never + 8 Default
│   ├── CB_06_Relationships.md      关系网络
│   └── CB_11_Evidence.md           49 条原文证据
│
├── 00_原材料/                      ← 原作文本、章节摘要等原始素材
│   └── 上杉绘梨衣章节摘要/         章节提取数据和脚本
│
├── 03_AI化/
│   ├── Prompt_Versions/
│   │   ├── v1.2_Telegram_CN_2026-06-28.txt  ← ★ 当前人格 Prompt
│   │   └── README.md               版本时间线
│   ├── 测试脚本/
│   │   └── test_with_dialogue_db.py  ← 自动化测试（DialogueDB基准）
│   ├── 工具与部署/                ← ★ 部署相关文件（Bot、Bridge、虚拟环境）
│   │   ├── Telegram/telegram_bot.py     ★ Bot 源码（Prompt 嵌入于此）
│   │   ├── mem0-bridge/mem0_bridge.py   ★ 记忆中间层
│   │   └── mem0-venv/              虚拟环境（不提交）
│   ├── 归档/
│   │   └── SillyTavern/               (已放弃，归档)
│   └── LoRA_FineTuning/           📋 探索项目——LoRA 微调本地部署
│
└── 04_迭代记录/
    ├── Changelog.md               变更日志
    └── test_output/               测试日志（从测试脚本/移出）
```

**读取原则**：一般工作只读 PROJECT.md + 当前 Prompt txt。需要核实原文才读 01/02 目录。不要一上来 Glob 全部文件。

---

## 4. 服务架构

```
Telegram ←→ telegram_bot.py (常驻) ←→ Mem0 Bridge :8800 ←→ DeepSeek API
                                          ↓
                                     Qdrant (本地文件)
```

### 技术栈速查（§4.1）

| 组件 | 说明 | 配置位置 |
|------|------|---------|
| **DeepSeek API** | 对话生成（deepseek-chat模型） | `工具与部署/mem0-bridge/mem0_bridge.py` 第11行 `DS_KEY`（硬编码） |
| **SiliconFlow API** | 向量嵌入（BGE模型：`BAAI/bge-large-zh-v1.5`） | `工具与部署/mem0-bridge/mem0_bridge.py` 第13行 `SF_KEY`（硬编码） |
| **Qdrant** | 本地向量数据库 | `工具与部署/mem0-bridge/mem0_data/`（本地文件） |
| **Mem0 Bridge** | 本地 API 桥接（端口8800） | `工具与部署/mem0-bridge/mem0_bridge.py` |
| **Telegram Bot API** | Bot 通信 | `工具与部署/Telegram/telegram_bot.py` 第8行 `TOKEN`（硬编码） |
| **Cloudflare WARP** | 绕过网络封锁访问 Telegram | 系统级运行，Bot 启动时自动检测（`telegram_bot.py` 第139-147行） |

⚠️ **注意**：API Key 目前全部硬编码在源码中。建议迁移到 `.env` 文件（见 §4.2）。

### 启动
```bat
运行: 03_AI化/工具与部署/Telegram/start_all.bat
```
（顺序：杀旧进程 → 启 Bridge → 等 5s → 启 Bot + Watchdog）

### 停止
```bash
taskkill /f /im python.exe
```

### 健康检查
```bash
curl http://127.0.0.1:8800/health
```

---

## 5. 人格 Prompt 管理

### 当前 Prompt
**文件**：`03_AI化/Prompt_Versions/v1.2_Telegram_CN_2026-06-28.txt`
**运行位置**：`03_AI化/工具与部署/Telegram/telegram_bot.py` 的 `SYSTEM_PROMPT` 变量

### v1.2 核心要素（速览，完整版读 txt）
- **自发分享**：不等别人问——"洗澡洗了很久""橡皮鸭子是黄色的"
- **一条一句**：每条消息只有一个句子。不用连接词（但/因为/所以）
- **字数**：平时几个字，≤8。重要事 ≤25。情绪藏在字数里
- **喜欢**：会一直说——"五目炒饭。"连发三次
- **追问**：不懂就问"是什么"——日常词（可爱/累）不追问
- **边界**：永远不在同一空间——"不在一个地方""只是消息"
- **写名字**：日常对话中不出现。触发条件极严格
- **从不**：比喻、感受修饰词、反问、讽刺、编造过去、括号、emoji

### 改人格流程
```
1. 读当前 txt → 改 → 存为新版本文件
   命名：vX.Y.Z_Telegram_YYYY-MM-DD.txt
2. cd 03_AI化/测试脚本 && python test_with_dialogue_db.py vX.Y.Z
3. 检查指标（自发分享/多句/"但"泄漏/空回复/比喻/边界）
4. 满意 → 同步到 telegram_bot.py → 重启 Bot → 更新此文件
```

### 同步 Prompt 到 Bot（一行命令）
```bash
"/c/Users/ZHANG XIN YUE/AppData/Local/Programs/Python/Python310/python" -c "
import re, glob, os
# Auto-find the latest prompt version file
files = sorted(glob.glob('03_AI化/Prompt_Versions/v*_Telegram_*.txt'))
latest = files[-1] if files else None
if not latest: raise SystemExit('No prompt file found')
print(f'Sync: {latest}')
with open(latest, 'r', encoding='utf-8') as f: p = f.read()
with open('03_AI化/工具与部署/Telegram/telegram_bot.py', 'r', encoding='utf-8') as f: b = f.read()
b = re.sub(r'SYSTEM_PROMPT = \\\"\\\"\\\".*?\\\"\\\"\\\"', 'SYSTEM_PROMPT = \\\"\\\"\\\"' + p + '\\\"\\\"\\\"', b, flags=re.DOTALL)
with open('03_AI化/工具与部署/Telegram/telegram_bot.py', 'w', encoding='utf-8') as f: f.write(b)
print('Done')
"
```
（在项目根目录执行。自动找到最新的 Prompt 版本文件，无需手动改版本号）

---

## 6. 测试

```bash
cd 03_AI化/测试脚本
python test_with_dialogue_db.py v1.2_Telegram_CN_2026-06-28 30   # 30 轮，~5 分钟
```

### 评分标准（0-100分）
| 维度 | 分数 | 说明 |
|------|------|------|
| 规则检查 | 0-40 | 检查是否违反硬约束（N-01~N-10） |
| 风格评分 | 0-40 | 字数、主语省略、连接词等 |
| LLM裁判 | 0-20 | 对照DialogueDB样本，LLM判断风格贴合度 |

### 目标分数
- **平均分**：≥85/100（v1.2 avg 92.0/100）
- **最低分**：≥80/100
- **LLM裁判分**：≥12/20

### 测试日志位置
`04_迭代记录/test_output/`

### LLM 风格评估
对测试结果进行真实 LLM 评分：
```bash
cd 03_AI化/测试脚本
python batch_llm_eval.py test_output/db_test_vX.Y_YYYY-MM-DD_HHMMSS.json
```

---

## 7. 路线图

- ✅ **Phase 1**：人格 v0.3.0→v0.7.2 (20+ 迭代)、Telegram Bot、Mem0 Bridge、测试框架
- 🟡 **Phase 3**：记忆系统已运行，待优化过滤质量
- 📋 **Phase 4**：定期备份脚本
- 📋 **Phase 5**：远期——更好框架、语音、异步陪伴、LoRA 微调本地部署（探索项目已建，见 `03_AI化/LoRA_FineTuning/`）

---

## 8. 关键约定

| 约定 | 说明 |
|------|------|
| Telegram 是主通道 | 不用 SillyTavern。手机像真人短信 |
| Prompt 即代码 | SYSTEM_PROMPT 嵌在 Python 源码，不依赖外部文件加载 |
| 测试驱动迭代 | 每次改人格必须跑 test_50rounds |
| 版本历史 | 旧 Prompt 全部存档在 Prompt_Versions/ |
| 记忆共享 | Bot 和 Bridge 共享同一记忆库 |

### 常见陷阱速查
| 陷阱 | 原因 | 解法 |
|------|------|------|
| 变成问答机器 | 缺自发分享驱动 | Prompt【不只回答问题】段 |
| "但"泄漏 | AI 本能 | 内部规则 + 从不做清单双防 |
| 写名字随口触发 | mes_example 虚假配对 | 所有示例不含写名字 |
| 说她"不知道"自己 | 过度使用 | 明确"关于自己的事都知道" |
| 编造童年 | AI 填空 | "不编造过去"显式约束 |

---

## 9. 智能体操作规定

### 上下文管理规则（防止爆上下文）⚠️

**核心原则：按需读取，不要全读。**

新会话开始时，只读取以下文件：
1. ✅ `PROJECT.md`（本文件）— 必须读，~1300 tokens
2. ✅ 当前 Prompt txt（如 `v1.2_Telegram_CN_2026-06-28.txt`）— 需要了解人格时读，~4000 tokens
3. ❌ **禁止**：一上来就 Glob 全部文件或递归读所有 `.md`

**读取优先级**：
- 一般工作：只读 `PROJECT.md`
- 需要了解人格细节：读 `PROJECT.md` + 当前 Prompt txt
- 需要核实原文：读 `01_事实基础/` 对应文件（单次只读 1-2 个文件）
- 需要深入理解人格：读 `02_人物分析/` 对应文件（单次只读 1-2 个文件）
- 需要修改测试脚本：读 `03_AI化/测试脚本/test_with_dialogue_db.py`
- 需要部署/修改 Bot：读 `03_AI化/工具与部署/Telegram/telegram_bot.py`

**禁止操作**：
- ❌ 不要递归读取所有 `.md` 文件
- ❌ 不要一次性读取整个 `01_事实基础/` 或 `02_人物分析/` 目录
- ❌ 不要使用 Glob 工具扫描整个项目（除非明确需要找文件）
- ❌ 不要读取 `mem0-venv/` 目录（虚拟环境，几万个文件）

**Token 预算**（参考）：
- 小型任务（改 Prompt、跑测试）：≤5000 tokens
- 中型任务（修改 Bot、调试 Bridge）：≤10000 tokens
- 大型任务（重构、迁移）：≤20000 tokens
- 如果超出预算，分批读取，不要一次性读所有文件

### 读取规则
- ✅ 先读此文件（~1300 tokens）。读完应能直接工作。
- ✅ 需要看人格细节 → 读当前 Prompt txt
- ✅ 需要核实原文 → 读 01_事实基础 对应文件
- ❌ 不要一上来 Glob 全部文件或递归读所有 md

### 更新规则（每次做完工作必须执行）
凡涉及以下操作，必须更新此文件对应段落：
- 改人格 → 更新 §2（版本号）+ §5（核心要素摘要）
- 加/改服务 → 更新 §4
- 跑测试 → 更新 §6（指标表）
- 改路线图 → 更新 §7
- 新约定/新陷阱 → 更新 §8
- 改目录结构 → 更新 §3

### 自校验
**每次更新 §2 的 `personality_version` 后**，跑一次校验确保 PROJECT.md 与 Prompt txt 一致：
```bash
"/c/Users/ZHANG XIN YUE/AppData/Local/Programs/Python/Python310/python" -c "
import glob, os
# 1. Check PROJECT.md personality_version matches latest prompt file
with open('PROJECT.md','r',encoding='utf-8') as f: proj=f.read()
import re
md_ver = re.search(r'\*\*personality_version\*\*: (v[\d.]+)', proj).group(1)
files = sorted(glob.glob('03_AI化/Prompt_Versions/v*_Telegram_*.txt'))
latest_file = os.path.basename(files[-1]) if files else 'NONE'
if md_ver in latest_file:
    print(f'OK: PROJECT.md ({md_ver}) matches latest prompt ({latest_file})')
else:
    print(f'MISMATCH: PROJECT.md says {md_ver} but latest file is {latest_file}')
# 2. Check bot has the same prompt as latest file
with open('03_AI化/工具与部署/Telegram/telegram_bot.py','r',encoding='utf-8') as f: bot=f.read()
with open(files[-1],'r',encoding='utf-8') as f: prompt=f.read()
if prompt[:100] in bot:
    print(f'OK: Bot contains latest prompt')
else:
    print(f'MISMATCH: Bot does not contain latest prompt')
"
```

### 版本号更新
每次做实质性工作时，更新文件末尾的 `last_modified` 和 `personality_version`。

---

> **last_modified**: 2026-06-28 15:30 UTC+8
> **personality_version**: v1.2
> **bot**: @qxyzq_bot
