# 用户注册系统接口

基于 FastAPI + PostgreSQL 的用户注册与登录 REST API：支持注册、登录（JWT）、当前用户、用户列表，密码加密存储，可独立运行或作为模块嵌入其他项目。

---

## 功能特性

- **注册**：账号、密码（bcrypt 加密），选填邮箱、手机、昵称、性别、生日
- **登录**：账号密码校验，返回 JWT，支持旧明文密码自动升级为哈希
- **当前用户**：`GET /api/me`，需携带 JWT
- **用户列表**：`GET /api/users`，无需登录
- **健康检查**：`GET /health`、`GET /api/health`，便于负载均衡与容器编排
- 支持高并发（异步 + 连接池）、Docker 部署、国内/海外环境

---

## 环境要求

- Python 3.9+
- PostgreSQL（或使用项目内 docker-compose 一键启动）

---

## 快速开始

```bash
# 1. 进入项目目录
cd "/Users/tc/Desktop/02_Learn/API接口(mini)"

# 2. 配置数据库（可选，不配置则使用默认 localhost:5432/miniapi）
cp .env.example .env
# 编辑 .env，设置 DATABASE_URL

# 3. 安装依赖并启动
pip3 install -r requirements.txt
python3 server.py
```

启动后访问：**接口文档** http://127.0.0.1:8000/docs ，**前端页面** 用浏览器打开项目内 `index.html`。

---

## 使用教程

### 方式一：本地运行（本机已装 PostgreSQL）

1. 创建数据库：`createdb miniapi`（或使用已有库，在 `.env` 中填写 `DATABASE_URL`）。
2. 执行快速开始中的 2、3 步。
3. 打开 `index.html`，后端地址保持 `http://127.0.0.1:8000`，可进行登录、注册、查看当前用户与用户列表。

### 方式二：Docker 一键运行（含 PostgreSQL）

```bash
docker compose up -d
```

接口地址：http://localhost:8000 ，前端打开 `index.html` 并将后端地址改为 `http://localhost:8000`。

### 方式三：使用接口文档调试

1. 启动后端后访问 http://127.0.0.1:8000/docs 。
2. **注册**：在 `POST /api/register` 中填写 `username`、`password` 等，执行后返回 `access_token`。
3. **登录**：在 `POST /api/login` 中填写账号密码，获取 `access_token`。
4. **当前用户**：点击右上角「Authorize」，填入 `Bearer <access_token>`，再调用 `GET /api/me`。

### 前端页面说明（index.html）

- **当前登录状态**：显示未登录 / 已登录用户，可退出登录。
- **登录**：输入账号、密码，获取并保存令牌。
- **注册**：必填账号、密码，选填邮箱、手机、昵称、性别、生日；注册成功即自动登录。
- **查看已注册用户 / 查询用户数量**：请求 `/api/users` 并展示列表与数量。

---

## API 接口一览

| 方法   | 路径           | 说明                     | 认证   |
|--------|----------------|--------------------------|--------|
| GET    | /              | 服务说明                 | 否     |
| GET    | /health        | 健康检查（DB 可达 200）  | 否     |
| GET    | /api/ping      | 连通检测                 | 否     |
| GET    | /api/health    | 健康检查                 | 否     |
| POST   | /api/register  | 注册，返回 token + user  | 否     |
| POST   | /api/login     | 登录，返回 token + user  | 否     |
| GET    | /api/me        | 当前用户信息             | Bearer |
| GET    | /api/users     | 用户列表                 | 否     |

接口文档（Swagger）：http://127.0.0.1:8000/docs 。

---

## 配置说明

| 环境变量                    | 说明               | 默认值 |
|-----------------------------|--------------------|--------|
| DATABASE_URL                | PostgreSQL 连接串  | postgresql://postgres:postgres@localhost:5432/miniapi |
| SECRET_KEY                  | JWT 签名密钥       | 开发用默认（生产务必修改） |
| ACCESS_TOKEN_EXPIRE_MINUTES | 登录令牌有效期(分) | 60     |
| WORKERS                     | Uvicorn 进程数     | 4      |
| POOL_MIN_SIZE / POOL_MAX_SIZE | 每进程 DB 连接池 | 10 / 50 |
| DATA_DIR                    | 日志目录           | 项目目录 |

更多见 `.env.example`。

---

## 项目结构

| 路径              | 说明 |
|-------------------|------|
| miniapi/          | Python 包：配置、数据库、安全、路由，可被其他项目 `pip install -e .` 后调用 |
| server.py         | 启动入口，`python server.py` 或 `uvicorn miniapi:app` |
| index.html        | 前端页面：登录、注册、当前用户、用户列表 |
| pyproject.toml    | 包配置，支持安装为可调用模块 |
| requirements.txt  | 依赖列表 |
| .env.example      | 环境变量示例，复制为 `.env` 使用 |
| docker-compose.yml | 一键启动 PostgreSQL + 后端 |

其他文档：Docker 构建与推送见 [DOCKER.md](DOCKER.md)，AWS 部署见 [DEPLOY_AWS.md](DEPLOY_AWS.md)，高并发见 [SCALING.md](SCALING.md)，国内/海外见 [DEPLOY_REGIONS.md](DEPLOY_REGIONS.md)，作为模块调用见 [USAGE_AS_MODULE.md](USAGE_AS_MODULE.md)。

---

## 常见问题

| 情况           | 处理 |
|----------------|------|
| 提示 python/pip 找不到 | 使用 `python3`、`pip3`（如 `python3 server.py`） |
| 端口 8000 被占用       | 修改 `server.py` 中 `uvicorn.run(..., port=8000)` 为其他端口，前端「后端地址」同步修改 |
| 请求失败 / 连接 refused | 确认已执行 `python3 server.py` 且无报错 |
| 想看接口文档           | 浏览器打开 http://127.0.0.1:8000/docs |

---

## 延伸阅读

- [DOCKER.md](DOCKER.md) — Docker 构建与推送到 Docker Hub
- [DEPLOY_AWS.md](DEPLOY_AWS.md) — 在 AWS 服务器上部署
- [SCALING.md](SCALING.md) — 高并发配置说明
- [DEPLOY_REGIONS.md](DEPLOY_REGIONS.md) — 国内与海外环境
- [USAGE_AS_MODULE.md](USAGE_AS_MODULE.md) — 作为模块被其他项目调用
