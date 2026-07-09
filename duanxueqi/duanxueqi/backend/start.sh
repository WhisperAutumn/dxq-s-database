#!/bin/bash
# ============================================================
# 多人脸采集素材自动化清洗系统 — 后端启动脚本
# 兼容: macOS / Ubuntu / CentOS Stream 9
#
# 用法:
#   ./start.sh                开发模式（热重载）
#   ./start.sh --prod         生产模式
#   ./start.sh --port 9000    指定端口
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# ── 参数解析 ──
PORT=8000
PROD=false
NEXT_PORT=false

for arg in "$@"; do
    if [ "$NEXT_PORT" = true ]; then
        PORT="$arg"
        NEXT_PORT=false
        continue
    fi
    case $arg in
        --prod)    PROD=true ;;
        --port)    NEXT_PORT=true ;;
        -h|--help)
            echo "用法: ./start.sh [--prod] [--port PORT] [-h]"
            echo "  --prod     生产模式（关闭热重载）"
            echo "  --port N   指定端口（默认 8000）"
            echo "  -h, --help 显示帮助"
            exit 0 ;;
    esac
done

# ── 颜色 ──
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; BLUE='\033[0;34m'; NC='\033[0m'
info()  { echo -e "${GREEN}[✓]${NC} $1"; }
warn()  { echo -e "${YELLOW}[!]${NC} $1"; }
error() { echo -e "${RED}[✗]${NC} $1"; }
step()  { echo -e "${BLUE}[·]${NC} $1"; }

echo ""
echo -e "${BLUE}╔══════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║${NC}   多人脸采集素材自动化清洗系统 - 后端服务   ${BLUE}║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════╝${NC}"
echo ""

# ═══════════════════════════════════════════════════════
# 1. Python 环境
# ═══════════════════════════════════════════════════════

if ! command -v python3 &>/dev/null; then
    error "未找到 python3，请先安装 Python 3.9+"
    echo "  CentOS: dnf install -y python3 python3-pip python3-devel"
    echo "  Ubuntu: apt install -y python3 python3-pip python3-venv"
    exit 1
fi

PY_MAJOR=$(python3 -c 'import sys; print(sys.version_info.major)')
PY_MINOR=$(python3 -c 'import sys; print(sys.version_info.minor)')
info "Python ${PY_MAJOR}.${PY_MINOR}"

if [ "$PY_MAJOR" -lt 3 ] || { [ "$PY_MAJOR" -eq 3 ] && [ "$PY_MINOR" -lt 9 ]; }; then
    error "Python 版本过低 (需要 ≥3.9)"
    exit 1
fi

# ═══════════════════════════════════════════════════════
# 2. 虚拟环境
# ═══════════════════════════════════════════════════════

VENV_DIR="$SCRIPT_DIR/venv"
if [ -d "$VENV_DIR" ]; then
    source "$VENV_DIR/bin/activate"
    info "虚拟环境已激活"
else
    warn "虚拟环境不存在，正在创建..."
    python3 -m venv venv
    source "$VENV_DIR/bin/activate"
    pip install --upgrade pip -q
    info "虚拟环境已创建"
fi

# ═══════════════════════════════════════════════════════
# 3. 依赖
# ═══════════════════════════════════════════════════════

step "检查依赖..."
MISSING=""
python3 -c "import fastapi"       2>/dev/null || MISSING="$MISSING fastapi"
python3 -c "import uvicorn"       2>/dev/null || MISSING="$MISSING uvicorn"
python3 -c "import cv2"           2>/dev/null || MISSING="$MISSING opencv"
python3 -c "import insightface"  2>/dev/null || MISSING="$MISSING insightface"
python3 -c "import numpy"        2>/dev/null || MISSING="$MISSING numpy"
python3 -c "import onnxruntime"  2>/dev/null || MISSING="$MISSING onnxruntime"

if [ -n "$MISSING" ]; then
    warn "缺少依赖:$MISSING"
    step "安装中 (清华镜像)..."
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple -q
    info "依赖安装完成"
else
    info "依赖完整"
fi

# ═══════════════════════════════════════════════════════
# 4. 模型
# ═══════════════════════════════════════════════════════

MODEL_DIR="$HOME/.insightface/models/buffalo_l"
MODEL_FILES=("det_10g.onnx" "w600k_r50.onnx" "genderage.onnx" "2d106det.onnx" "1k3d68.onnx")

step "检查 InsightFace 模型..."
MISSING_MODELS=()
for mf in "${MODEL_FILES[@]}"; do
    [ -f "$MODEL_DIR/$mf" ] || MISSING_MODELS+=("$mf")
