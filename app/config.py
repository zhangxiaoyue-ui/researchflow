"""
ResearchFlow 配置中心。
所有环境变量通过 pydantic-settings 加载并校验。
"""

from __future__ import annotations

import os
from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── LLM (OpenAI-compatible, default: DeepSeek) ──
    openai_api_key: str = ""
    openai_base_url: str = "https://api.deepseek.com/v1"
    llm_model: str = "deepseek-v4-pro"
    llm_model_eval: str = "deepseek-v4-pro"

    # ── 数据库 ──
    database_url: str = ""
    redis_url: str = "redis://localhost:6379/0"

    # ── 论文检索 ──
    semantic_scholar_api_key: str = ""

    # ── 可观测性 ──
    langchain_tracing_v2: bool = False
    langchain_api_key: str = ""
    langchain_project: str = "researchflow"

    # ── 服务配置 ──
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: str = "http://localhost:3000"
    env: str = "development"

    # ── SSE ──
    sse_ping_interval: int = 15

    # ── Agent 超时与重试 ──
    planner_timeout_s: int = 15
    retriever_timeout_s: int = 5
    synthesizer_timeout_s: int = 20
    designer_timeout_s: int = 40
    reviewer_timeout_s: int = 60
    global_timeout_s: int = 420
    max_retries: int = 1

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.env == "production"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
