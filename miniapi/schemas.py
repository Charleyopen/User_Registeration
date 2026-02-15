# -*- coding: utf-8 -*-
"""请求/响应模型，便于其他项目复用或扩展。"""
from typing import Optional
from pydantic import BaseModel, Field


class RegisterBody(BaseModel):
    username: str
    password: str
    email: Optional[str] = Field(default=None, description="选填")
    phone: Optional[str] = Field(default=None, description="选填")
    nickname: Optional[str] = Field(default=None, description="选填")
    gender: Optional[str] = Field(default=None, description="选填")
    birthday: Optional[str] = Field(default=None, description="选填")


class LoginBody(BaseModel):
    username: str
    password: str
