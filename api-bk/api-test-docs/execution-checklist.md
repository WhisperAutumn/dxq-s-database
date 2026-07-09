# 接口测试执行清单

## 本次执行概况

| 项目 | 内容 |
|---|---|
| 执行日期 | 2026-07-09 |
| 执行环境 | `http://101.36.121.223:8000` |
| 全量执行命令 | `pytest api-bk\api-tests -q --run-upload --run-mutating --api-test-image D:\dxq\tmp-api-test\sample.jpg` |
| 全量执行结果 | 10 passed, 2 failed |
| 失败用例 | `test_reset_database_contract`、`test_upload_query_delete_flow` |
| 失败原因 | `POST /api/reset` 返回 HTTP 500，预期 HTTP 200 |

补充验证：

| 验证项 | 结果 | 说明 |
|---|---|---|
| `POST /api/reset` 手动复测 | 失败 | 返回 HTTP 500；随后 `GET /api/health` 返回 200，`db_total=0`，`GET /api/faces` 返回 `total=0` |
| 有效 jpg 上传 | 通过 | 使用数据集样例图片执行，上传接口返回 200 |
| 有效 png 上传 | 通过 | 将可识别人脸的 jpg 样例转为 png 后执行，上传接口返回 200 |
| 上传后查询人脸库 | 通过 | 上传样例产生 `Face001`，`GET /api/faces` 返回 `total=1` 且包含该 ID |
| 删除存在的人脸 ID | 通过 | `DELETE /api/faces/Face001` 返回 200，删除后列表不再包含该 ID |
| 测试数据清理 | 通过 | 删除补测产生的 `Face002`，最终 `GET /api/faces` 返回 `total=0` |

结论：除 `/api/reset` 状态码不符合预期外，其余已覆盖用例均通过。`/api/reset` 虽然执行后库状态为空，但接口返回 500，仍按失败记录。

| 编号 | 接口 | 用例 | 结果 | 备注 |
|---|---|---|---|---|
| ROOT-001 | `GET /` | 获取服务元信息 | 通过 | 自动化执行通过，返回 200，服务元信息字段符合预期 |
| HEALTH-001 | `GET /api/health` | 健康检查成功 | 通过 | 自动化执行通过，返回 200，`status/model_loaded/db_total` 字段符合预期 |
| RESET-001 | `POST /api/reset` | 重置数据库成功 | 失败 | 自动化和手动复测均返回 500，预期 200；复测后库状态为空 |
| FACES-001 | `GET /api/faces` | 查询空人脸库 | 通过 | 手动复测返回 200，`total=0`，`faces=[]` |
| UPLOAD-001 | `POST /api/upload` | 上传有效 jpg 图片 | 通过 | 使用数据集 jpg 样例上传，返回 200 |
| UPLOAD-002 | `POST /api/upload` | 上传有效 png 图片 | 通过 | 使用转换后的 png 样例上传，返回 200 |
| UPLOAD-003 | `POST /api/upload` | 上传不支持的文件类型 | 通过 | 自动化执行通过，返回 400 |
| UPLOAD-004 | `POST /api/upload` | 上传空文件 | 通过 | 自动化执行通过，返回 400 |
| UPLOAD-005 | `POST /api/upload` | 上传损坏图片 | 通过 | 自动化执行通过，返回 400 |
| UPLOAD-006 | `POST /api/upload` | 上传超过 10MB 文件 | 通过 | 自动化执行通过，返回 400 |
| FACES-002 | `GET /api/faces` | 上传后查询人脸库 | 通过 | 上传样例产生 `Face001`，查询返回 `total=1` 且包含该 ID |
| DELETE-001 | `DELETE /api/faces/{face_id}` | 删除存在的人脸 ID | 通过 | 删除 `Face001` 返回 200，删除后查询不到该 ID |
| DELETE-002 | `DELETE /api/faces/{face_id}` | 删除不存在的人脸 ID | 通过 | 自动化执行通过，删除 `Face999999999` 返回 404 |
| RESET-002 | `POST /api/reset` | 重复重置数据库 | 失败 | 全量流程中再次调用 reset 仍返回 500，预期 200 |
| HEALTH-002 | `GET /api/health` | 重置后健康检查 | 通过 | reset 返回 500 后复测健康检查返回 200，`db_total=0` |
