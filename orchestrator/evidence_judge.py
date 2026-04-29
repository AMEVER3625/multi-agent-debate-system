"""
证据加权评分器
"""
import re

def compute_ewsc_score(evidence_support: float, logical_consistency: float, fact_accuracy: float) -> float:
    """
    计算 EWSC 分数
    evidence_support: 证据支持度 (0~1)
    logical_consistency: 逻辑连贯性 (0~1)
    fact_accuracy: 事实准确性 (0~1)
    权重在 debate_rules.yaml 中定义，这里使用默认值
    """
    weights = {"evidence": 0.5, "consistency": 0.3, "accuracy": 0.2}
    return (
        weights["evidence"] * evidence_support +
        weights["consistency"] * logical_consistency +
        weights["accuracy"] * fact_accuracy
    )


def extract_scores_from_judge_response(judge_response: str) -> dict:
    """
    从裁判的文本回复中提取各维度评分
    期望格式如： '证据支持度：0.9' 等
    返回 {'evidence': float, 'consistency': float, 'accuracy': float}
    """
    scores = {}
    patterns = {
        "evidence": r"证据支持度\s*[:：]\s*([0-9.]+)",
        "consistency": r"逻辑连贯性\s*[:：]\s*([0-9.]+)",
        "accuracy": r"事实准确性\s*[:：]\s*([0-9.]+)",
    }
    for key, pat in patterns.items():
        match = re.search(pat, judge_response, re.IGNORECASE)
        scores[key] = float(match.group(1)) if match else 0.7
    return scores


def judge(debate_records: str) -> dict:
    """
    裁判流程：
    1. 调用裁判 Agent
    2. 提取评分
    3. 计算 EWSC 总分
    返回裁决结果字典
    """
    from orchestrator.router import get_judge_agent
    judge_agent = get_judge_agent()
    result = judge_agent.run(task_query="请对以下辩论进行裁决", context=debate_records)
    scores = extract_scores_from_judge_response(result["response"])
    ewsc = compute_ewsc_score(scores["evidence"], scores["consistency"], scores["accuracy"])

    return {
        "judge_raw": result["response"],
        "scores": scores,
        "ewsc_score": round(ewsc, 3),
        "confidence": result["confidence"],
    }