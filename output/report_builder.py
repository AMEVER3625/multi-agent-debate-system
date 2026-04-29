"""
报告生成器
将辩论原始数据转换为结构化审计报告
"""
import json
from datetime import datetime


def build_report(debate_result: dict, output_format: str = "json") -> str:
    """
    根据辩论结果构建报告
    output_format: "json" 或 "markdown"
    """
    if output_format == "markdown":
        return _build_markdown_report(debate_result)
    return _build_json_report(debate_result)


def _build_json_report(debate_result: dict) -> str:
    """构建 JSON 格式报告"""
    report = {
        "report_metadata": {
            "generated_at": datetime.now().isoformat(),
            "domain": debate_result.get("domain"),
            "skip_debate": debate_result.get("skip_debate"),
            "debate_rounds": len(debate_result.get("debate_history", [])),
        },
        "query": debate_result.get("query"),
        "agent_responses": [],
        "verdict": debate_result.get("verdict", {}),
    }

    # 格式化每个 Agent 的最终响应
    for resp in debate_result.get("agent_responses", []):
        report["agent_responses"].append({
            "role": resp["role"],
            "model": resp["model"],
            "response_summary": resp["response"][:500],
            "confidence": resp["confidence"],
        })

    return json.dumps(report, ensure_ascii=False, indent=2)


def _build_markdown_report(debate_result: dict) -> str:
    """构建 Markdown 格式报告（适合人类阅读）"""
    lines = []
    lines.append(f"# 多模型辩论审计报告")
    lines.append(f"**生成时间**: {datetime.now().isoformat()}")
    lines.append(f"**领域**: {debate_result.get('domain')}")
    lines.append(f"**辩论跳过的轮次**: {len(debate_result.get('debate_history', []))}")
    lines.append(f"**是否跳过辩论**: {debate_result.get('skip_debate')}")
    lines.append("")
    lines.append("## 原始任务")
    lines.append(debate_result.get("query", ""))
    lines.append("")

    lines.append("## 各专家意见")
    for i, resp in enumerate(debate_result.get("agent_responses", []), 1):
        lines.append(f"### 专家 {i}：{resp['role']}（{resp['model']}）")
        lines.append(f"- 置信度: {resp['confidence']}")
        lines.append(f"- 摘要: {resp['response'][:300]}...")
        lines.append("")

    lines.append("## 裁判裁决")
    verdict = debate_result.get("verdict", {})
    lines.append(f"- **EWSC 总分**: {verdict.get('ewsc_score', 'N/A')}")
    lines.append(f"- **裁判置信度**: {verdict.get('confidence', 'N/A')}")
    lines.append(f"- **详细评分**: 证据支持度 {verdict.get('scores', {}).get('evidence', 'N/A')}，逻辑连贯性 {verdict.get('scores', {}).get('consistency', 'N/A')}，事实准确性 {verdict.get('scores', {}).get('accuracy', 'N/A')}")
    lines.append("")
    lines.append("### 裁判完整意见")
    lines.append(verdict.get("judge_raw", "无"))

    return "\n".join(lines)