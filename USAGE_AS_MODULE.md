# 作为模块被其他项目调用

用户注册系统接口已模块化，其他项目可安装本包并**挂载到自己的 FastAPI 应用**或**直接运行**。

---

## 一、安装方式

### 1. 本地开发目录安装（可改代码后直接生效）

```bash
cd "/Users/tc/Desktop/02_Learn/API接口(mini)"
pip install -e .
```

### 2. 从 Git 安装

```bash
pip install git+https://github.com/你的用户名/仓库名.git
```

### 3. 打包成 wheel 再安装

```bash
cd "/Users/tc/Desktop/02_Learn/API接口(mini)"
pip install build
python -m build
pip install dist/miniapi-2.0.0-py3-none-any.whl
```

---

## 二、用法一：直接运行完整应用

安装后可直接启动服务（需配置 `DATABASE_URL` 等环境变量）：

```bash
export DATABASE_URL=postgresql://user:pass@localhost:5432/mydb
uvicorn miniapi:app --host 0.0.0.0 --port 8000
```

或在 Python 中：

```python
import uvicorn
from miniapi import app

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

## 三、用法二：挂载到自己的 FastAPI 应用（推荐）

把你的业务与本接口放在同一服务中，例如用户相关接口统一在 `/api` 下：

```python
from fastapi import FastAPI
from miniapi import router

my_app = FastAPI(title="我的项目")

# 挂载用户注册接口路由，前缀为 /api
my_app.include_router(router, prefix="/api")
# 则：GET /api/ping、POST /api/register、POST /api/login、GET /api/me、GET /api/users、GET /api/health
```

注意：只挂载 `router` 时，**数据库连接池需要由你的应用在启动时创建**，否则请求会报错。两种做法：

- **做法 A**：直接使用完整 `app` 并挂载到你的应用下（见用法四），由本包自行管理数据库生命周期。
- **做法 B**：在你的应用 `startup` 里初始化数据库连接池，例如：

```python
from fastapi import FastAPI
from miniapi import router
from miniapi import db

my_app = FastAPI()

@my_app.on_event("startup")
async def startup():
    db.pool = await db.create_pool_with_retry()
    await db.init_db()

@my_app.on_event("shutdown")
async def shutdown():
    await db.close_pool()

my_app.include_router(router, prefix="/api")
```

---

## 四、用法四：以子应用方式挂载（带独立前缀）

希望全部接口在同一前缀下（如 `/miniapi`），且数据库与生命周期由本包自己管理：

```python
from fastapi import FastAPI
from miniapi import app as miniapi_app

my_app = FastAPI(title="我的项目")

# 挂载整个应用，根路径为 /miniapi
my_app.mount("/miniapi", miniapi_app)
# 则：GET /miniapi/、GET /miniapi/api/ping、GET /miniapi/health、POST /miniapi/api/register 等
```

---

## 五、可用的导出

| 名称 | 说明 |
|------|------|
| `app` | 完整 FastAPI 应用（含 CORS、生命周期、/、/api/*、/health） |
| `create_app()` | 工厂函数，返回与 `app` 相同的应用，可用于测试或多实例 |
| `router` | APIRouter，仅包含 /ping、/register、/login、/me、/users、/health（无前缀），需自行 include_router 并配置数据库 |

配置与数据库：

- `miniapi.config`：`DATABASE_URL`、`SECRET_KEY`、`POOL_MIN_SIZE`、`WORKERS` 等，均从环境变量读取。
- `miniapi.db`：`get_pool()`、`create_pool_with_retry()`、`init_db()`、`close_pool()`，供需要自己管理池时使用。

---

## 六、接口一览（挂载后路径以你的 prefix 为准）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/ping | 连通检测 |
| GET | /api/health | 健康检查（DB 可达返回 200） |
| POST | /api/register | 注册 |
| POST | /api/login | 登录 |
| GET | /api/me | 当前用户（需 Bearer token） |
| GET | /api/users | 用户列表 |

按上述方式安装并挂载后，其他项目即可直接调用这些接口。
