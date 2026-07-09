"""
Pydantic 数据模型 —— 请求/响应结构定义。
"""

from pydantic import BaseModel, Field


# ─── 人脸信息 ────────────────────────────────────────────

class FaceInfo(BaseModel):
    """单张人脸检测结果。"""
    face_id: str = Field(..., description='人脸 ID，如 Face001')
    is_new: bool = Field(..., description='是否新注册')
    similarity: float = Field(..., description='匹配相似度 (0.0~100.0)，新注册为 0')
    seat: str = Field(..., description='座位标签 (英文，如 master_driver)')
    seat_cn: str = Field(..., description='座位中文名（如 主驾）')
    gender: int = Field(..., description='性别：1=男，0=女')
    age: int = Field(..., description='估算年龄')
    bbox: list[float] = Field(..., description='人脸框 [x1, y1, x2, y2]')


# ─── 上传响应 ────────────────────────────────────────────

class UploadResponse(BaseModel):
    """POST /api/upload 返回值。"""
    total_faces: int = Field(..., description='检测到的人脸总数')
    recognized: int = Field(..., description='匹配成功数量')
    new_registered: int = Field(..., description='新注册数量')
    faces: list[FaceInfo] = Field(..., description='每张脸的详细信息')
    annotated_image: str = Field(..., description='标注后的 JPEG base64')


# ─── 人脸库列表 ──────────────────────────────────────────

class FaceEntry(BaseModel):
    """人脸库中一条记录。"""
    id: str = Field(..., description='人脸 ID')
    created_at: str = Field('', description='注册时间 (ISO 8601)')


class FaceListResponse(BaseModel):
    """GET /api/faces 返回值。"""
    total: int = Field(..., description='已注册人脸总数')
    faces: list[FaceEntry] = Field(..., description='人脸列表')


# ─── 通用 ────────────────────────────────────────────────

class MessageResponse(BaseModel):
    """通用消息响应（删除/重置等）。"""
    message: str = Field(..., description='操作结果描述')


class HealthResponse(BaseModel):
    """GET /api/health 返回值。"""
    status: str = Field('ok', description='服务状态')
    model_loaded: bool = Field(True, description='模型是否已加载')
    db_total: int = Field(0, description='数据库中的人脸数')


class ErrorResponse(BaseModel):
    """错误响应。"""
    detail: str = Field(..., description='错误描述')
