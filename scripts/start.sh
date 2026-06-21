#!/bin/bash
# ResearchFlow 一键启动脚本

set -e

echo "======================================"
echo " ResearchFlow — AI Research Copilot"
echo "======================================"

# 1. 检查 .env
if [ ! -f .env ]; then
    echo "[!] .env not found. Copying from .env.example..."
    cp .env.example .env
    echo "[!] Please edit .env with your API keys."
    exit 1
fi

# 2. 安装依赖
echo "[1/3] Installing Python dependencies..."
pip install -r requirements.txt -q

# 3. 初始化数据库
echo "[2/3] Initializing database..."
python -c "import asyncio; from app.database import init_db; asyncio.run(init_db())"

# 4. 启动后端
echo "[3/3] Starting backend on http://localhost:8000 ..."
echo "       API docs: http://localhost:8000/docs"
echo ""
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
