# 上杉绘梨衣 AI 角色人格工程

> 把小说《龙族Ⅲ》角色**上杉绘梨衣**做成 AI 伴侣。通过 Telegram 文字消息聊天。话很少。每个字认真选。

## 项目简介

这是一个 AI 角色人格工程，旨在创建一个高度还原原作的**上杉绘梨衣** AI 伴侣。通过 Telegram Bot 实现文字对话，AI 会模仿绘梨衣的语言风格（超短句、无连接词、省略主语）进行回复。

**她是活生生的女孩子——不是 chatbot。**

## 目录结构

```
上杉绘梨衣_Character_Bible/
├── 01_事实基础/          # 原著事实（身份、时间线、世界观、对白数据库）
├── 02_人物分析/          # 人格模型（11维度分析、语言量化、规则、关系网络）
├── 00_原材料/            # 原作文本、章节摘要等原始素材
├── 03_AI化/              # AI 相关文件
│   ├── Prompt_Versions/  # 人格 Prompt 历史版本
│   ├── 测试脚本/         # 自动化测试脚本
│   ├── 工具与部署/       # Bot、Bridge、虚拟环境（部署相关）
│   ├── 归档/             # 已放弃的项目（SillyTavern）
│   └── LoRA_FineTuning/  # 探索项目（LoRA 微调本地部署）
├── 04_迭代记录/          # 变更日志、测试日志
├── PROJECT.md            # 智能体接管指南（必读）
└── README.md             # 本文件（人类可读简介）
```

## 快速启动

### 1. 启动服务

```bash
# 方法一：使用启动脚本（推荐）
运行: 03_AI化/工具与部署/Telegram/start_all.bat

# 方法二：手动启动
# 先启动 Bridge
cd 03_AI化/工具与部署/mem0-bridge
python mem0_bridge.py

# 再启动 Bot（新终端）
cd 03_AI化/工具与部署/Telegram
python telegram_bot.py
```

### 2. 健康检查

```bash
# 检查 Bridge 是否正常运行
curl http://127.0.0.1:8800/health
# 预期输出：{"status":"ok","v":"3.0.0","embed":"BAAI/bge-large-zh-v1.5","memories":N}

# 检查 Bot 是否连接到 Telegram
# 在 Telegram 里给 Bot 发一条消息，看是否收到回复
```

### 3. 停止服务

```bash
taskkill /f /im python.exe
```

## 当前进度

- **人格版本**：v1.2（avg 92.0/100 LLM评估）
- **运行载体**：Telegram Bot `@qxyzq_bot`
- **LLM**：DeepSeek Chat
- **记忆**：Mem0 Bridge v3.0（Qdrant 本地向量数据库）
- **上次测试**：2026-06-28，30 轮，avg 92.0/100（LLM评估）

## 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| **对话生成** | DeepSeek API | 使用 `deepseek-chat` 模型 |
| **向量嵌入** | SiliconFlow API | 使用 `BAAI/bge-large-zh-v1.5` 模型 |
| **向量数据库** | Qdrant | 本地文件存储（`mem0_data/`） |
| **记忆中间层** | Mem0 Bridge | 本地 API 桥接（端口 8800） |
| **Bot 通信** | Telegram Bot API | 通过 `python-telegram-bot` 库 |
| **网络代理** | Cloudflare WARP | 绕过网络封锁访问 Telegram |

## 测试

```bash
# 运行自动化测试（30 轮对话 + 评分）
cd 03_AI化/测试脚本
python test_with_dialogue_db.py v1.2_Telegram_CN_2026-06-28 30

# 运行 LLM 风格评估（对测试结果进行真实 LLM 评分）
python batch_llm_eval.py test_output/db_test_v1.2_YYYY-MM-DD_HHMMSS.json
```

## 项目文档

- **PROJECT.md**：智能体接管指南（必读）。包含项目结构、服务架构、人格管理、测试流程等。
- **04_迭代记录/Changelog.md**：变更日志（按日期记录所有修改）。
- **01_事实基础/CB_08_DialogueDB.md**：绘梨衣对白数据库（86 条原文对白，风格参考）。

## 常见问题

### Q: Bot 回复风格不对？
A: 检查 `PROJECT.md` §5，确认当前 Prompt 版本。如果需要修改，参考 §5 的"改人格流程"。

### Q: Bridge 启动失败？
A: 检查 8800 端口是否被占用。运行 `netstat -ano | findstr 8800` 查看。

### Q: Bot 无法连接 Telegram？
A: 确认 Cloudflare WARP 已连接。运行 `curl https://api.telegram.org` 检查网络。

### Q: 记忆功能不正常？
A: 检查 Bridge 健康状态（`curl http://127.0.0.1:8800/health`），查看 Bot 日志有无 mem0 报错。

## 联系人

- **维护者**：[你的名字]
- **项目位置**：`C:/Users/ZHANG XIN YUE/Desktop/上杉绘梨衣_Character_Bible/`

---

> **最后更新**：2026-06-28
> **人格版本**：v1.2
> **Bot**：@qxyzq_bot