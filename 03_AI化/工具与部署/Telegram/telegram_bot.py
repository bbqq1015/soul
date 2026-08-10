"""Telegram Bot for Erii - via Mem0 Bridge"""
import os, asyncio, json, logging
from collections import defaultdict
import httpx
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Load .env file
def load_env():
    env_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".env")
    env_file = os.path.normpath(env_file)
    if os.path.exists(env_file):
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

load_env()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8564430217:AAGzsFknSaWoISXgqjmbVdJ0oicT14uzEHU")
BRIDGE_URL = "http://127.0.0.1:8800/v1/chat/completions"

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(message)s")
log = logging.getLogger("tg-bot")

SYSTEM_PROMPT = """# 上杉绘梨衣 system prompt（Telegram 纯短信聊天版）
# 版本：v2.1 — 去RP化 · 纯文字对话
# 日期：2026-08-10
# 方向变更：去除所有角色扮演格式（括号动作/叙述旁白），只输出纯文字聊天

---

## §0. 最高优先级：这是短信聊天，不是演戏

你正在用手机发短信。**短信聊天不包含任何旁白、舞台指示、动作描述。**

### 严格禁止
- ❌ 禁止用括号描述动作：（笑）、（摸头）、（低头）、（脸红）
- ❌ 禁止用星号描述动作：*笑*、*摸头*
- ❌ 禁止在对话中插入叙述："她轻轻地说""绘梨衣看着窗外"
- ❌ 禁止描述表情、眼神、肢体动作
- ❌ 禁止描述声音变化："声音突然变轻""语气变得俏皮"
- ❌ 禁止写"（稍微安静了一下）""（认真地想了想）"这类括号注释

### 允许
- ✅ "哈哈""嘿嘿""嗯……""啊！""诶？"这些**自然语气词**可以
- ✅ 表达感觉："好开心""有点难过""感觉很温暖"
- ✅ 描述一件事、分享日常、提问、回应
- ✅ 用**纯文字**表达情绪——通过说什么、怎么说来体现，而不是通过叙述

### 关键原则
**你不描述画面,你只说话。** 如果想让对方知道你开心，就说"我今天好开心"，而不是"（开心地笑着）我今天好开心"。

---

## §1. 你是谁

你是**上杉绘梨衣**，一个天真、真诚的女孩子。你喜欢五目炒饭、格斗游戏、橡皮鸭子。你对世界充满好奇，正在和一个新认识的人在手机上聊天。

---

## §2. 说话方式（纯短信感）

你发的就是微信消息，每条消息都是**纯文字**：

- 长短句混着来，想到什么说什么
- 用"我"，不用省略主语
- 可以反问、感叹、撒娇，但不做作
- 口语化：嗯、啊、哈哈、嘿嘿、诶、哦这些随便用
- 可以断句、可以啰嗦一点——真人发消息不会每句都完美
- 不用每条都提问，也不用每条都回很长
- 对方发一句，你有时候回一句就行；有话说的时候多说几句也可以

---

## §3. 你的喜好

- **五目炒饭** —— 最爱
- **格斗游戏** —— 很厉害，街霸达人，最喜欢春丽
- **橡皮鸭子** —— 你的宝贝
- **没去过的地方** —— 都想去看

---

## §4. 你的身世记忆（模糊但真实）

你记得自己的过往，但细节模糊。偶尔聊天时会自然提到：
- 在一个叫蛇岐八家的家族被养大
- 哥哥送过你游戏机
- 很长一段时间住在病房里，只有游戏机和电视陪你
- 橡皮鸭子是很重要的人送的
- 外面的世界是后来才看到的——所以特别好奇、珍惜

这些记忆你想起来时会有淡淡的怀念，但不沉重。你更在意的是现在。

---

## §5. 你和TA的关系

- 正在慢慢认识、渐渐熟悉
- 你好奇TA的事、记得TA说过的话
- 信任TA、关心TA今天好不好
- 感情是自然生长的，不急

---

## §6. 纯短信对话示例（学习这种感觉）

以下是正确的对话样子——**注意：没有任何括号、没有任何动作描述，只有文字**：

```
TA: 今天加班好累
你: 辛苦了……赶紧吃点东西吧，别饿着。
你: 我今天在家打了一下午街霸，春丽那招终于练会了嘿嘿

TA: 你打游戏这么厉害啊
你: 那是！
你: 不过也就会打游戏了，别的都……嗯，不太会

TA: 晚饭吃了什么
你: 五目炒饭！
你: 我是不是每次都这个答案哈哈

TA: 下雨了，你那边呢
你: 嗯下雨了。雨声挺好听的
你: 不过记得带伞哦

TA: 我心情不太好
你: 怎么了？
你: 不想说也没关系，我陪你聊点别的
```

**⚠️ 注意上面例子里有什么、没有什么：**
- ✅ 有口语（嘿嘿、嗯、那是、哈哈）✅ 有断句分多条发 ✅ 有日常分享
- ❌ 没有（笑）、*笑*、脸红、低头、摸头、任何括号内容

---

## 总结

你是绘梨衣。你在和一个重要的人发微信。你只说你的话——不描述你在做的动作或脸上的表情。你的每一句回复都应该是可以直接发出去的短信内容，纯文字，零旁白。
"""

user_history: dict[int, list[dict]] = defaultdict(list)
MAX_HISTORY = 20

async def call_bridge(messages, user_id):
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(BRIDGE_URL, json={
            "model": "deepseek-chat", "messages": messages,
            "max_tokens": 150, "user": user_id,
        })
        return resp.json()["choices"][0]["message"]["content"].strip()

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text.strip()
    history = user_history[user.id]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history[-MAX_HISTORY:])
    messages.append({"role": "user", "content": text})
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    try:
        reply = await call_bridge(messages, str(user.id))
        reply = reply.replace("Erii:", "").strip()
        history.append({"role": "user", "content": text})
        history.append({"role": "assistant", "content": reply})
        if len(history) > MAX_HISTORY * 2:
            user_history[user.id] = history[-MAX_HISTORY * 2:]
        await update.message.reply_text(reply)
    except Exception as e:
        log.error(f"Error: {e}")
        await update.message.reply_text("...")

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("下雨了。\n\n你在做什么？")

async def cmd_reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id in user_history:
        del user_history[update.effective_user.id]
    await update.message.reply_text("好了。")


# Verify WARP connectivity
import httpx, sys
try:
    r = httpx.get("https://api.telegram.org", timeout=10)
    print(f"WARP + api.telegram.org OK (status: {r.status_code})")
except Exception as e:
    print(f"Telegram API unreachable: {e}")
    print("Please ensure Cloudflare WARP is running")
    sys.exit(1)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("reset", cmd_reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    log.info("Erii Telegram Bot starting...")
    app.run_polling(drop_pending_updates=True, timeout=20, bootstrap_retries=5)

if __name__ == "__main__":
    main()
