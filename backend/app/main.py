"""
情侣情绪日记 — FastAPI 主应用入口

启动方式：
    cd backend
    pip install -r requirements.txt
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

API 文档（自动生成）：
    http://localhost:8000/docs    — Swagger UI
    http://localhost:8000/redoc   — ReDoc
"""
from dotenv import load_dotenv
load_dotenv()  # 加载 .env 中的 DEEPSEEK_API_KEY 等

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os

from .database import engine, Base
from .routers import diary, emotion, analysis, assistant


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    print("✅ 数据库表初始化完成")
    yield
    engine.dispose()
    print("👋 数据库连接已释放")


app = FastAPI(
    title="💕 情侣情绪日记 API",
    description="情侣情绪记录与分析系统",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — 公网访问也允许
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 API 路由
app.include_router(diary.router)
app.include_router(emotion.router)
app.include_router(analysis.router)
app.include_router(assistant.router)


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "database": "connected"}


# ===== 托管 React 前端 =====
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                             "..", "frontend", "build")

if os.path.exists(FRONTEND_DIR):
    # 静态文件 (JS/CSS/图片)
    app.mount("/static", StaticFiles(directory=os.path.join(FRONTEND_DIR, "static")), name="static")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """SPA fallback：所有非 /api 路径返回 index.html"""
        file_path = os.path.join(FRONTEND_DIR, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
    
    @app.get("/")
    async def root():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
    
    print(f"✅ 前端已托管: {FRONTEND_DIR}")
else:
    print(f"⚠️ 前端未构建: {FRONTEND_DIR} 不存在")
    @app.get("/")
    def root():
        return {"app": "💕 情侣情绪日记", "version": "1.0.0", "docs": "/docs"}
