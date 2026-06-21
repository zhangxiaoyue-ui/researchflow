"""
缓存服务：内存 + Redis 双层缓存。
"""

from __future__ import annotations

import json
import hashlib
import time
from typing import Any


class CacheService:
    """双层缓存（优先 Redis，不可用时降级为内存 dict）。"""

    def __init__(self, redis_client=None):
        self.redis = redis_client
        self._memory: dict[str, tuple[Any, float]] = {}  # key → (value, expires_at)

    async def get(self, key: str) -> Any | None:
        if self.redis:
            try:
                data = await self.redis.get(key)
                return json.loads(data) if data else None
            except Exception:
                pass

        # 内存 fallback
        entry = self._memory.get(key)
        if entry:
            value, expires_at = entry
            if time.time() < expires_at:
                return value
            del self._memory[key]
        return None

    async def set(self, key: str, value: Any, ttl: int = 3600):
        if self.redis:
            try:
                await self.redis.setex(key, ttl, json.dumps(value, ensure_ascii=False))
                return
            except Exception:
                pass

        self._memory[key] = (value, time.time() + ttl)

    async def delete(self, key: str):
        if self.redis:
            try:
                await self.redis.delete(key)
            except Exception:
                pass
        self._memory.pop(key, None)

    @staticmethod
    def weather_cache_key(lat: float, lng: float, date: str) -> str:
        raw = f"{lat:.2f},{lng:.2f},{date}"
        return f"weather:{hashlib.md5(raw.encode()).hexdigest()}"

    @staticmethod
    def search_cache_key(query: str) -> str:
        return f"search:{hashlib.md5(query.encode()).hexdigest()}"
