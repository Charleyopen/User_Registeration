# -*- coding: utf-8 -*-
"""
用户注册系统接口 - 启动入口。
  python server.py
  uvicorn server:app --host 0.0.0.0 --port 8000
"""
import os
import uvicorn

from miniapi import app as _app

app = _app

if __name__ == "__main__":
    workers = int(os.environ.get("WORKERS", "4"))
    from miniapi.config import POOL_MIN_SIZE, POOL_MAX_SIZE
    print("用户注册系统接口已启动（workers=%s，连接池 %s~%s）" % (workers, POOL_MIN_SIZE, POOL_MAX_SIZE))
    print("接口文档: http://127.0.0.1:8000/docs  前端页面: 打开 index.html")
    uvicorn.run(
        "miniapi:app",
        host="0.0.0.0",
        port=8000,
        workers=workers,
    )
