"""
数据持久化模块 —— 线程安全的 pickle 数据库。

数据库结构：
    {
        "next_id": 4,          # 下一个自动分配的 ID 序号
        "faces": [
            {
                "id": "Face001",
                "embedding": ndarray(512,),
                "created_at": "2026-07-07T12:00:00"
            },
            ...
        ]
    }
"""

import os
import pickle
import threading
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'face_db.pkl')


class FaceDatabase:
    """线程安全的人脸数据库管理器（单例）。"""

    _instance = None
    _lock = threading.Lock()

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self._db_path = db_path
        self._data = {'next_id': 1, 'faces': []}
        self._load()

    @classmethod
    def get_instance(cls, db_path: str = None):
        if cls._instance is None:
            cls._instance = cls(db_path or DEFAULT_DB_PATH)
        return cls._instance

    # ═══════════════════════════════════════════════
    #  内部读写
    # ═══════════════════════════════════════════════

    def _load(self):
        """从磁盘加载数据库。"""
        if os.path.exists(self._db_path):
            try:
                with open(self._db_path, 'rb') as f:
                    self._data = pickle.load(f)
                logger.info(f'数据库已加载: {self._db_path} ({len(self._data.get("faces", []))} 人)')
            except Exception as e:
                logger.warning(f'数据库加载失败，使用空库: {e}')
                self._data = {'next_id': 1, 'faces': []}
        else:
            logger.info('数据库文件不存在，初始化空库')

    def _save(self):
        """持久化到磁盘（调用方必须持有锁）。"""
        try:
            tmp_path = self._db_path + '.tmp'
            with open(tmp_path, 'wb') as f:
                pickle.dump(self._data, f)
            os.replace(tmp_path, self._db_path)  # 原子替换，防写入中断损坏
        except Exception as e:
            logger.error(f'数据库保存失败: {e}')

    # ═══════════════════════════════════════════════
    #  公开接口（线程安全）
    # ═══════════════════════════════════════════════

    def get_all_faces(self) -> list[dict]:
        """
        获取所有已注册人脸（不含 embedding）。

        Returns:
            [{"id": "Face001", "created_at": "..."}, ...]
        """
        with self._lock:
            return [
                {'id': f['id'], 'created_at': f.get('created_at', '')}
                for f in self._data['faces']
            ]

    def get_embeddings(self) -> list[dict]:
        """
        获取所有人脸的 id + embedding（供引擎匹配使用）。

        Returns:
            [{"id": "Face001", "embedding": ndarray}, ...]
        """
        with self._lock:
            return [
                {'id': f['id'], 'embedding': f['embedding']}
                for f in self._data['faces']
            ]

    def add_face(self, face_id: str, embedding) -> dict:
        """
        注册一张新人脸。

        Returns: {"id": face_id, "created_at": "..."}
        """
        with self._lock:
            now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            entry = {
                'id': face_id,
                'embedding': embedding,
                'created_at': now,
            }
            self._data['faces'].append(entry)
            self._data['next_id'] = max(self._data['next_id'], int(face_id[4:]) + 1)
            self._save()
            return {'id': face_id, 'created_at': now}

    def delete_face(self, face_id: str) -> bool:
        """
        删除指定 ID 的人脸。

        Returns: True 删除成功，False 未找到
        """
        with self._lock:
            before = len(self._data['faces'])
            self._data['faces'] = [
                f for f in self._data['faces'] if f['id'] != face_id
            ]
            if len(self._data['faces']) == before:
                return False
            self._save()
            return True

    def reset(self):
        """重置数据库（清空所有人脸）。"""
        with self._lock:
            self._data = {'next_id': 1, 'faces': []}
            self._save()
        logger.info('数据库已重置')

    def stats(self) -> dict:
        """返回数据库统计。"""
        with self._lock:
            return {
                'total': len(self._data['faces']),
                'next_id': self._data['next_id'],
            }
