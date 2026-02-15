# -*- coding: utf-8 -*-
"""组装 FastAPI 应用：中间件、生命周期、挂载路由。"""
import os
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from miniapi.api.routes import router
from miniapi.config import DATA_DIR, LOG_PATH, POOL_MAX_SIZE, POOL_MIN_SIZE
from miniapi import db

os.makedirs(DATA_DIR, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title="用户注册系统接口",
        description="用户注册、登录、当前用户、用户列表等 REST API，支持 JWT 与 PostgreSQL。",
        version="2.0.0",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/")
    async def root():
        return {"message": "用户注册系统接口已运行", "db": "PostgreSQL"}

    app.include_router(router, prefix="/api")

    @app.get("/health")
    async def health_root():
        from fastapi.responses import JSONResponse
        try:
            p = await db.get_pool()
            async with p.acquire() as conn:
                await conn.fetchval("SELECT 1")
            return {"status": "ok", "db": "ok"}
        except Exception as e:
            logger.exception("健康检查失败: %s", e)
            return JSONResponse(status_code=503, content={"status": "degraded", "db": "error", "detail": str(e)})

    @app.on_event("startup")
    async def startup():
        db.pool = await db.create_pool_with_retry()
        await db.init_db()
        logger.info(
            "用户注册系统接口启动，连接池 %s~%s，日志 %s",
            POOL_MIN_SIZE, POOL_MAX_SIZE, LOG_PATH,
        )

    @app.on_event("shutdown")
    async def shutdown():
        await db.close_pool()

    return app


app = create_app()
