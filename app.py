"""
多模型辩论系统 - FastAPI 入口
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
import uvicorn
import os

# 加载 .env 环境变量
load_dotenv()

# 验证必需的环境变量（至少有一个可用的 API Key）
if not (os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY") or os.getenv("GOOGLE_API_KEY")):
    print("⚠️ 警告: 未检测到任何 API Key，请检查 .env 文件")

from orchestrator.debate_loop import run_debate
from output.report_builder import build_report
from memory.debate_store import store_debate, search_similar
from memory.distillation import distill_rules, load_rules

app = FastAPI(title="Multi-Agent Debate System", version="1.0.0")


class DebateRequest(BaseModel):
    domain: str          # legal_contract / financial_audit / code_review / general
    query: str           # 待辩论的任务描述
    context: str = ""    # 可选附加上下文
    output_format: str = "markdown"  # json 或 markdown


class DebateResponse(BaseModel):
    report: str
    metadata: dict


@app.get("/")
def root():
    return {"message": "多模型辩论系统已启动，请使用 POST /debate 提交任务"}


@app.post("/debate", response_model=DebateResponse)
def debate_endpoint(req: DebateRequest):
    """
    核心辩论接口：
    1. 运行多 Agent 辩论
    2. 存储历史记录
    3. 返回结构化报告
    """
    try:
        # 执行辩论
        debate_result = run_debate(
            domain=req.domain,
            query=req.query,
            context=req.context
        )

        # 存储到记忆库
        store_debate(debate_result)

        # 生成报告
        report = build_report(debate_result, output_format=req.output_format)

        # 蒸馏规则（当积累到一定数量时可定期调用，这里每次新请求触发以演示）
        # 生产环境中可改为定时任务
        if len(debate_result.get("debate_history", [])) > 1:
            distill_rules()

        return DebateResponse(
            report=report,
            metadata={
                "domain": debate_result["domain"],
                "skip_debate": debate_result["skip_debate"],
                "rounds": len(debate_result.get("debate_history", [])),
                "final_confidence": debate_result["verdict"].get("ewsc_score"),
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"辩论执行失败: {str(e)}")


@app.get("/memory/search")
def memory_search(q: str, top_k: int = 3):
    """检索相似历史辩论"""
    results = search_similar(q, top_k)
    return {"results": results}


@app.get("/rules")
def get_rules():
    """获取已蒸馏的确定性规则"""
    rules = load_rules()
    return {"rules": rules}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)