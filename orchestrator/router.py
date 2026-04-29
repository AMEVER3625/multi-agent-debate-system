"""
领域路由器：根据任务类型分配模型角色组合
"""
from agents.base_agent import DebateAgent

# 领域到角色组合的映射
DOMAIN_ROLE_MAP = {
    "legal_contract": ["radical", "conservative", "connector"],
    "financial_audit": ["radical", "conservative", "connector"],
    "code_review": ["radical", "conservative", "connector"],
    "general": ["radical", "conservative", "connector"],
}

def assign_agents(domain: str) -> list:
    """
    根据领域返回 Agent 实例列表
    默认使用三个核心角色，可扩展
    """
    roles = DOMAIN_ROLE_MAP.get(domain, DOMAIN_ROLE_MAP["general"])
    agents = []
    for role in roles:
        agents.append(DebateAgent(role=role))
    return agents

def get_judge_agent() -> DebateAgent:
    """返回裁判 Agent 实例"""
    return DebateAgent(role="judge")