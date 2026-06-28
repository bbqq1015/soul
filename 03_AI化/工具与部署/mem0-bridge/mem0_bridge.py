"""Mem0 Bridge v3.0 - Vector search via SiliconFlow embeddings + DeepSeek chat + Qdrant store"""
import json, uuid, os, logging, asyncio
from datetime import datetime
import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, Distance, VectorParams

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

DS_URL = "https://api.deepseek.com/v1/chat/completions"
DS_KEY = os.getenv("DEEPSEEK_API_KEY", "sk-235b11f63e1e4623aed24cbc9a95800c")
SF_URL = "https://api.siliconflow.cn/v1/embeddings"
SF_KEY = os.getenv("SILICONFLOW_API_KEY", "sk-dlsvjdrieqnrqtzmhhjrehjffbycjhwsyzfirqazavwyusjo")
EMBED_MODEL = "BAAI/bge-large-zh-v1.5"
COLL = "memories_v3"
VEC_DIM = 1024

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mem0_data")
os.makedirs(DATA_DIR, exist_ok=True)

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(message)s")
log = logging.getLogger("mb3")

client = QdrantClient(path=DATA_DIR)
colls = [c.name for c in client.get_collections().collections]
if COLL not in colls:
    client.create_collection(collection_name=COLL, vectors_config=VectorParams(size=VEC_DIM, distance=Distance.COSINE))
    log.info("Created %s (%dd)", COLL, VEC_DIM)

app = FastAPI(title="Mem0 Bridge v3", version="3.0.0")
emb_cache = {}

async def embed(texts):
    uncached = [(i, t) for i, t in enumerate(texts) if t not in emb_cache]
    if uncached:
        idxs, batch = zip(*uncached)
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(SF_URL,
                headers={"Authorization": f"Bearer {SF_KEY}", "Content-Type": "application/json"},
                json={"model": EMBED_MODEL, "input": list(batch), "encoding_format": "float"})
            data = r.json()
            for j, idx in enumerate(idxs):
                emb_cache[texts[idx]] = data["data"][j]["embedding"]
    return [emb_cache[t] for t in texts]

EXTRACT_SYS = "你是一个记忆提取器。从对话中提取需要长期记住的关键信息。只提取：用户偏好/喜好、用户个人信息、约定承诺、重要共同经历、触动的话。不要提取：日常寒暄、天气时间等临时信息、重复信息。输出每行一条记忆，用中文。没有值得记住的输出 NONE。"

async def extract_memories(text):
    try:
        user_msg = {"role": "user", "content": "从以下对话提取记忆：\n" + text}
        sys_msg = {"role": "system", "content": EXTRACT_SYS}
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(DS_URL,
                headers={"Authorization": f"Bearer {DS_KEY}", "Content-Type": "application/json"},
                json={"model": "deepseek-chat", "messages": [sys_msg, user_msg], "temperature": 0.1, "max_tokens": 300})
            data = r.json()
            content = data["choices"][0]["message"]["content"].strip()
            if content == "NONE" or not content:
                return []
            return [m.strip() for m in content.split("\n") if m.strip() and m.strip() != "NONE"]
    except Exception as e:
        log.error("Extract: %s", e)
        return []

async def store_memories(mems, uid):
    if not mems:
        return
    vecs = await embed(mems)
    pts = []
    for i in range(len(mems)):
        pts.append(PointStruct(
            id=str(uuid.uuid4()), vector=vecs[i],
            payload={"memory": mems[i], "user_id": uid, "ts": datetime.now().isoformat()}))
    client.upsert(collection_name=COLL, points=pts)
    log.info("Stored %d memories", len(pts))

async def search_memories(query, uid, limit=5):
    vecs = await embed([query])
    res = client.query_points(collection_name=COLL, query=vecs[0], limit=limit)
    mems = []
    for pt in res.points:
        m = pt.payload.get("memory", "")
        if m not in mems:
            mems.append(m)
    if mems:
        log.info("Found %d memories (top score: %.3f)", len(mems), res.points[0].score)
    return mems

def inject(messages, memories):
    if not memories:
        return messages
    txt = "\n".join(["- " + m for m in memories])
    block = "\n\n[已知信息 — 关于对话对象]\n" + txt
    msgs = [dict(m) for m in messages]
    for m in msgs:
        if m["role"] == "system":
            m["content"] += block
            return msgs
    msgs.insert(0, {"role": "system", "content": "[已知信息]" + block})
    return msgs

@app.post("/v1/chat/completions")
async def chat(request: Request):
    try:
        body = await request.json()
        msgs = body.get("messages", [])
        stream = body.get("stream", False)
        uid = body.get("user", "default")
        user_msg = ""
        for m in reversed(msgs):
            if m["role"] == "user":
                user_msg = m.get("content", "")
                break
        mems = await search_memories(user_msg, uid)
        injected = dict(body)
        injected["messages"] = inject(msgs, mems)
        if stream:
            return StreamingResponse(stream_gen(injected), media_type="text/event-stream")
        else:
            async with httpx.AsyncClient(timeout=120) as c:
                r = await c.post(DS_URL,
                    headers={"Authorization": f"Bearer {DS_KEY}", "Content-Type": "application/json"},
                    json=injected)
                data = r.json()
            conv_lines = []
            for m in msgs[-6:]:
                role = m.get('role', '')
                content = m.get('content', '')
                if role == 'user':
                    conv_lines.append(f'用户: {content}')
                elif role == 'assistant':
                    conv_lines.append(f'绘梨衣: {content}')
                elif role == 'system':
                    conv_lines.append(f'(系统): {content}')
            conv = '\n'.join(conv_lines)
            asyncio.create_task(extract_and_store(conv, uid))
            return JSONResponse(content=data)
    except Exception as e:
        log.error("Chat error: %s", e)
        raise HTTPException(500, detail=str(e))

async def stream_gen(body):
    async with httpx.AsyncClient(timeout=120) as c:
        async with c.stream("POST", DS_URL,
            headers={"Authorization": f"Bearer {DS_KEY}", "Content-Type": "application/json"},
            json=body) as r:
            async for chunk in r.aiter_bytes():
                yield chunk

async def extract_and_store(conv, uid):
    try:
        mems = await extract_memories(conv)
        if mems:
            await store_memories(mems, uid)
            log.info("Stored %d new memories", len(mems))
    except Exception as e:
        log.error("BG fail: %s", e)

@app.get("/v1/models")
async def models():
    return {"object": "list", "data": [{"id": "deepseek-chat", "object": "model"}]}

@app.get("/health")
async def health():
    n = client.count(collection_name=COLL).count
    return {"status": "ok", "v": "3.0.0", "embed": EMBED_MODEL, "memories": n}

if __name__ == "__main__":
    import uvicorn
    log.info("Mem0 Bridge v3.0 | Embed: %s (%dd) via SF | Chat: deepseek-chat via DS | Store: Qdrant", EMBED_MODEL, VEC_DIM)
    uvicorn.run(app, host="127.0.0.1", port=8800)
