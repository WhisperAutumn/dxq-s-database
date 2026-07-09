# Linux 服务器部署方案

> 适用：Ubuntu 20.04 / 22.04 / 24.04，其他发行版命令略有差异。

---

## 一、整体流程（6 步）

```
上传代码 → 安装环境 → 首次启动下载模型 → 配置 systemd → 配置 Nginx → 验证
```

预计耗时：首次 15–30 分钟（含模型下载），后续更新 2 分钟。

---

## 二、服务器最低要求

| 项目 | 最低 | 推荐 |
|------|------|------|
| CPU | 2 核 | 4 核 |
| 内存 | 4 GB | 8 GB |
| 磁盘 | 10 GB | 20 GB |
| 系统 | Ubuntu 20.04 | Ubuntu 22.04 |
| 网络 | 有公网 IP | 有域名 + SSL |

> 云服务器选购参考：阿里云/腾讯云 2核4G 轻量应用服务器，学生价约 ¥10/月。

---

## 三、详细步骤

### 步骤 1：上传项目到服务器

从本地把 `backend/` 目录上传到服务器（二选一）：

```bash
# 方式 A：scp（在本地执行）
scp -r backend/ root@你的服务器IP:/opt/face-api/

# 方式 B：git（如果项目已托管）
ssh root@你的服务器IP
cd /opt
git clone 你的仓库地址 face-api
```

最终目录结构：
```
/opt/face-api/backend/
├── app.py
├── engine.py
├── db.py
├── models.py
├── routes.py
├── run.py
├── start.sh
├── face-api.service
└── requirements.txt
```

---

### 步骤 2：安装 Python 与依赖

```bash
# SSH 到服务器
ssh root@你的服务器IP

# 更新软件源
apt update

# 安装 Python 3.10（Ubuntu 22.04 自带，20.04 需要添加 PPA）
apt install -y python3 python3-pip python3-venv

# 验证
python3 --version   # 应显示 3.10.x 或更高
```

```bash
# 进入项目目录
cd /opt/face-api/backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖（使用清华镜像加速）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

### 步骤 3：首次启动（下载模型）

```bash
cd /opt/face-api/backend
source venv/bin/activate

# 直接启动一次，模型会自动下载到 ~/.insightface/models/buffalo_l/
python3 -m uvicorn app:app --host 0.0.0.0 --port 8000
```

看到以下输出表示成功，`Ctrl+C` 退出：

```
Applied providers: ['CPUExecutionProvider']...
find model: .../buffalo_l/det_10g.onnx detection...
2026-07-08 14:11:50 [INFO] engine: 模型加载完成
2026-07-08 14:11:50 [INFO] app: 服务启动完成 ✓
```

---

### 步骤 4：配置 systemd（开机自启 + 后台运行）

项目里已带 `face-api.service`，直接安装：

```bash
# 复制服务文件
cp /opt/face-api/backend/face-api.service /etc/systemd/system/

# 重载配置
systemctl daemon-reload

# 启动服务
systemctl start face-api

# 设为开机自启
systemctl enable face-api

# 查看状态
systemctl status face-api
```

状态正常应显示 `active (running)`：

```
● face-api.service - Face Detection API Service
     Loaded: loaded (/etc/systemd/system/face-api.service; enabled)
     Active: active (running) since ...
```

常用管理命令：

```bash
systemctl status face-api      # 查看状态
systemctl stop face-api        # 停止
systemctl restart face-api     # 重启
journalctl -u face-api -f      # 实时日志
```

---

### 步骤 5：配置 Nginx 反向代理（可选，推荐）

#### 5.1 安装 Nginx

```bash
apt install -y nginx
```

#### 5.2 创建配置文件

```bash
nano /etc/nginx/sites-available/face-api
```

写入以下内容：

```nginx
server {
    listen 80;
    server_name 你的服务器IP;          # 或你的域名

    client_max_body_size 20M;          # 图片上传大小限制

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 120s;       # 检测耗时较长
    }
}
```

#### 5.3 启用配置

```bash
# 创建软链接
ln -s /etc/nginx/sites-available/face-api /etc/nginx/sites-enabled/

# 删除默认配置（避免冲突）
rm -f /etc/nginx/sites-enabled/default

# 测试配置
nginx -t

