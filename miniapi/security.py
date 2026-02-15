# -*- coding: utf-8 -*-
"""密码哈希与 JWT，供路由与依赖使用。"""
from datetime import datetime, timedelta, timezone
from typing import Optional

import asyncpg
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from miniapi.config import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    ALGORITHM,
    SECRET_KEY,
)
from miniapi.db import get_pool

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return pwd_ctx.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_ctx.verify(plain, hashed)


def create_access_token(sub: str, user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": sub, "id": user_id, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def row_to_user(r: asyncpg.Record) -> dict:
    created = r.get("created_at")
    return {
        "id": r["id"],
        "username": r["username"],
        "email": r["email"] or "未填写",
        "phone": r["phone"] or "未填写",
        "nickname": r["nickname"] or "未填写",
        "gender": r["gender"] or "未设置",
        "birthday": r["birthday"] or "未填写",
        "created_at": created.isoformat() if created else "",
    }


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> dict:
    if not credentials or credentials.scheme != "Bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="请先登录",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="无效令牌")
    except JWTError:
        raise HTTPException(status_code=401, detail="无效或已过期令牌")
    p = await get_pool()
    async with p.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT id, username, email, phone, nickname, gender, birthday, created_at FROM users WHERE id = $1",
            user_id,
        )
    if not row:
        raise HTTPException(status_code=401, detail="用户不存在")
    return row_to_user(row)