done

if [ ${#MISSING_MODELS[@]} -gt 0 ]; then
    warn "模型未就绪 (${#MISSING_MODELS[@]}/${#MODEL_FILES[@]} 个缺失)"
    step "首次启动将自动下载 (~350MB)..."
    step "如需手动: curl -L -o /tmp/buffalo_l.zip https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip && mkdir -p $MODEL_DIR && unzip -o /tmp/buffalo_l.zip -d $MODEL_DIR"
    echo ""
else
    info "模型就绪 (${#MODEL_FILES[@]}/${#MODEL_FILES[@]})"
fi

# ═══════════════════════════════════════════════════════
# 5. 端口检测（ss 替代 lsof，兼容 CentOS minimal）
# ═══════════════════════════════════════════════════════

step "检查端口 $PORT..."
# 优先使用 ss（CentOS/Ubuntu 都有），fallback 到 lsof
if command -v ss &>/dev/null; then
    PORT_IN_USE=$(ss -tlnp 2>/dev/null | grep -q ":$PORT " && echo yes || echo no)
else
    PORT_IN_USE=$(lsof -i ":$PORT" -sTCP:LISTEN &>/dev/null 2>&1 && echo yes || echo no)
fi

if [ "$PORT_IN_USE" = yes ]; then
    error "端口 $PORT 已被占用"
    echo "  查看: ss -tlnp | grep :$PORT"
    echo "  换个端口: ./start.sh --port 9000"
    exit 1
fi
info "端口 $PORT 可用"

# ═══════════════════════════════════════════════════════
# 6. 启动
# ═══════════════════════════════════════════════════════

echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

if [ "$PROD" = true ]; then
    echo -e "  模式: ${YELLOW}生产模式${NC} (无热重载)"
    python3 -m uvicorn app:app \
        --host 0.0.0.0 \
        --port "$PORT" \
        --log-level info &
else
    echo -e "  模式: ${YELLOW}开发模式${NC} (热重载)"
    python3 -m uvicorn app:app \
        --host 0.0.0.0 \
        --port "$PORT" \
        --reload \
        --reload-excludes 'venv/**' '.git/**' '__pycache__/**' '*.pyc' \
        --log-level info &
fi

SERVER_PID=$!

# ═══════════════════════════════════════════════════════
# 7. 等待就绪
# ═══════════════════════════════════════════════════════

step "等待服务就绪..."
MAX_WAIT=90
ELAPSED=0
READY=false

while [ $ELAPSED -lt $MAX_WAIT ]; do
    if curl -s "http://localhost:$PORT/api/health" &>/dev/null 2>&1; then
        READY=true
        break
    fi
    sleep 2
    ELAPSED=$((ELAPSED + 2))
    echo -n "."
done

echo ""

if [ "$READY" = true ]; then
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    info "服务启动成功！"
    echo ""

    # 本机 IP（hostname -I 兼容 CentOS/Ubuntu/macOS）
    LOCAL_IP=$(hostname -I 2>/dev/null | awk '{print $1}')
    [ -z "$LOCAL_IP" ] && LOCAL_IP=$(ip -4 addr show 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' | grep -v 127.0.0.1 | head -1)

    echo -e "  ${BLUE}本地访问:${NC}"
    echo "    http://localhost:$PORT"
    echo "    http://localhost:$PORT/docs          (Swagger 文档)"
    echo "    http://localhost:$PORT/redoc         (ReDoc 文档)"
    if [ -n "$LOCAL_IP" ]; then
        echo ""
        echo -e "  ${BLUE}局域网访问:${NC}"
        echo "    http://$LOCAL_IP:$PORT"
    fi
    echo ""
    echo -e "  ${BLUE}测试:${NC}"
    echo "    curl http://localhost:$PORT/api/health"
    echo ""
    echo -e "  ${GREEN}按 Ctrl+C 停止服务${NC}"

    wait $SERVER_PID
else
    error "启动超时 ($MAX_WAIT 秒)"
    echo "  手动排查: uvicorn app:app --host 0.0.0.0 --port $PORT"
    kill $SERVER_PID 2>/dev/null
    exit 1
fi

# ═══════════════════════════════════════════════════════
# 8. 退出清理
# ═══════════════════════════════════════════════════════

cleanup() {
    echo ""
    info "正在停止服务..."
    kill $SERVER_PID 2>/dev/null
    wait $SERVER_PID 2>/dev/null
    info "服务已停止"
}
trap cleanup EXIT INT TERM