# 重载 Nginx
systemctl reload nginx
```

---

### 步骤 6：配置防火墙

```bash
# 如果使用 ufw
ufw allow 80/tcp       # HTTP
ufw allow 443/tcp      # HTTPS（如果有）
ufw allow 22/tcp       # SSH（一定要保留！）

# 注意：不建议直接开放 8000 端口，走 Nginx 代理更安全
```

---

### 步骤 7：验证

```bash
# 本机验证
curl http://localhost:8000/api/health
# → {"status":"ok","model_loaded":true,"db_total":0}

# 外网验证（用你的服务器 IP）
curl http://你的服务器IP/api/health
# → 同上
```

---

## 四、HTTPS + 域名配置（可选）

如果有域名 + SSL 证书，将 Nginx 配置升级如下：

```nginx
# HTTP → HTTPS 重定向
server {
    listen 80;
    server_name face.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name face.example.com;

    # SSL 证书（以 Let's Encrypt 为例）
    ssl_certificate     /etc/letsencrypt/live/face.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/face.example.com/privkey.pem;

    client_max_body_size 20M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_read_timeout 120s;
    }
}
```

申请免费 SSL 证书（Let's Encrypt）：

```bash
apt install -y certbot python3-certbot-nginx
certbot --nginx -d face.example.com
```

---

## 五、日常维护

### 更新代码

```bash
cd /opt/face-api/backend
git pull                          # 或重新 scp 上传
systemctl restart face-api        # 重启生效
```

### 查看日志

```bash
journalctl -u face-api -n 50      # 最近 50 行
journalctl -u face-api -f         # 实时跟踪
```

### 重置数据库

```bash
# 方法一：API 调用
curl -X POST http://localhost:8000/api/reset

# 方法二：删除文件
rm /opt/face-api/face_db.pkl       # 数据库在 backend 的上级目录
systemctl restart face-api
```

### 更新依赖

```bash
cd /opt/face-api/backend
source venv/bin/activate
pip install -r requirements.txt --upgrade -i https://pypi.tuna.tsinghua.edu.cn/simple
systemctl restart face-api
```

---

## 六、常见问题

### Q1：systemctl start 后立刻退出

```bash
journalctl -u face-api -n 20 --no-pager
```

常见原因：端口被占用、Python 依赖缺失、模型文件损坏。

### Q2：外网无法访问

检查清单：
```bash
# ① 服务是否运行
systemctl status face-api

# ② 端口是否监听
ss -tlnp | grep 8000

# ③ Nginx 是否运行
systemctl status nginx

# ④ 防火墙是否放行
ufw status

# ⑤ 云服务器安全组是否放行 80/443 端口（登录云控制台查看）
```

### Q3：内存不足

InsightFace 模型加载约占 1.5 GB 内存。如果是 2 GB 的小机器：

```bash
# 创建 swap 临时缓解
fallocate -l 2G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
```

### Q4：onnxruntime 报错 / 模型加载失败

```bash
# 清空模型缓存重新下载
rm -rf ~/.insightface/models/buffalo_l
# 重启服务，会自动重新下载
systemctl restart face-api
```

---

## 七、快速部署脚本（一键）

把以上步骤合并为一个脚本，创建 `/opt/face-api/backend/deploy.sh`：

```bash
#!/bin/bash
set -e
echo "=== 人脸采集系统 — Linux 一键部署 ==="

# Python
apt update && apt install -y python3 python3-pip python3-venv nginx

# 虚拟环境
cd /opt/face-api/backend
python3 -m venv venv
source venv/bin/activate

# 依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 首次启动下载模型
timeout 30 python3 -m uvicorn app:app --host 0.0.0.0 --port 8000 || true

# systemd
cp face-api.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable face-api
systemctl start face-api

echo "=== 部署完成 ==="
echo "验证: curl http://localhost:8000/api/health"
```

```bash
chmod +x /opt/face-api/backend/deploy.sh
./deploy.sh
```

---

## 八、与小程序对接

部署完成后，将服务器的 **HTTPS 域名**（或 `http://服务器IP`）填入小程序配置：

`miniprogram/utils/config.js`：

```js
const config = {
  apiBaseUrl: 'https://face.example.com',   // 生产环境
  // apiBaseUrl: 'http://123.456.78.90',    // 测试（需勾选不校验域名）
  uploadTimeout: 60000,
}
```

之后在微信公众平台 →「开发管理 → 服务器域名」中将该域名加入 `request` 和 `uploadFile` 白名单。
