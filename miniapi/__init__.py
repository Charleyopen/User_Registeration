# -*- coding: utf-8 -*-
"""
用户注册系统接口（miniapi）：注册、登录、JWT、用户列表等 API 模块。
可独立运行或挂载到其他 FastAPI 应用。详见 USAGE_AS_MODULE.md。
"""
from miniapi.main import app, create_app
from miniapi.api.routes import router

__all__ = ["app", "create_app", "router"]
__version__ = "2.0.0"
