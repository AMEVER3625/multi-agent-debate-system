"""
MCP 工具封装
提供 Agent 在辩论中可调用的外部工具
当前以搜索 API 和本地知识库为示例，可按需扩展
"""
import os
import json
import requests


class ToolRegistry:
    """工具注册表，Agent 通过工具名调用"""

    def __init__(self):
        self.tools = {}

    def register(self, name: str, func):
        self.tools[name] = func

    def call(self, name: str, **kwargs) -> str:
        if name not in self.tools:
            return f"[错误] 工具 '{name}' 未注册"
        try:
            result = self.tools[name](**kwargs)
            return json.dumps(result, ensure_ascii=False) if isinstance(result, dict) else str(result)
        except Exception as e:
            return f"[工具调用失败] {name}: {str(e)}"


# ============== 内置工具函数 ==============

def web_search(query: str, max_results: int = 3) -> dict:
    """
    网页搜索（示例：使用 SerpAPI 或 Tavily）
    需要设置环境变量 SEARCH_API_KEY
    """
    api_key = os.getenv("SEARCH_API_KEY", "")
    if not api_key:
        return {"error": "未配置 SEARCH_API_KEY，无法执行搜索"}

    # 示例：调用 Tavily Search API
    try:
        response = requests.post(
            "https://api.tavily.com/search",
            json={"api_key": api_key, "query": query, "max_results": max_results},
            timeout=10
        )
        data = response.json()
        results = data.get("results", [])
        return {
            "query": query,
            "results": [
                {"title": r.get("title"), "url": r.get("url"), "content": r.get("content", "")[:300]}
                for r in results[:max_results]
            ]
        }
    except Exception as e:
        return {"error": str(e)}


def local_knowledge_query(query: str, collection_name: str = "enterprise_docs") -> list:
    """
    查询本地知识库（基于 ChromaDB 的另一个集合）
    需要预先将企业文档向量化存储
    """
    try:
        import chromadb
        from chromadb.utils import embedding_functions

        client = chromadb.PersistentClient(path="./data/chroma_db")
        ef = embedding_functions.DefaultEmbeddingFunction()
        col = client.get_or_create_collection(name=collection_name, embedding_function=ef)
        results = col.query(query_texts=[query], n_results=3)
        if results["documents"] and results["documents"][0]:
            return results["documents"][0]
        return ["未找到相关知识条目"]
    except Exception as e:
        return [f"知识库查询失败: {str(e)}"]


# ============== 初始化全局工具注册表 ==============

tool_registry = ToolRegistry()
tool_registry.register("web_search", web_search)
tool_registry.register("knowledge_base", local_knowledge_query)