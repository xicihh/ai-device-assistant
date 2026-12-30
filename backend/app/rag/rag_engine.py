import os

import chromadb
import httpx
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("ARK_API_KEY")
BASE_URL = os.getenv("ARK_BASE_URL")
EMBED_MODEL = os.getenv("ARK_EMBEDDING_MODEL")

client = chromadb.PersistentClient(path="./data/chroma_db")
collection = client.get_or_create_collection(name="device_manual")


# 调用embedding接口
async def get_embedding(text: str):
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    payload = {"model": EMBED_MODEL, "input": [{"type": "text", "text": text}]}
    async with httpx.AsyncClient(timeout=30) as client_http:
        resp = await client_http.post(
            f"{BASE_URL}/embeddings/multimodal", headers=headers, json=payload
        )
        # 增加调试
        # print("status_code:", resp.status_code)
        # print("raw response:", resp.text)
        resp.raise_for_status()
        resp_json = resp.json()
        return resp_json["data"]["embedding"]


# 文档切块：500字，重叠50字
def split_text(text, chunk_size=500, overlap=50):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


# 初始化：把手册向量化入库
async def init_rag():
    if collection.count() > 0:
        return  # 已初始化过
    with open("./data/设备手册.md", "r", encoding="utf-8") as f:
        content = f.read()
    chunks = split_text(content)

    ids = [f"chunk_{i}" for i in range(len(chunks))]
    embeddings = []
    for chunk in chunks:
        emb = await get_embedding(chunk)
        embeddings.append(emb)

    collection.add(
        documents=chunks,
        embeddings=embeddings,
        ids=ids,
        metadatas=[{"source": "设备手册.md", "chunk": i} for i in range(len(chunks))],
    )


# 检索Top3
async def retrieve(query: str, top_k=3):
    query_emb = await get_embedding(query)
    results = collection.query(query_embeddings=[query_emb], n_results=top_k)
    return [
        {"content": doc, "source": meta["source"]}
        for doc, meta in zip(results["documents"][0], results["metadatas"][0])
    ]
