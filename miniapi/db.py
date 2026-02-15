# -*- coding: utf-8 -*-
"""数据库连接池与初始化，可被外部传入 pool 覆盖。"""
import asyncio
import logging
from typing import Optional
from urllib.parse import urlparse, unquote

import asyncpg

from miniapi.config import (
    DATABASE_URL,
    POOL_MAX_SIZE,
    POOL_MIN_SIZE,
    STARTUP_RETRIES,
    STARTUP_RETRY_DELAY,
)

logger = logging.getLogger(__name__)

pool: Optional[asyncpg.Pool] = None


def parse_db_url(url: str) -> dict:
    u = urlparse(url)
    return {
        "host": u.hostname or "localhost",
        "port": int(u.port) if u.port else 5432,
        "user": unquote(u.username) if u.username else "postgres",
        "password": unquote(u.password) if u.password else "",
        "database": (u.path or "/").lstrip("/") or "postgres",
    }


async def get_pool() -> asyncpg.Pool:
    if pool is None:
        raise RuntimeError("数据库连接池未初始化")
    return pool


async def create_pool_with_retry() -> asyncpg.Pool:
    params = parse_db_url(DATABASE_URL)
    last_err = None
    for attempt in range(1, STARTUP_RETRIES + 1):
        try:
            return await asyncpg.create_pool(
                **params,
                min_size=POOL_MIN_SIZE,
                max_size=POOL_MAX_SIZE,
                command_timeout=30,
            )
        except Exception as e:
            last_err = e
            logger.warning(
                "数据库连接第 %s/%s 次失败: %s，%s 秒后重试",
                attempt, STARTUP_RETRIES, e, STARTUP_RETRY_DELAY,
            )
            if attempt < STARTUP_RETRIES:
                await asyncio.sleep(STARTUP_RETRY_DELAY)
    raise last_err


async def init_db() -> None:
    p = await get_pool()
    async with p.acquire() as conn:
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                email VARCHAR(255) DEFAULT '',
                phone VARCHAR(255) DEFAULT '',
                nickname VARCHAR(255) DEFAULT '',
                gender VARCHAR(64) DEFAULT '未设置',
                birthday VARCHAR(64) DEFAULT '',
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        for col, typ in [
            ("email", "VARCHAR(255) DEFAULT ''"),
            ("phone", "VARCHAR(255) DEFAULT ''"),
            ("nickname", "VARCHAR(255) DEFAULT ''"),
            ("gender", "VARCHAR(64) DEFAULT '未设置'"),
            ("birthday", "VARCHAR(64) DEFAULT ''"),
        ]:
            await conn.execute(
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS " + col + " " + typ
            )


async def close_pool() -> None:
    global pool
    if pool:
        await pool.close()
        pool = None
        logger.info("数据库连接池已关闭")
