# 在 AWS 服务器上部署用户注册系统接口

按下面步骤在**一台 AWS EC2（或其它 Linux 服务器）**上部署本项目，并可从公网访问。

---

## 一、准备 AWS 服务器

### 1.1 创建 / 使用 EC2 实例

- 登录 [AWS 控制台](https://console.aws.amazon.com/) → EC2 → 启动实例。
- 系统选 **Ubuntu 22.04** 或 **Amazon Linux 2023**。
- 实例类型：**t2.micro**（免费套餐）或更大。
- 存储：默认 8GB 即可。
- **安全组**（重要）：
  - 放行 **22**（SSH，用于登录）。
  - 放行 **8000**（本服务接口），来源填 `0.0.0.0/0` 或你的 IP。
  - 若后面用 Nginx 做 80 端口，再放行 **80**。
- 下载并保管好 **.pem** 密钥，用于 SSH。

### 1.2 获取服务器地址

- 在 EC2 控制台记下实例的 **公网 IP**（或绑定的域名）。
- 后面访问 API 的地址为：`http://公网IP:8000`（或 `http://你的域名:8000`）。

---

## 二、SSH 登录服务器

本机终端执行（把 `你的密钥.pem` 和 `公网IP` 换成实际值）：

```bash
chmod 400 你的密钥.pem
ssh -i 你的密钥.pem ubuntu@公网IP
```

若是 Amazon Linux，用户名为 `ec2-user`：

```bash
ssh -i 你的密钥.pem ec2-user@公网IP
```

---

## 三、在服务器上安装 Docker 和 Docker Compose

### Ubuntu 22.04

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo usermod -aG docker $USER
```

登出再登录（或执行 `newgrp docker`）后执行：

```bash
docker --version
docker compose version
```

### Amazon Linux 2023

```bash
sudo yum update -y
sudo yum install -y docker
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker $USER
# 安装 Docker Compose 插件
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

登出再登录后执行 `docker compose version` 确认可用。

---

## 四、把项目放到服务器上

任选一种方式。

### 方式 A：本机用 SCP 上传（无 Git 时）

在本机项目目录执行（改 `你的密钥.pem`、`公网IP`、用户名）：

```bash
cd "/Users/tc/Desktop/02_Learn/API接口(mini)"
scp -i 你的密钥.pem -r server.py requirements.txt Dockerfile docker-compose.yml .dockerignore ubuntu@公网IP:~/
```

然后 SSH 到服务器：

```bash
ssh -i 你的密钥.pem ubuntu@公网IP
mkdir -p ~/miniapi && mv ~/server.py ~/requirements.txt ~/Dockerfile ~/docker-compose.yml ~/.dockerignore ~/miniapi/
cd ~/miniapi
```

### 方式 B：服务器上 Git 克隆（推荐）

若项目已在 GitHub/GitLab 等：

```bash
cd ~
git clone https://你的仓库地址 miniapi
cd miniapi
```

或先把本地上传到 GitHub，再在服务器上执行上面 `git clone`。

---

## 五、在服务器上启动服务

在服务器上进入项目目录（例如 `~/miniapi`）。生产环境建议用 `docker-compose.prod.yml`（不把数据库端口暴露到主机）：

```bash
cd ~/miniapi
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

若只是测试，可直接：

```bash
docker compose up -d
```

会拉取/构建镜像并启动 PostgreSQL + Mini API，数据与日志在 Docker 卷中持久化。

检查是否在跑：

```bash
docker compose ps
curl -s http://127.0.0.1:8000/api/ping
```

若返回 `{"ok":true,"message":"pong"}` 说明服务正常。

---

## 六、从本机访问（确认可用）

在**你本机**浏览器或终端：

- 接口：`http://公网IP:8000`
- 文档：`http://公网IP:8000/docs`
- Ping：`http://公网IP:8000/api/ping`

若打不开，请检查：

1. **安全组**：EC2 安全组是否放行 **8000**（来源 `0.0.0.0/0` 或你的 IP）。
2. **服务器防火墙**：Ubuntu 上若开了 ufw，需放行 8000：
   ```bash
   sudo ufw allow 8000
   sudo ufw reload
   ```

---

## 七、前端如何接 AWS 后端

在你**本机**（或任意能打开页面的电脑）打开项目里的 **index.html**：

1. 把页面上的「后端地址」从 `http://127.0.0.1:8000` 改成：  
   `http://你的AWS公网IP:8000`（或 `http://你的域名:8000`）。
2. 再点「请求 /api/ping」、注册、查看用户等，即可使用 AWS 上的接口。

若你希望用户直接访问一个网址而不是改本地 HTML，可以把 **index.html** 放到任意静态托管（如 S3 + CloudFront、或同台服务器 Nginx）上，并在页面里把「后端地址」写死为 `http://你的域名:8000`。

---

## 八、可选：用 Nginx 做 80 端口反向代理

若希望用 `http://公网IP`（80 端口）访问 API，可在同一台服务器装 Nginx，把 80 转到 8000。

```bash
sudo apt-get install -y nginx   # Ubuntu
# 或 sudo yum install -y nginx  # Amazon Linux
```

新建配置（改 `你的域名` 或保留 `_` 表示默认）：

```bash
sudo tee /etc/nginx/sites-available/miniapi << 'EOF'
server {
    listen 80;
    server_name _;   # 或换成你的域名
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF
sudo ln -sf /etc/nginx/sites-available/miniapi /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

安全组放行 **80** 后，用 `http://公网IP` 即可访问 API；前端「后端地址」可填 `http://公网IP`（省略 `:8000`）。

---

## 九、常用运维命令（在服务器上）

```bash
cd ~/miniapi

# 查看运行状态
docker compose ps

# 查看应用日志
docker compose logs -f app

# 停止
docker compose down

# 再次启动（数据保留）
docker compose up -d
```

按以上步骤做完，用户注册系统接口即已在 AWS 上运行并可正常使用。
