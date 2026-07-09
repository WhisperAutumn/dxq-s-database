# CentOS Stream 9 部署方案

---

## 一、快速开始（2 步）

```bash
# 1. 把整个 backend/ 上传到服务器
scp -r backend/ root@你的服务器IP:/opt/face-api/

# 2. SSH 进去，执行一键部署
ssh root@你的服务器IP
cd /opt/face-api/backend
chmod +x deploy_centos.sh
./deploy_centos.sh
```

部署脚本自动完成：系统更新 → Python 环境 → 虚拟环境 → 依赖安装 → 模型下载 → systemd 服务 → 防火墙 → SELinux 配置 → 健康验证。

---

## 二、手动部署（分步）

### 2.1 环境初始化

```bash
# 更新系统
dnf update -y

# 安装 Python + 编译工具
dnf install -y python3 python3-pip python3-devel gcc

# 验证
python3 --version   # Python 3.9.x

# 创建虚拟环境
cd /opt/face-api/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
```

### 2.2 安装依赖

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2.3 首次启动（下载模型）

```bash
# 启动服务，模型自动下载到 ~/.insightface/models/buffalo_l/
python3 -m uvicorn app:app --host 0.0.0.0 --port 8000
```

看到 `模型加载完成` 和 `服务启动完成 ✓` 后 `Ctrl+C`。

### 2.4 安装 systemd 服务

```bash
cp face-api.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable face-api
systemctl start face-api
systemctl status face-api          # 确认 active (running)
```

### 2.5 防火墙

```bash
# CentOS 用 firewalld
firewall-cmd --permanent --add-port=8000/tcp
firewall-cmd --reload
```

### 2.6 SELinux（CentOS 特有）

```bash
# 如果 SELinux 是 Enforcing 模式，需要额外放行
dnf install -y policycoreutils-python-utils
semanage port -a -t http_port_t -p tcp 8000
setsebool -P httpd_can_network_connect 1
```

### 2.7 验证

```bash
curl http://localhost:8000/api/health
# → {"status":"ok","model_loaded":true,"db_total":0}
```

---

## 三、Nginx 反向代理（可选）

```bash
dnf install -y nginx
```

创建配置 `/etc/nginx/conf.d/face-api.conf`：

```nginx
server {
    listen 80;
    server_name _;

    client_max_body_size 20M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 120s;
    }
}
```

```bash
# CentOS Nginx 配置目录不同，直接在 conf.d/ 下
nginx -t
systemctl enable nginx --now
firewall-cmd --permanent --add-service=http
firewall-cmd --reload
```

---

## 四、服务管理

```bash
systemctl status face-api       # 状态
systemctl stop face-api         # 停止
systemctl restart face-api      # 重启
journalctl -u face-api -f       # 实时日志
journalctl -u face-api -n 50    # 最近 50 行
```

---

## 五、CentOS vs Ubuntu 差异速查

| 项目 | CentOS Stream 9 | Ubuntu 22.04 |
|------|----------------|-------------|
| 包管理器 | `dnf` | `apt` |
| Python | 3.9（自带） | 3.10（自带） |
| 防火墙 | `firewalld` | `ufw` |
| SELinux | Enforcing（默认） | 无 |
| Nginx 配置目录 | `/etc/nginx/conf.d/*.conf` | `/etc/nginx/sites-available/` |
| Web 用户 | `nginx` | `www-data` |

---

## 六、打包上传清单

上传到服务器只需 `backend/` 目录，不需要根目录的 `miniprogram/` 等文件：

```
backend/               ← 整个目录打包上传
├── app.py
├── engine.py
├── db.py
├── models.py
├── routes.py
├── run.py
├── start.sh            # 启动脚本（CentOS 兼容）
├── deploy_centos.sh    # CentOS 一键部署脚本
├── face-api.service    # systemd 服务文件
└── requirements.txt
```

压缩命令（在本地项目根目录执行）：

```bash
tar -czf face-api.tar.gz backend/
scp face-api.tar.gz root@你的服务器IP:/opt/
ssh root@你的服务器IP
cd /opt && tar -xzf face-api.tar.gz
```
