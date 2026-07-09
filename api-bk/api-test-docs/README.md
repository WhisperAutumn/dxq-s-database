# 后端接口测试文档

本文档基于 `api-bk/api-docs` 中的接口文档生成，用于后端接口联调、手工测试和后续自动化测试用例设计。

## 测试对象

Base URL:

```text
http://101.36.121.223:8000
```

Swagger 文档:

```text
/docs
```

## 文档目录

- [测试计划](./test-plan.md)
- [测试报告](./test-report.md)
- [执行清单](./execution-checklist.md)
- [GET / 测试用例](./root-test.md)
- [POST /api/upload 测试用例](./upload-test.md)
- [GET /api/faces 测试用例](./faces-list-test.md)
- [DELETE /api/faces/{face_id} 测试用例](./faces-delete-test.md)
- [POST /api/reset 测试用例](./reset-test.md)
- [GET /api/health 测试用例](./health-test.md)

## 接口范围

| 方法 | 路径 | 测试重点 |
|---|---|---|
| GET | `/` | 服务元信息是否返回正常 |
| POST | `/api/upload` | 文件上传、格式校验、人脸检测返回结构、异常处理 |
| GET | `/api/faces` | 人脸库列表结构和数量是否正确 |
| DELETE | `/api/faces/{face_id}` | 删除存在/不存在的人脸 ID |
| POST | `/api/reset` | 清空人脸库、重复重置 |
| GET | `/api/health` | 服务状态、模型状态、人脸库数量 |
