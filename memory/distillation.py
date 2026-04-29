"""
知识蒸馏：从高共识辩论记录中提取确定性规则
"""
import json

def distill_rules(debate_store_path: str = "./data/rules.json", min_consensus: float = 0.9) -> list:
    """
    从 ChromaDB 中读取所有记录，筛选出高共识案例，
    提取核心规则（以简洁断言形式存储），保存到 JSON 文件
    """
    from memory.debate_store import collection

    # 获取所有记录（生产环境需考虑分页，这里简化）
    all_data = collection.get()
    rules = []
    if not all_data["ids"]:
        return rules

    for i, doc_id in enumerate(all_data["ids"]):
        meta = all_data["metadatas"][i]
        # 跳过辩论被跳过的案例（可能过于简单）
        if meta.get("skip_debate"):
            continue
        # 置信度高于阈值则视为高共识
        if meta.get("confidence", 0) >= min_consensus:
            text = all_data["documents"][i]
            # 简单提取：取裁判结论部分的前几句作为规则（实际可调用 LLM 总结）
            rule = _extract_rule_from_text(text)
            if rule:
                rules.append({
                    "source_id": doc_id,
                    "rule": rule,
                })

    # 存储规则
    with open(debate_store_path, "w", encoding="utf-8") as f:
        json.dump(rules, f, ensure_ascii=False, indent=2)
    return rules


def load_rules(rules_path: str = "./data/rules.json") -> list:
    """加载已蒸馏的规则列表"""
    try:
        with open(rules_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def _extract_rule_from_text(text: str) -> str:
    """
    从辩论记录文本中提取规则（简易版，只取裁判结论段落）
    实际可用一个小模型做摘要，这里用正则兜底
    """
    import re
    # 寻找“最终裁决”或“结论”之后的内容
    match = re.search(r"(?:最终裁决|结论)[：:]\s*(.+?)(?:\n|。)", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    # 否则取前100字符
    return text[:100].replace("\n", " ").strip()