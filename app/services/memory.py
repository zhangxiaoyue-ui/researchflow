"""
Memory 服务：长期记忆（PostgreSQL） + 短期记忆（Redis）。
"""

from __future__ import annotations

import json
from typing import Any


class MemoryService:
    """双层记忆系统。"""

    # ── 短期记忆（会话上下文，Redis / 内存 fallback）──

    def __init__(self, redis_client=None):
        self.redis = redis_client
        self._fallback: dict[str, dict] = {}  # 内存 fallback

    async def short_term_get(self, session_id: str) -> dict:
        key = f"session:{session_id}:state"
        if self.redis:
            data = await self.redis.get(key)
            return json.loads(data) if data else {}
        return self._fallback.get(key, {})

    async def short_term_set(self, session_id: str, data: dict, ttl: int = 86400):
        key = f"session:{session_id}:state"
        if self.redis:
            await self.redis.setex(key, ttl, json.dumps(data, ensure_ascii=False))
        else:
            self._fallback[key] = data

    # ── 长期记忆（用户偏好学习）──

    async def long_term_get(self, user_id: str, memory_type: str) -> list[dict]:
        """获取某一类型的长期记忆。"""
        # TODO: 从 PostgreSQL user_memory 表查询
        return []

    async def long_term_update(self, user_id: str, memory_type: str, key: str, value: Any, weight: float = 1.0):
        """更新长期记忆（指数移动平均合并）。"""
        # TODO: 写入 PostgreSQL user_memory 表
        pass
