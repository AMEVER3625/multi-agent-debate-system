"""
Agent 基类
负责加载配置、调用模型、并返回结构化结果
"""
import yaml
import os
from agents.model_adapters import ModelAdapter
from agents.role_prompts import build_user_prompt


class DebateAgent:
    """单个辩论 Agent，绑定一个角色和一个模型"""

    def __init__(self, role: str, model_config_path: str = "config/model_config.yaml"):
        self.role = role
        with open(model_config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        role_cfg = config["roles"][role]

        self.system_prompt = role_cfg["system_prompt"]
        self.adapter = ModelAdapter(
            model_name=role_cfg["model"],
            api_type=role_cfg["api_type"],
            temperature=role_cfg.get("temperature", 0.7),
            max_tokens=role_cfg.get("max_tokens", 4096),
        )
        self.role_instruction = role_cfg.get("instruction", "")

    def run(self, task_query: str, context: str = "") -> dict:
        """
        执行 Agent 推理
        返回字典: {"role": str, "model": str, "response": str, "confidence": float}
        """
        user_prompt = build_user_prompt(self.role, task_query, context)
        raw_response = self.adapter.generate(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt
        )
        # 简单的置信度提取（假设模型在末尾写了“置信度：0.85”）
        confidence = self._extract_confidence(raw_response)
        return {
            "role": self.role,
            "model": self.adapter.model_name,
            "response": raw_response,
            "confidence": confidence,
        }

    @staticmethod
    def _extract_confidence(text: str) -> float:
        """从文本中提取置信度数值（简单正则兜底）"""
        import re
        # 匹配“置信度：0.85”或“confidence: 0.9”等模式
        match = re.search(r"(?:置信度|confidence)\s*[:：]\s*([0-9.]+)", text, re.IGNORECASE)
        if match:
            return float(match.group(1))
        return 0.8  # 默认值