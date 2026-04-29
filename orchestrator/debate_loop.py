"""
辩论主循环
"""
import yaml
import asyncio
from orchestrator.router import assign_agents
from orchestrator.evidence_judge import judge

# 加载辩论规则
with open("config/debate_rules.yaml", "r", encoding="utf-8") as f:
    DEBATE_RULES = yaml.safe_load(f)["debate"]


def run_debate(domain: str, query: str, context: str = "") -> dict:
    """
    同步入口（内部使用 asyncio 运行）
    返回：原始辩论数据 + 最终报告所需字段
    """
    return asyncio.run(_async_run_debate(domain, query, context))


async def _async_run_debate(domain: str, query: str, context: str) -> dict:
    # 1. 分配 Agent
    agents = assign_agents(domain)
    # 2. 阶段一：独立推理
    responses = await asyncio.gather(
        *[asyncio.to_thread(agent.run, query, context) for agent in agents]
    )

    # 3. 计算分歧度与置信度（简单版：对比响应文本的公共词比例或基于置信度）
    confidences = [r["confidence"] for r in responses]
    # 这里简化语义分歧：如果所有置信度 > skip_conditions.min_confidence，跳过
    skip_debate = (
        all(c >= DEBATE_RULES["skip_conditions"]["min_confidence"] for c in confidences)
    )

    debate_history = []
    critiques = []
    if not skip_debate:
        # 阶段二：多轮辩论
        for turn in range(DEBATE_RULES["max_turns"]):
            # 每一轮：将上一轮的响应广播给所有 Agent（除自己外），收集批判
            # 生成辩论上下文：汇总所有响应摘要
            debate_context = _build_debate_context(responses, critiques)
            # 每个 agent 根据对手的观点重新生成观点（简化：让每个 agent 用新 context 重新运行）
            new_responses = await asyncio.gather(
                *[asyncio.to_thread(agent.run, query, debate_context) for agent in agents]
            )
            # 收集本轮新增的批判（这里简化为直接将新响应当作改进后的版本）
            critiques = [r["response"] for r in new_responses]
            debate_history.append({"turn": turn + 1, "responses": new_responses, "critiques": critiques})
            responses = new_responses
            # 再次判断分歧 (基于置信度简化)
            if all(r["confidence"] >= DEBATE_RULES["skip_conditions"]["min_confidence"] for r in responses):
                break

    # 4. 构建完整辩论记录
    full_record = _format_debate_record(responses, debate_history, skip_debate)

    # 5. 裁判评分
    verdict = judge(full_record)

    return {
        "domain": domain,
        "query": query,
        "skip_debate": skip_debate,
        "agent_responses": responses,
        "debate_history": debate_history,
        "verdict": verdict,
        "full_record": full_record,
    }


def _build_debate_context(responses: list, critiques: list) -> str:
    """构建辩论上下文（简化版：将其他 Agent 的观点列出）"""
    lines = ["以下是其他专家的观点，请逐条质疑或补充："]
    for i, resp in enumerate(responses):
        prefix = f"专家 {i + 1} ({resp['role']}):"
        lines.append(f"{prefix}\n{resp['response'][:500]}...\n")
    if critiques:
        lines.append("已有的批判意见：")
        for c in critiques:
            lines.append("- " + c[:200])
    return "\n".join(lines)


def _format_debate_record(responses: list, debate_history: list, skip_debate: bool) -> str:
    """将辩论记录格式化为裁判使用的文本"""
    parts = ["=== 辩论记录 ==="]
    parts.append(f"辩论回合数: {len(debate_history)}")
    for entry in debate_history:
        parts.append(f"\n--- 第 {entry['turn']} 轮 ---")
        for resp in entry["responses"]:
            parts.append(f"\n{resp['role']} ({resp['model']}):\n{resp['response']}\n")
        if entry.get("critiques"):
            parts.append("批判意见:")
            for c in entry["critiques"]:
                parts.append(f"- {c[:300]}")
    # 最后附上最终响应
    parts.append("\n=== 最终响应 ===")
    for resp in responses:
        parts.append(f"{resp['role']}: {resp['response']}")
    return "\n".join(parts)