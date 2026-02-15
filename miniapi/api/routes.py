# -*- coding: utf-8 -*-
"""API 路由：可被挂载到任意 FastAPI 应用。"""
import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse

from miniapi.config import DEFAULT_GENDER, LOG_PATH, POOL_MAX_SIZE, POOL_MIN_SIZE
from miniapi.db import get_pool, init_db
from miniapi.schemas import LoginBody, RegisterBody
from miniapi.security import (
    create_access_token,
    get_current_user,
    hash_password,
    row_to_user,
    verify_password,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["miniapi"])
DEFAULT_EMPTY = ""


def _str_default(val: Optional[str], default: str = DEFAULT_EMPTY) -> str:
    if val is None:
        return default
    s = (val or "").strip()
    return s if s else default


@router.get("/ping")
async def ping():
    return {"ok": True, "message": "pong"}


@router.get("/health")
async def health():
    try:
        p = await get_pool()
        async with p.acquire() as conn:
            await conn.fetchval("SELECT 1")
        return {"status": "ok", "db": "ok"}
    except Exception as e:
        logger.exception("健康检查失败: %s", e)
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "db": "error", "detail": str(e)},
        )


@router.post("/register")
async def register(body: RegisterBody):
    username = (body.username or "").strip()
    password = body.password or ""
    if not username:
        raise HTTPException(status_code=400, detail="账号不能为空")
    if not password:
        raise HTTPException(status_code=400, detail="密码不能为空")
    email = _str_default(body.email)
    phone = _str_default(body.phone)
    nickname = _str_default(body.nickname)
    gender = _str_default(body.gender, DEFAULT_GENDER)
    birthday = _str_default(body.birthday)
    password_hash = hash_password(password)

    p = await get_pool()
    async with p.acquire() as conn:
        row = await conn.fetchrow("SELECT id FROM users WHERE username = $1", username)
        if row:
            logger.warning("注册失败：账号已存在 username=%s", username)
            raise HTTPException(status_code=400, detail="该账号已存在")
        row = await conn.fetchrow(
            """INSERT INTO users (username, password, email, phone, nickname, gender, birthday)
               VALUES ($1, $2, $3, $4, $5, $6, $7)
               RETURNING id, username, email, phone, nickname, gender, birthday, created_at""",
            username, password_hash, email, phone, nickname, gender, birthday,
        )
    user = row_to_user(row)
    token = create_access_token(username, user["id"])
    logger.info("注册成功 username=%s", username)
    return {
        "ok": True,
        "message": "注册成功",
        "access_token": token,
        "token_type": "bearer",
        "user": user,
    }


@router.post("/login")
async def login(body: LoginBody):
    username = (body.username or "").strip()
    password = body.password or ""
    if not username or not password:
        raise HTTPException(status_code=400, detail="账号和密码不能为空")
    p = await get_pool()
    async with p.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT id, username, password, email, phone, nickname, gender, birthday, created_at FROM users WHERE username = $1",
            username,
        )
    if not row:
        logger.warning("登录失败 username=%s", username)
        raise HTTPException(status_code=401, detail="账号或密码错误")
    stored = row["password"]
    if verify_password(password, stored):
        pass
    elif stored == password:
        new_hash = hash_password(password)
        async with p.acquire() as conn2:
            await conn2.execute("UPDATE users SET password = $1 WHERE id = $2", new_hash, row["id"])
    else:
        logger.warning("登录失败 username=%s", username)
        raise HTTPException(status_code=401, detail="账号或密码错误")
    user = row_to_user(row)
    token = create_access_token(username, user["id"])
    logger.info("登录成功 username=%s", username)
    return {"ok": True, "access_token": token, "token_type": "bearer", "user": user}


@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user


@router.get("/users")
async def list_users():
    p = await get_pool()
    async with p.acquire() as conn:
        rows = await conn.fetch(
            "SELECT id, username, email, phone, nickname, gender, birthday, created_at FROM users ORDER BY id"
        )
    out = [row_to_user(r) for r in rows]
    logger.info("GET /api/users 共 %s 个用户", len(out))
    return {"users": out}
