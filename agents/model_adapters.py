"""
多厂商 API 适配器
支持 OpenAI、Anthropic、Google Gemini 的统一调用接口
"""
import os
from openai import OpenAI
from anthropic import Anthropic
import google.generativeai as genai


class ModelAdapter:
    """根据 model_config 中的 api_type 自动路由到对应 SDK"""

    def __init__(self, model_name: str, api_type: str, api_key: str = None, **kwargs):
        self.model_name = model_name
        self.api_type = api_type
        self.kwargs = kwargs  # 其他参数如 temperature, max_tokens

        if api_type == "openai":
            self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        elif api_type == "anthropic":
            self.client = Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
        elif api_type == "google":
            genai.configure(api_key=api_key or os.getenv("GOOGLE_API_KEY"))
            self.client = genai
        else:
            raise ValueError(f"Unsupported api_type: {api_type}")

    def generate(self, system_prompt: str, user_prompt: str, **override_kwargs) -> str:
        """
        统一生成接口
        返回模型输出的纯文本
        """
        params = {**self.kwargs, **override_kwargs}

        if self.api_type == "openai":
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=params.get("temperature", 0.7),
                max_tokens=params.get("max_tokens", 4096),
            )
            return response.choices[0].message.content

        elif self.api_type == "anthropic":
            response = self.client.messages.create(
                model=self.model_name,
                max_tokens=params.get("max_tokens", 4096),
                temperature=params.get("temperature", 0.7),
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )
            return response.content[0].text

        elif self.api_type == "google":
            model = self.client.GenerativeModel(
                model_name=self.model_name,
                system_instruction=system_prompt,
                generation_config={
                    "temperature": params.get("temperature", 0.7),
                    "max_output_tokens": params.get("max_tokens", 4096),
                }
            )
            response = model.generate_content(user_prompt)
            return response.text