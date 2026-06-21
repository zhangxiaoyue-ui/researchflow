"""
LLM 服务：OpenAI 兼容 API（默认 DeepSeek）。
支持 JSON 结构化输出、自动重试、token 追踪。
"""

from __future__ import annotations

import json
import logging
import re
import time
from dataclasses import dataclass

from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY not set")
        _client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
    return _client


@dataclass
class LLMResult:
    content: str
    json: dict | None
    tokens_in: int
    tokens_out: int
    model: str
    latency_ms: int


async def call_llm(
    system: str,
    prompt: str,
    *,
    model: str | None = None,
    temperature: float = 0.1,
    max_tokens: int = 4096,
    extract_json: bool = True,
    timeout_s: int = 30,
) -> LLMResult:
    """
    调用 OpenAI 兼容 API（DeepSeek / OpenAI / 任意兼容服务）。

    Args:
        system: 系统提示
        prompt: 用户提示
        model: 模型名，默认使用 settings.llm_model
        temperature: 温度 0-1
        max_tokens: 最大输出 token
        extract_json: 是否从响应中提取 JSON
        timeout_s: 超时秒数

    Returns:
        LLMResult with content, parsed JSON, and usage info
    """
    client = _get_client()
    model_name = model or settings.llm_model
    start = time.monotonic()

    response = await client.chat.completions.create(
        model=model_name,
        max_tokens=max_tokens,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        timeout=timeout_s,
    )

    latency_ms = int((time.monotonic() - start) * 1000)

    choice = response.choices[0]
    full_text = choice.message.content or ""

    json_result: dict | None = None
    if extract_json:
        json_result = _extract_json(full_text)

    tokens_in = response.usage.prompt_tokens if response.usage else 0
    tokens_out = response.usage.completion_tokens if response.usage else 0

    logger.debug(
        "LLM call: model=%s latency=%dms tokens_in=%d tokens_out=%d",
        model_name, latency_ms, tokens_in, tokens_out,
    )

    return LLMResult(
        content=full_text,
        json=json_result,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        model=model_name,
        latency_ms=latency_ms,
    )


def _extract_json(text: str) -> dict | None:
    """从 LLM 响应中提取 JSON 对象。尝试多种策略。"""

    # 策略 1: ```json ... ``` 代码块
    m = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', text)
    if m:
        try:
            return json.loads(m.group(1))
        except json.JSONDecodeError:
            pass

    # 策略 2: 整个文本作为 JSON
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 策略 3: 提取第一个 { ... } 块
    m = re.search(r'\{[\s\S]*\}', text)
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            pass

    return None
