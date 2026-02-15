# 高并发配置说明（约 1 万并发）

本项目已按**约 1 万同时连接**做了异步与连接池改造，可从以下几方面调优。

---

## 1. 应用层（已做）

- **全异步**：接口与数据库访问均为 `async`，单进程可承载大量并发连接。
- **asyncpg 连接池**：每个 worker 独立连接池，避免为每个请求新建连接。
- **多 worker**：`uvicorn` 以多进程运行（默认 4，生产可 8），充分利用多核。

---

## 2. 环境变量（按需调整）

| 变量 | 说明 | 默认 | 建议（1 万并发） |
|------|------|------|------------------|
| `WORKERS` | Uvicorn 进程数 | 4 | 4~8（与 CPU 核数相当） |
| `POOL_MIN_SIZE` | 每 worker 连接池最小连接数 | 10 | 10~15 |
| `POOL_MAX_SIZE` | 每 worker 连接池最大连接数 | 50 | 50（总连接 ≈ workers × 50） |
| `DATABASE_URL` | PostgreSQL 连接串 | - | 必填 |

**总 DB 连接数** ≈ `WORKERS × POOL_MAX_SIZE`，需 ≤ PostgreSQL 的 `max_connections`。

---

## 3. PostgreSQL

- **max_connections**：在 docker-compose 中已设为 **300**（满足 8 workers × 50）。
- 若自建库，请在 `postgresql.conf` 中设置：
  ```ini
  max_connections = 300
  ```
- 高并发下可适当调大 `shared_buffers`、`work_mem`（按机器内存调整）。

---

## 4. 运行方式

**本机（多 worker）：**
```bash
export DATABASE_URL=postgresql://...
python server.py
# 内部使用 uvicorn，workers 取自环境变量 WORKERS，默认 4
```

**指定 worker 数：**
```bash
WORKERS=8 python server.py
```

**Docker Compose（默认 4 worker + 池 10~50）：**
```bash
docker compose up -d
```

**生产叠加 prod 配置（8 worker）：**
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

---

## 5. 前置与负载均衡（可选）

- **单机 1 万并发**：本机多 worker + 足够 `max_connections` 即可。
- **多机水平扩展**：前面加 **Nginx** 或 **ALB** 做负载均衡，多台机器跑同一镜像，共享同一 PostgreSQL（注意 `max_connections` 要 ≥ 机器数 × workers × POOL_MAX_SIZE）。
- **限流**：可在 Nginx 或网关做 `limit_req`，防止单 IP 打满。

---

## 6. 压测建议

用 `wrk` 或 `locust` 对 `http://目标:8000/api/ping` 做压测，观察 QPS 与延迟。再对 `/api/register`、`/api/users` 做混合压测，确认 DB 连接数与 CPU 未打满。

示例（wrk）：
```bash
wrk -t12 -c400 -d30s http://127.0.0.1:8000/api/ping
```

按上述配置，单机在合理硬件下可支撑约 1 万并发连接；实际可支撑的 QPS 取决于接口逻辑与数据库性能。
