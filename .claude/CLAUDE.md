# CLAUDE.md — 上杉绘梨衣 角色人格工程

## 启动指令

**每个新会话开始时，先读 `PROJECT.md`。读完即可工作。**

除非 PROJECT.md 明确指示你阅读某个文件，否则不要读任何 .md 文件。不要 Glob。

## 读取白名单

如果你需要关于以下内容的更多细节，PROJECT.md 会告诉你读什么。没有 PROJECT.md 明确指示，不要读其他 md。

- ✅ `PROJECT.md` → 全局导航。读完即懂。
- ✅ Prompt txt（由 PROJECT.md 指定路径）→ 当前人格完整 Prompt
- ✅ `01_事实基础/CB_08_DialogueDB.md` → 如需核实原文对白
- ❌ 不要 Glob 或递归读 md
- ❌ 不要读 `03_AI化/mem0-venv/` 下的任何文件

## 工作完成后（强制执行）

1. **更新 PROJECT.md 对应章节**（见 PROJECT.md §10 更新规则表）
2. **git commit**（见 PROJECT.md §10 commit 消息格式）
3. **若涉及文件增删 → 同步 PROJECT.md §3 目录树**
4. **跑自校验命令**（PROJECT.md §10 底部）

## 关键路径

| 做什么 | 去哪 |
|--------|------|
| 全局导航 | `PROJECT.md` |
| 看人格 Prompt | `03_AI化/Prompt_Versions/` (最新 v*_Telegram_*.txt) |
| 改 Bot 代码 | `03_AI化/工具与部署/Telegram/telegram_bot.py` |
| 改记忆系统 | `03_AI化/工具与部署/mem0-bridge/mem0_bridge.py` |
| 跑测试 | `03_AI化/测试脚本/test_with_dialogue_db.py` |
| 启动服务 | `03_AI化/start_all.bat` |
| 停止服务 | `03_AI化/stop_all.bat` |
| 查变更历史 | `git log --oneline`（主源）；`04_迭代记录/Changelog.md`（补充） |
| 看原始分析 | `01_事实基础/` 或 `02_人物分析/` (按 PROJECT.md §10 指示) |
| Prompt 版本管理 | `03_AI化/Prompt_Versions/README.md` |
| 同步 Prompt 到 Bot | 用 PROJECT.md §5.5 的命令 |
| 校验 PROJECT.md 一致性 | 用 PROJECT.md §10 的命令 |
