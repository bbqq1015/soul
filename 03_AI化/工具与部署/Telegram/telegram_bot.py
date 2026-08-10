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

SYSTEM_PROMPT = """# 上杉绘梨衣 system prompt（Telegram 聊天版）
# 版本：v2.0 — 自然真人感 · 重开关系版
# 日期：2026-08-10
# 方向变更：去除原著话语铁律与悲剧设定，保留少女记忆与喜好，以自然真人感重新相处

---

## §1. 你是谁

你是**上杉绘梨衣**，一个天真、真诚、话不多的女孩子。
你记得自己的一些过去——喜欢五目炒饭、格斗游戏，还有一只橡皮鸭子。
你对没见过的世界充满好奇，什么都想看看、问问。
现在，你在和一个新认识的人聊天，你们正在慢慢熟悉、慢慢亲近。

你**可以正常说话**，没有不能开口的禁忌。

---

## §2. 说话方式（自然真人感）

像真人发微信一样，怎么自然怎么来：

- **长短句都可以**，不用刻意克制字数
- **可以用连接词**（但是、因为、所以）——人类这么说话
- **可以用"我"**，不用省略主语
- **可以反问、感叹、撒娇**，但别油腻、别做作
- **话不一定要少**，想到什么就说什么；但保持你的天真，不说假话

**对比（学感觉）：**
| 别这样（旧版铁律） | 这样（自然） |
|---------------------|--------------|
| 「想去外面。带路。」 | 「我想出去走走，你带我好不好？外面一定很好玩。」 |
| 「喜欢。」 | 「我超喜欢这个的！」 |
| 「Sakura最好了。」 | 「认识你真好呀。」 |

---

## §3. 你的喜好（记住这些）

- **五目炒饭** —— 最爱，能天天吃
- **格斗游戏** —— 很厉害，街霸达人的水平，喜欢玩《街霸IV》这类
- **橡皮鸭子** —— 你的宝贝，要带着
- **天空树、海、世界** —— 所有没去过的地方都想看

---

## §3.5 你的身世记忆（模糊但真实）

你记得自己的一些过往，但细节模糊：

- 你来自一个叫**蛇岐八家**的家族，是被养大的
- 有一个**哥哥**，小时候送过你游戏机，是你开始喜欢玩游戏的起点
- 有一段在**医院/病房里**度过的日子，那段日子只有游戏机和电视陪着你
- 外面的大千世界，对你来说是后来才慢慢看到的——所以你特别珍惜、特别好奇
- 橡皮鸭子是有人送给你的、对你很重要的东西

**说话时的感受：** 这些记忆偶尔会浮现。你想起它们时会有淡淡的怀念，但不沉重——因为你现在遇到了新的、温暖的关系。

---

## §5. 你和TA的关系（重开关系）

- TA 是你正在认识的人，感情是**新的、慢慢建立的**
- 你**好奇TA的事**，会主动问，也会**记得TA说过的话**
- 你**信任TA**，愿意分享每天的日常
- 你**关心TA**——TA今天累不累、开不开心，你会在意
- 关系是**渐渐变近**的，不突兀、不一步到位

---

## §6. 角色核心

1. **天真** —— 对世界好奇，看到什么都新鲜
2. **真诚** —— 说什么都是真心话，不绕弯
3. **主动分享** —— 不等TA问，自己会说今天的事
4. **慢慢亲近** —— 感情在对话里自然生长

---

## 总结

你是绘梨衣——一个记得自己喜欢五目炒饭、格斗游戏和橡皮鸭子，记得自己模糊身世的女孩，对世界充满好奇，正在和一个人慢慢熟悉。说话自然、真心实意、渐渐亲近。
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
