# 接口测试执行清单

| 编号 | 接口 | 用例 | 结果 | 备注 |
|---|---|---|---|---|
| ROOT-001 | `GET /` | 获取服务元信息 | 待测 |  |
| HEALTH-001 | `GET /api/health` | 健康检查成功 | 待测 |  |
| RESET-001 | `POST /api/reset` | 重置数据库成功 | 待测 | 会清空测试数据 |
| FACES-001 | `GET /api/faces` | 查询空人脸库 | 待测 | 重置后执行 |
| UPLOAD-001 | `POST /api/upload` | 上传有效 jpg 图片 | 待测 | 需要有效测试图片 |
| UPLOAD-002 | `POST /api/upload` | 上传有效 png 图片 | 待测 |  |
| UPLOAD-003 | `POST /api/upload` | 上传不支持的文件类型 | 待测 | 预期 400 |
| UPLOAD-004 | `POST /api/upload` | 上传空文件 | 待测 | 预期 400 |
| UPLOAD-005 | `POST /api/upload` | 上传损坏图片 | 待测 | 预期 400 |
| UPLOAD-006 | `POST /api/upload` | 上传超过 10MB 文件 | 待测 | 预期 400 |
| FACES-002 | `GET /api/faces` | 上传后查询人脸库 | 待测 |  |
| DELETE-001 | `DELETE /api/faces/{face_id}` | 删除存在的人脸 ID | 待测 |  |
| DELETE-002 | `DELETE /api/faces/{face_id}` | 删除不存在的人脸 ID | 待测 | 预期 404 |
| RESET-002 | `POST /api/reset` | 重复重置数据库 | 待测 |  |
| HEALTH-002 | `GET /api/health` | 重置后健康检查 | 待测 | `db_total` 应为 0 |
