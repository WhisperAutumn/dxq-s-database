"""
API 路由 —— 5 个接口：上传检测、人脸库查询、删除人脸、重置数据库、健康检查。
"""

import cv2
import numpy as np
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException

from engine import FaceEngine
from db import FaceDatabase
from models import (
    UploadResponse, FaceInfo,
    FaceListResponse, FaceEntry,
    MessageResponse, HealthResponse, ErrorResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter()

# ─── 允许的图片格式 ──────────────────────────────────────
ALLOWED_CONTENT_TYPES = {
    'image/jpeg',
    'image/png',
    'image/webp',
    'image/bmp',
}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


# ═══════════════════════════════════════════════════════════
#  POST /api/upload  —  上传图片并检测
# ═══════════════════════════════════════════════════════════

@router.post(
    '/api/upload',
    response_model=UploadResponse,
    responses={
        200: {'description': '检测成功'},
        400: {'model': ErrorResponse, 'description': '文件格式或大小不合法'},
        500: {'model': ErrorResponse, 'description': '服务器内部错误'},
    },
    summary='上传图片进行人脸检测',
    description='上传一张车内场景图片，返回标注图 (base64) 和所有人脸信息。'
)
async def upload(file: UploadFile = File(..., description='图片文件，支持 jpg/png/webp/bmp')):
    # ── 校验 ──
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f'不支持的文件格式: {file.content_type}，仅支持 jpg/png/webp/bmp',
        )

    contents = await file.read()
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail='文件为空')
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail=f'文件过大，上限 {MAX_FILE_SIZE // 1024 // 1024}MB')

    # ── 解码图片 ──
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail='无法解码图片，请确认文件未损坏')

    # ── 推理 ──
    try:
        engine = FaceEngine.get_instance()
        db = FaceDatabase.get_instance()

        # 获取已知人脸 embedding（只读快照，避免长时间持锁）
        known_faces = db.get_embeddings()

        result = engine.process_image(img, known_faces)

        # 将新注册的人脸写入数据库
        for face_info in result['faces']:
            if face_info['is_new']:
                # 从 known_faces 中找到对应的 embedding
                for kf in known_faces:
                    if kf['id'] == face_info['face_id']:
                        db.add_face(face_info['face_id'], kf['embedding'])
                        break

        return UploadResponse(**result)

    except Exception as e:
        logger.exception('检测过程异常')
        raise HTTPException(status_code=500, detail=f'检测失败: {str(e)}')


# ═══════════════════════════════════════════════════════════
#  GET /api/faces  —  查询人脸库
# ═══════════════════════════════════════════════════════════

@router.get(
    '/api/faces',
    response_model=FaceListResponse,
    summary='查询人脸库',
    description='返回所有已注册人脸列表（不含 embedding）。',
)
async def list_faces():
    db = FaceDatabase.get_instance()
    faces = db.get_all_faces()
    return FaceListResponse(
        total=len(faces),
        faces=[FaceEntry(**f) for f in faces],
    )


# ═══════════════════════════════════════════════════════════
#  DELETE /api/faces/{face_id}  —  删除人脸
# ═══════════════════════════════════════════════════════════

@router.delete(
    '/api/faces/{face_id}',
    response_model=MessageResponse,
    responses={
        200: {'description': '删除成功'},
        404: {'model': ErrorResponse, 'description': '人脸不存在'},
    },
    summary='删除指定人脸',
    description='从数据库中删除指定 ID 的人脸记录。',
)
async def delete_face(face_id: str):
    db = FaceDatabase.get_instance()
    ok = db.delete_face(face_id)
    if not ok:
        raise HTTPException(status_code=404, detail=f'人脸 {face_id} 不存在')
    return MessageResponse(message=f'已删除 {face_id}')


# ═══════════════════════════════════════════════════════════
#  POST /api/reset  —  重置数据库
# ═══════════════════════════════════════════════════════════

@router.post(
    '/api/reset',
    response_model=MessageResponse,
    summary='重置人脸数据库',
    description='清空所有人脸数据，恢复初始状态。',
)
async def reset_database():
    db = FaceDatabase.get_instance()
    db.reset()
    return MessageResponse(message='数据库已重置')


# ═══════════════════════════════════════════════════════════
#  GET /api/health  —  健康检查
# ═══════════════════════════════════════════════════════════

@router.get(
    '/api/health',
    response_model=HealthResponse,
    summary='健康检查',
    description='查询服务运行状态。',
)
async def health():
    db = FaceDatabase.get_instance()
    stats = db.stats()
    return HealthResponse(
        status='ok',
        model_loaded=True,
        db_total=stats['total'],
    )
