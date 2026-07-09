#!/bin/bash
# ============================================================
# CentOS Stream 9 一键部署脚本
# 用法: chmod +x deploy_centos.sh && sudo ./deploy_centos.sh
# ============================================================
set -e

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; BLUE='\033[0;34m'; NC='\033[0m'
info()  { echo -e "${GREEN}[✓]${NC} $1"; }
warn()  { echo -e "${YELLOW}[!]${NC} $1"; }
error() { echo -e "${RED}[✗]${NC} $1"; exit 1; }
step()  { echo -e "${BLUE}[·]${NC} $1"; }

if [ "$EUID" -ne 0 ]; then
    error "请用 root 或 sudo 运行"
fi

echo ""
echo -e "${BLUE}╔══════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║${NC}   CentOS Stream 9 人脸清洗系统 一键部署     ${BLUE}║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════╝${NC}"
echo ""

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# ═══════════════════════════════════════════════════════
# 1. 系统更新 + 基础包
# ═══════════════════════════════════════════════════════

step "更新系统包..."
dnf update -y -q

step "安装 Python 3.9+..."
dnf install -y -q python3 python3-pip python3-devel gcc

# CentOS Stream 9 自带 Python 3.9，不需要额外 PPA
PY_VER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
info "Python $PY_VER"

# ═══════════════════════════════════════════════════════
# 2. 创建虚拟环境 + 安装依赖
# ═══════════════════════════════════════════════════════

step "创建虚拟环境..."
cd "$SCRIPT_DIR"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip -q

step "安装 Python 依赖 (清华镜像)..."
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

info "依赖安装完成"

# ═══════════════════════════════════════════════════════
# 3. 首次启动下载模型
# ═══════════════════════════════════════════════════════

MODEL_DIR="$HOME/.insightface/models/buffalo_l"
if [ ! -f "$MODEL_DIR/det_10g.onnx" ]; then
    step "首次启动下载 InsightFace 模型 (~350MB)..."
    timeout 120 python3 -m uvicorn app:app --host 127.0.0.1 --port 8000 2>&1 &
    MODEL_PID=$!
    echo "等待模型下载 (最多 120 秒)..."
    wait $MODEL_PID 2>/dev/null || true
    info "模型下载完成"
else
    info "模型已存在，跳过下载"
fi

# ═══════════════════════════════════════════════════════
# 4. 安装 systemd 服务
# ═══════════════════════════════════════════════════════

step "配置 systemd 服务..."
cp "$SCRIPT_DIR/face-api.service" /etc/systemd/system/
systemctl daemon-reload
systemctl enable face-api
systemctl start face-api

# 等几秒让服务启动
sleep 5
if systemctl is-active --quiet face-api; then
    info "systemd 服务运行中"
else
    warn "systemd 启动异常，查看日志: journalctl -u face-api -n 20"
fi

# ═══════════════════════════════════════════════════════
# 5. 防火墙
# ═══════════════════════════════════════════════════════

step "配置防火墙..."
if systemctl is-active --quiet firewalld; then
    firewall-cmd --permanent --add-port=8000/tcp 2>/dev/null || true
    firewall-cmd --permanent --add-service=http 2>/dev/null || true
    firewall-cmd --reload 2>/dev/null || true
    info "防火墙已放行 8000/tcp + 80/tcp"
else
    warn "firewalld 未运行，跳过防火墙配置"
fi

# ═══════════════════════════════════════════════════════
# 6. SELinux（如有）
# ═══════════════════════════════════════════════════════

if command -v getenforce &>/dev/null && [ "$(getenforce)" != "Disabled" ]; then
    step "SELinux 放行 8000 端口..."
    semanage port -a -t http_port_t -p tcp 8000 2>/dev/null || true
    setsebool -P httpd_can_network_connect 1 2>/dev/null || true
    info "SELinux 已配置"
fi

# ═══════════════════════════════════════════════════════
# 7. 验证
# ═══════════════════════════════════════════════════════

echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
step "验证服务..."

sleep 2
if curl -s http://localhost:8000/api/health | grep -q '"status":"ok"'; then
    info "服务验证通过！"
else
    warn "服务未响应，检查日志: journalctl -u face-api -n 30"
fi

# ═══════════════════════════════════════════════════════
# 8. 完成
# ═══════════════════════════════════════════════════════

SERVER_IP=$(hostname -I 2>/dev/null | awk '{print $1}')

echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║${NC}           部署完成！                        ${GREEN}║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════╝${NC}"
echo ""
echo -e "  ${BLUE}健康检查:${NC}"
echo "    curl http://localhost:8000/api/health"
if [ -n "$SERVER_IP" ]; then
    echo "    curl http://$SERVER_IP:8000/api/health"
fi
echo ""
echo -e "  ${BLUE}服务管理:${NC}"
echo "    systemctl status face-api    查看状态"
echo "    systemctl restart face-api   重启"
echo "    journalctl -u face-api -f    实时日志"
echo ""
echo -e "  ${BLUE}小程序对接:${NC}"
echo "    把 utils/config.js 的 apiBaseUrl 改成:"
echo -e "    ${YELLOW}http://$SERVER_IP:8000${NC}"
echo ""
