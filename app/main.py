"""
ResearchFlow — AI Research Copilot
FastAPI 入口
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.middleware.error_handler import register_exception_handlers
from app.middleware.observability import ObservabilityMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库
    from app.database import init_db

    await init_db()
    yield
    # 关闭时清理
    from app.database import engine

    await engine.dispose()


app = FastAPI(
    title="ResearchFlow",
    description="AI Research Copilot — 从研究问题到实验方案",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 可观测性中间件
app.add_middleware(ObservabilityMiddleware)

# 全局异常处理
register_exception_handlers(app)

# 路由注册
from app.routers.research import router as research_router

app.include_router(research_router)


@app.get("/api/v1/health")
async def health():
    from app.config import settings as s

    return {
        "status": "healthy",
        "version": "0.1.0",
        "env": s.env,
        "llm_model": s.llm_model,
        "database": "connected" if s.database_url else "sqlite_fallback",
    }
