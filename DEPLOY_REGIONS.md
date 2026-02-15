# 国内与海外环境稳定运行说明

本项目已按**国内与海外**双环境做了适配，保证在两地部署时行为一致、不因地域或网络差异出问题。

---

## 一、已做的通用适配

| 项 | 说明 |
|----|------|
| **无地域硬编码** | 不依赖特定地区域名、IP 或镜像源，全部通过环境变量配置 |
| **统一时区** | 服务端使用 `TZ=UTC`，数据库时间戳为 `TIMESTAMP WITH TIME ZONE`，避免国内/海外时间不一致；展示本地时间可在前端按用户时区转换 |
| **启动重试** | 应用启动时对数据库连接做多次重试（默认 5 次、间隔 2 秒），网络短暂不可达时仍能启动成功 |
| **健康检查** | 提供 `GET /health` 与 `GET /api/health`，数据库可达返回 200，不可达返回 503，便于负载均衡与容器编排 |
| **依赖安装** | Docker 构建支持通过 `PIP_INDEX_URL` 指定 pip 源，国内可用镜像加速 |

---

## 二、国内环境建议配置

### 2.1 本机或服务器直接运行

- **pip 安装依赖**：使用国内 PyPI 镜像，加快安装并减少超时：
  ```bash
  pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
  ```
  或长期使用镜像：
  ```bash
  export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
  pip install -r requirements.txt
  ```
- **数据库**：PostgreSQL 尽量与应用同地域（同可用区更佳），减少跨区延迟与不稳定。
- **环境变量**：按需设置 `TZ`（不设则默认用系统时区）；`DATABASE_URL` 必填。

### 2.2 Docker 构建与运行

- **构建时使用 pip 镜像**（加速且避免拉取失败）：
  ```bash
  docker build --build-arg PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple -t miniapi .
  ```
  或使用 compose 并传入同一变量：
  ```bash
  PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple docker compose build
  ```
- **Docker 镜像拉取**：若从 Docker Hub 拉取较慢，可在 Docker 配置中设置镜像加速（如阿里云、腾讯云等），仅影响拉取速度，不影响应用逻辑。
- **PostgreSQL 镜像**：`postgres:15-alpine` 若拉取慢，可改用国内仓库中的同版本镜像，或提前在可访问环境拉好再导出/导入。

### 2.3 防火墙与合规

- 若部署在云上，安全组/防火墙需放行应用端口（如 8000）及健康检查端口。
- 仅在内网提供接口时，不要将 8000 对 0.0.0.0/0 开放，按最小权限放行。

---

## 三、海外环境

- 无需特殊配置：按 [README](README.md)、[DOCKER](DOCKER.md)、[DEPLOY_AWS](DEPLOY_AWS.md) 操作即可。
- 构建时可不传 `PIP_INDEX_URL`，使用默认 PyPI；若所在地区访问 PyPI 较慢，也可使用当地或就近镜像。

---

## 四、健康检查与编排

- **地址**：`GET /health` 或 `GET /api/health`。
- **正常**：HTTP 200，Body 如 `{"status":"ok","db":"ok"}`。
- **异常**：HTTP 503，Body 如 `{"status":"degraded","db":"error",...}`。
- **用途**：用于负载均衡、K8s/ECS 等就绪探针、或监控告警；建议只做“数据库是否可达”的轻量检查，不要放重逻辑。

---

## 五、启动重试相关环境变量

| 变量 | 说明 | 默认 |
|------|------|------|
| `STARTUP_RETRIES` | 启动时数据库连接重试次数 | 5 |
| `STARTUP_RETRY_DELAY` | 每次重试间隔（秒） | 2.0 |

数据库在另一地域或网络不稳定时，可适当增大 `STARTUP_RETRIES` 或 `STARTUP_RETRY_DELAY`。

---

按上述方式配置后，项目在国内与海外环境均可稳定运行；若遇具体错误（如连接超时、503），可先查日志与 `GET /health` 返回内容定位是否为数据库或网络问题。
