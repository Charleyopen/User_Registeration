# -*- coding: utf-8 -*-
"""配置：从环境变量读取，便于其他项目覆盖。"""
import os

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/miniapi",
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get("DATA_DIR", BASE_DIR)
LOG_PATH = os.path.join(DATA_DIR, "mini.log")

POOL_MIN_SIZE = int(os.environ.get("POOL_MIN_SIZE", "10"))
POOL_MAX_SIZE = int(os.environ.get("POOL_MAX_SIZE", "50"))
STARTUP_RETRIES = int(os.environ.get("STARTUP_RETRIES", "5"))
STARTUP_RETRY_DELAY = float(os.environ.get("STARTUP_RETRY_DELAY", "2.0"))

SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production-miniapi-secret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

WORKERS = int(os.environ.get("WORKERS", "4"))

DEFAULT_GENDER = "未设置"
