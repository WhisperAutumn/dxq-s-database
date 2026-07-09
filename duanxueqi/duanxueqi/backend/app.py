"""
FastAPI 应用主入口 —— 创建应用、注册中间件、启动事件。
"""

import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import router
from engine import FaceEngine
from db import FaceDatabase

# ─── 日志配置 ────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


# ─── 生命周期 ────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动/关闭时执行。"""
    # 启动：预热模型 + 加载数据库
    logger.info('正在启动服务...')
    FaceEngine.get_instance()   # 触发模型下载/加载
    FaceDatabase.get_instance() # 加载已有数据库
    logger.info(f'服务启动完成 ✓')
    yield
    # 关闭
    logger.info('服务关闭')


# ─── 创建应用 ────────────────────────────────────────────

app = FastAPI(
    title='多人脸采集素材自动化清洗 API',
    description='基于 InsightFace 的车内多人脸检测、识别、座位分配系统',
    version='1.0.0',
    lifespan=lifespan,
)

# CORS —— 允许小程序 / 前端跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],          # 生产环境应限制为具体域名
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# 注册路由
app.include_router(router)

# 根路径重定向到文档
@app.get('/')
async def root():
    return {
        'service': '多人脸采集素材自动化清洗 API',
        'version': '1.0.0',
        'docs': '/docs',
    }
