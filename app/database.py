"""
数据库连接与 session 管理。
使用 SQLAlchemy 2.0 async engine + pgvector 扩展。
当 DATABASE_URL 为空时自动降级为 SQLite（开发用）。
"""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

# ── Engine ──

import os

_db_url = settings.database_url

# 空的或占位符 → 降级到 SQLite
if not _db_url or "user:password@localhost" in _db_url:
    _sqlite_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dev.db")
    _db_url = f"sqlite+aiosqlite:///{_sqlite_path}"
    print(f"[database] Using SQLite at {_sqlite_path}")
    _is_postgres = False
    engine = create_async_engine(_db_url, echo=False)
else:
    _is_postgres = "postgresql" in _db_url
    engine = create_async_engine(_db_url, echo=False, pool_size=5, max_overflow=10)

async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_session() -> AsyncSession:  # type: ignore[misc]
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db() -> None:
    """创建所有表。调用前需确保 pgvector 扩展已启用（PostgreSQL）。"""
    async with engine.begin() as conn:
        if _is_postgres:
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
            await conn.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
        await conn.run_sync(Base.metadata.create_all)
