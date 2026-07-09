"""
推理引擎模块 —— 封装 InsightFace 模型加载、人脸检测、识别、座位分配。

从 face_db.py 提取核心逻辑，封装为 FaceEngine 类，支持单例复用。
"""

import cv2
import numpy as np
from insightface.app import FaceAnalysis
import logging

logger = logging.getLogger(__name__)

# ─── 可调参数 ─────────────────────────────────────────────
SIMILARITY_THRESHOLD = 0.35   # 人脸匹配余弦相似度阈值
DET_THRESHOLD = 0.3           # 检测阈值（偏低以召回极端 case）
DEDUP_THRESHOLD = 0.9         # 同图多版本去重阈值
DET_SIZE = (640, 640)         # 检测输入分辨率


class FaceEngine:
    """
    人脸检测与识别引擎（单例）。

    使用方式：
        engine = FaceEngine.get_instance()
        result = engine.process_image(image_bytes_or_ndarray, known_faces)
    """

    _instance = None

    # ── 座位中文映射 ──
    SEAT_CN = {
        'master_driver':    '主驾',
        'co_driver':        '副驾',
        'posterior_left':   '后排左',
        'posterior_middle': '后排中',
        'posterior_right':  '后排右',
        'unknown':          '未知',
    }

    # ── 前排标签（按 x 坐标从左到右）──
    _FRONT_LABELS = ['co_driver', 'master_driver']
    # ── 后排标签（按 x 坐标从左到右）──
    _REAR_LABELS  = ['posterior_left', 'posterior_middle', 'posterior_right']

    @classmethod
    def get_instance(cls):
        """获取单例实例。若未初始化则自动加载模型。"""
        if cls._instance is None:
            cls._instance = cls()
            cls._instance._init_model()
        return cls._instance

    def _init_model(self):
        """初始化 InsightFace 模型（首次调用时执行，耗时较长）。"""
        logger.info('正在加载 InsightFace buffalo_l 模型...')
        self._app = FaceAnalysis(name='buffalo_l')
        self._app.prepare(ctx_id=-1, det_size=DET_SIZE)
        self._app.det_model.det_thresh = DET_THRESHOLD
        logger.info('模型加载完成')

    # ══════════════════════════════════════════════════════════
    #  公开接口
    # ══════════════════════════════════════════════════════════

    def process_image(self, img: np.ndarray, known_faces: list[dict]) -> dict:
        """
        处理一张图片，返回完整的检测 + 识别 + 座位分配结果。

        Args:
            img:         BGR 格式的 numpy 图像数组
            known_faces: 已知人脸列表，每项格式 {"id": "Face001", "embedding": ndarray}

        Returns:
            {
                "total_faces":   int,          # 检测到的人脸总数
                "recognized":    int,          # 已识别（匹配成功）数量
                "new_registered": int,         # 新注册数量
                "faces": [                     # 每张脸的详细信息
                    {
                        "face_id":    "Face001",
                        "is_new":     false,
                        "similarity": 85.2,
                        "seat":       "master_driver",
                        "seat_cn":    "主驾",
                        "gender":     1,
                        "age":        28,
                        "bbox":       [x1, y1, x2, y2]
                    }
                ],
                "annotated_image": "base64..."  # 标注后的 JPEG base64
            }
        """
        img_h, img_w = img.shape[:2]

        # 1. 多版本预处理 + 检测 + 去重合并
        all_faces = self._detect_with_augmentation(img)

        # 2. 座位分配
        face_boxes = [f['bbox'] for f in all_faces]
        seat_map = self._assign_seats(face_boxes, img_h, img_w)

        # 3. 识别/注册
        face_results = []
        recognized_count = 0
        new_count = 0

        for face in all_faces:
            emb = face['embedding']
            face_id, score = self._recognize(emb, known_faces)

            is_new = (face_id is None)
            if is_new:
                face_id = f'Face{len(known_faces) + new_count + 1:03d}'
                new_count += 1
                # 注册：追加到 known_faces（仅在内存中，持久化由 db 层负责）
                known_faces.append({'id': face_id, 'embedding': emb})
            else:
                recognized_count += 1

            # 找最近座位
            cx = (face['bbox'][0] + face['bbox'][2]) / 2
            cy = (face['bbox'][1] + face['bbox'][3]) / 2
            nearest_seat = self._nearest_seat(cx, cy, seat_map)

            face_results.append({
                'face_id':    face_id,
                'is_new':     bool(is_new),
                'similarity': round(float(score) * 100, 1) if not is_new else 0.0,
                'seat':       nearest_seat,
                'seat_cn':    self.SEAT_CN.get(nearest_seat, nearest_seat),
                'gender':     int(face.get('gender', 0)),
                'age':        int(face.get('age', 0)),
                'bbox':       [round(float(v), 1) for v in face['bbox']],
            })

        # 4. 可视化标注
        annotated = self._draw_annotations(img, face_results)
        annotated_b64 = self._img_to_base64(annotated)

        return {
            'total_faces':    len(face_results),
            'recognized':     recognized_count,
            'new_registered': new_count,
            'faces':          face_results,
            'annotated_image': annotated_b64,
        }

    # ══════════════════════════════════════════════════════════
    #  内部方法
    # ══════════════════════════════════════════════════════════

    def _detect_with_augmentation(self, img: np.ndarray) -> list:
        """
        三路预处理检测 + embedding 去重合并。

        版本0：原图
        版本1：CLAHE（低光照增强）
        版本2：伽马校正 γ=0.6（强光/过曝补偿）
        """
        versions = [img]

        # CLAHE
        try:
            lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=3, tileGridSize=(8, 8))
            l_enhanced = clahe.apply(l)
            enhanced = cv2.merge([l_enhanced, a, b])
            versions.append(cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR))
        except Exception:
            pass  # CLAHE 失败则跳过

        # 伽马校正
        try:
            gamma = np.power(img.astype(np.float32) / 255.0, 0.6) * 255
            versions.append(gamma.astype(np.uint8))
        except Exception:
            pass

        all_faces = []
        seen_embs = []

        for ver in versions:
            faces = self._app.get(ver)
            for face in faces:
                emb = face['embedding']
                # embedding 去重：与已有人脸余弦 > DEDUP_THRESHOLD 则跳过
                dup = False
                for seen in seen_embs:
                    cos_sim = np.dot(emb, seen) / (
                        np.linalg.norm(emb) * np.linalg.norm(seen) + 1e-8
                    )
                    if cos_sim > DEDUP_THRESHOLD:
                        dup = True
                        break
                if not dup:
                    seen_embs.append(emb)
                    all_faces.append(face)

        return all_faces

    def _recognize(self, embedding: np.ndarray, known_faces: list[dict]) -> tuple:
        """
        在已知人脸库中匹配。

        Returns:
            (face_id, score) — face_id 为 None 表示未匹配（需注册）
        """
        best_id = None
        best_score = 0.0
        for item in known_faces:
            score = float(
                np.dot(embedding, item['embedding']) /
                (np.linalg.norm(embedding) * np.linalg.norm(item['embedding']) + 1e-8)
            )
            if score > best_score:
                best_score = score
                best_id = item['id']

        if best_score >= SIMILARITY_THRESHOLD:
            return best_id, best_score
        return None, best_score

    def _assign_seats(self, face_boxes: list, img_h: int, img_w: int) -> dict:
        """
        根据 bbox 中心坐标推断车内座位。

        返回 {(cx, cy): seat_label}
        """
        if len(face_boxes) == 0:
            return {}

        centers = []
        for box in face_boxes:
            cx = (box[0] + box[2]) / 2
            cy = (box[1] + box[3]) / 2
            centers.append((cx, cy))

        # 按 y 从大到小排序（图片下方 = 前排，y 越大越靠近图片底部）
        centers.sort(key=lambda c: c[1], reverse=True)

        result = {}

        if len(centers) <= 2:
            front = centers
            rear = []
        else:
            # 按 y 坐标最大 gap 分割前后排
            gaps = [
                (centers[i][1] - centers[i + 1][1], i)
                for i in range(len(centers) - 1)
            ]
            max_gap_idx = max(gaps, key=lambda g: g[0])[1]
            front = centers[:max_gap_idx + 1]
            rear  = centers[max_gap_idx + 1:]

        # 前排按 x 排序（图片右侧 = 主驾）
        front.sort(key=lambda c: c[0])
        for i, (cx, cy) in enumerate(front):
            label = self._FRONT_LABELS[i] if i < len(self._FRONT_LABELS) else f'front_{i}'
            result[(cx, cy)] = label

        # 后排按 x 排序
        rear.sort(key=lambda c: c[0])
        for i, (cx, cy) in enumerate(rear):
            label = self._REAR_LABELS[i] if i < len(self._REAR_LABELS) else f'posterior_{i}'
            result[(cx, cy)] = label

        return result

    def _nearest_seat(self, cx: float, cy: float, seat_map: dict) -> str:
        """找与 (cx, cy) 最近的座位名。"""
        best = 'unknown'
        best_dist = float('inf')
        for (scx, scy), label in seat_map.items():
            d = (scx - cx) ** 2 + (scy - cy) ** 2
            if d < best_dist:
                best_dist = d
                best = label
        return best

    # ── 可视化 ──

    def _draw_annotations(self, img: np.ndarray, faces: list[dict]) -> np.ndarray:
        """在原图上绘制人脸框和标注信息，返回标注后的图像（副本）。"""
        out = img.copy()

        for f in faces:
            x1, y1, x2, y2 = [int(v) for v in f['bbox']]

            # 绿色 = 已识别，红色 = 新注册
            color = (0, 255, 0) if not f['is_new'] else (0, 0, 255)

            cv2.rectangle(out, (x1, y1), (x2, y2), color, 2)

            # 第一行：ID + 座位 + 相似度
            label1 = f"{f['face_id']} {f['seat_cn']}"
            if not f['is_new']:
                label1 += f" {f['similarity']:.0f}%"
            cv2.putText(out, label1, (x1, y1 - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

            # 第二行：性别 + 年龄
            gender_str = 'M' if f['gender'] == 1 else 'F'
            label2 = f"{gender_str} {f['age']}"
            cv2.putText(out, label2, (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)

        return out

    # ── 工具 ──

    @staticmethod
    def _img_to_base64(img: np.ndarray) -> str:
        """将 numpy 图像编码为 JPEG base64 字符串。"""
        import base64
        _, buf = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 85])
        return base64.b64encode(buf).decode('utf-8')
