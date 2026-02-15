# 用户注册系统接口 - 后端镜像（国内/海外均可构建）
# 国内构建加速：docker build --build-arg PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple -t user-registration-api .
FROM python:3.11-slim

WORKDIR /app

# 可选：国内构建时传入 PIP_INDEX_URL 加速（如 https://pypi.tuna.tsinghua.edu.cn/simple）
ARG PIP_INDEX_URL=
ENV PIP_INDEX_URL=${PIP_INDEX_URL}

COPY requirements.txt .
RUN if [ -n "$PIP_INDEX_URL" ]; then pip install --no-cache-dir -i "$PIP_INDEX_URL" -r requirements.txt; else pip install --no-cache-dir -r requirements.txt; fi
COPY miniapi ./miniapi
COPY server.py .

# 统一时区，避免国内/海外时间不一致
ENV TZ=UTC
ENV DATA_DIR=/app/data
ENV WORKERS=4
RUN mkdir -p /app/data

# 健康检查（负载均衡/编排用）
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

EXPOSE 8000
CMD ["python", "server.py"]
