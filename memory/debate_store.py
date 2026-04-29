"""
辩论历史存储与检索
基于 ChromaDB 实现向量化记忆
"""
import chromadb
import json
import uuid
from chromadb.utils import embedding_functions

# 使用默认的句子嵌入模型（也可以替换为 openai embedding 等）
embedding_fn = embedding_functions.DefaultEmbeddingFunction()

# 初始化 ChromaDB 客户端（数据持久化在本地 disk）
client = chromadb.PersistentClient(path="./data/chroma_db")

# 获取或创建集合
collection = client.get_or_create_collection(
    name="debate_history",
    embedding_function=embedding_fn,
    metadata={"description": "多模型辩论记录"}
)


def store_debate(debate_data: dict) -> str:
    """
    存储一条完整的辩论记录
    返回记录的 ID
    """
    # 将整个 debate_data 转为文本作为向量化的输入（取 full_record）
    text = debate_data.get("full_record", json.dumps(debate_data, ensure_ascii=False))
    metadata = {
        "domain": debate_data.get("domain"),
        "skip_debate": debate_data.get("skip_debate"),
        "confidence": debate_data["verdict"].get("confidence"),
    }
    doc_id = str(uuid.uuid4())
    collection.add(
        documents=[text],
        metadatas=[metadata],
        ids=[doc_id]
    )
    return doc_id


def search_similar(query: str, top_k: int = 3) -> list:
    """
    根据当前查询文本，检索最相似的历史辩论记录
    返回列表，每个元素包含 id, text, metadata
    """
    results = collection.query(
        query_texts=[query],
        n_results=top_k
    )
    # 结果格式改造为方便使用的列表
    records = []
    if results["ids"] and results["ids"][0]:
        for i in range(len(results["ids"][0])):
            records.append({
                "id": results["ids"][0][i],
                "text": results["documents"][0][i] if results["documents"] else "",
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
            })
    return records