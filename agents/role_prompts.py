"""
角色提示词工厂
根据角色生成追加的任务指令，引导模型产出所需的推理链和证据
"""

ROLE_EXTRA_INSTRUCTIONS = {
    "radical": {
        "instruction": (
            "请执行激进风险分析。"
            "1. 将每一个条款/逻辑点推向最不利于客户的方向解读；"
            "2. 穷举所有可能的边界情况、例外和潜在漏洞；"
            "3. 每条结论必须引用具体的法条、判例或权威数据来源；"
            "4. 最后给出你的置信度（0~1）和推理过程。"
        ),
    },
    "conservative": {
        "instruction": (
            "请执行严谨合规审核。"
            "1. 严格检查每条表述的法律精确性、逻辑连贯性和行业惯例；"
            "2. 指出任何推理跳跃、模糊定义或遗漏的前提；"
            "3. 提供修正建议时必须附带依据；"
            "4. 最后给出你的置信度（0~1）和审核过程。"
        ),
    },
    "connector": {
        "instruction": (
            "请执行跨文档关联分析。"
            "1. 检索所有关联文件、附件、补充协议中的相关条款；"
            "2. 标注互相矛盾、遗漏引用或跨文档不一致的地方；"
            "3. 每条发现必须标明来源段落或文档名称；"
            "4. 最后给出你的置信度（0~1）和证据链。"
        ),
    },
    "judge": {
        "instruction": (
            "你是最终裁判。我会给你所有辩论记录和证据。"
            "请输出：1. 各争议点的证据支持度、逻辑连贯性、事实准确性评分；"
            "2. 最终裁决结论；3. 置信度。"
        ),
    }
}


def build_user_prompt(role: str, task_query: str, context: str = "") -> str:
    """
    构建完整的用户提示词
    role: 角色名 (radical/conservative/connector/judge)
    task_query: 用户原始任务
    context: 额外背景信息（如辩论记录等）
    """
    extra = ROLE_EXTRA_INSTRUCTIONS.get(role, {})
    instruction = extra.get("instruction", "")

    parts = [f"【任务】\n{task_query}"]
    if context:
        parts.append(f"\n【背景/上下文】\n{context}")
    parts.append(f"\n【角色指令】\n{instruction}")

    return "\n".join(parts)