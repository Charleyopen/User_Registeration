# Docker 部署与推送到 Docker Hub

用户注册系统接口使用 **PostgreSQL** 作为数据库。

## 前提

- 本机已安装 [Docker](https://docs.docker.com/get-docker/)（建议同时装 Docker Compose）
- 已注册 [Docker Hub](https://hub.docker.com/) 账号

---

## 方式 A：docker-compose 一键启动（推荐）

在项目目录执行：

```bash
cd "/Users/tc/Desktop/02_Learn/API接口(mini)"
docker-compose up -d
```

会启动 **PostgreSQL** 与**后端服务**，数据与日志持久化在 Docker 卷中。

- API：http://localhost:8000  
- 前端：用浏览器打开项目里的 **index.html**，后端地址填 `http://localhost:8000`

停止：`docker-compose down`（加 `-v` 会删除数据卷）。

---

## 方式 B：只构建镜像并推送到 Docker Hub

### 1. 构建镜像

在项目目录下执行（把 `你的dockerhub用户名` 换成你的 Docker Hub 用户名）：

```bash
cd "/Users/tc/Desktop/02_Learn/API接口(mini)"
docker build -t 你的dockerhub用户名/miniapi:latest .
```

例如用户名为 `tc`：

```bash
docker build -t tc/miniapi:latest .
```

---

### 2. 本地运行容器（需提供 PostgreSQL）

镜像内**不含**数据库，需单独起 PostgreSQL 并传入 `DATABASE_URL`。例如本机先起一个 Postgres：

```bash
docker run -d --name pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=miniapi -p 5432:5432 postgres:15-alpine
```

再起应用（把 `你的dockerhub用户名` 换成你的用户名）：

```bash
docker run -d \
  --name miniapi \
  --link pg:db \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql://postgres:postgres@db:5432/miniapi \
  -e DATA_DIR=/app/data \
  -v miniapi-log:/app/data \
  你的dockerhub用户名/miniapi:latest
```

或使用已存在的 PostgreSQL 服务时，把 `DATABASE_URL` 改成实际连接串即可。

停止并删除容器（卷保留）：

```bash
docker stop miniapi && docker rm miniapi
```

---

### 3. 推送到 Docker Hub

#### 3.1 登录

```bash
docker login
```

按提示输入 Docker Hub 用户名和密码。

#### 3.2 打标签（若尚未按用户名打 tag）

```bash
docker tag tc/miniapi:latest 你的dockerhub用户名/miniapi:latest
```

#### 3.3 推送

```bash
docker push 你的dockerhub用户名/miniapi:latest
```

例如：

```bash
docker push tc/miniapi:latest
```

推送完成后，在 Docker Hub 网站即可看到仓库 `你的dockerhub用户名/miniapi`。他人使用时需**自备 PostgreSQL** 并传入 `DATABASE_URL`，例如：

```bash
docker pull 你的dockerhub用户名/miniapi:latest
# 先起 postgres，再起应用并设置 DATABASE_URL
docker run -d -p 8000:8000 -e DATABASE_URL=postgresql://user:pass@host:5432/dbname 你的dockerhub用户名/miniapi:latest
```

或直接克隆项目后执行 `docker-compose up -d`。

---

## 环境变量说明

| 变量 | 说明 | 默认 |
|------|------|------|
| `DATABASE_URL` | PostgreSQL 连接串（必填），例：`postgresql://user:pass@host:5432/dbname` | `postgresql://postgres:postgres@localhost:5432/miniapi` |
| `DATA_DIR` | 日志文件所在目录（用于挂载 volume） | 项目目录 |

---

## 镜像内容说明

- 仅包含**后端**（`server.py` + 依赖），不包含前端 `index.html`。
- 部署后需在本机或其它方式提供前端页面，或直接访问 `http://主机:8000/docs` 使用 Swagger 文档调试接口。
