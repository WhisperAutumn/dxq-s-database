# GET /api/faces 测试用例

## FACES-001 查询空人脸库

| 项目 | 内容 |
|---|---|
| 优先级 | P0 |
| 请求方法 | `GET` |
| 请求路径 | `/api/faces` |
| 前置条件 | 已执行 `POST /api/reset` |

### 请求

```bash
curl "http://101.36.121.223:8000/api/faces"
```

### 预期结果

- HTTP 状态码为 `200`。
- `total` 为 `0`。
- `faces` 为数组。
- `faces.length` 为 `0`。

### 示例响应

```json
{
  "total": 0,
  "faces": []
}
```

## FACES-002 上传后查询人脸库

| 项目 | 内容 |
|---|---|
| 优先级 | P0 |
| 请求方法 | `GET` |
| 请求路径 | `/api/faces` |
| 前置条件 | 已成功执行至少一次 `POST /api/upload`，且识别到新人脸 |

### 预期结果

- HTTP 状态码为 `200`。
- `total` 大于等于 `1`。
- `faces` 为数组。
- `faces.length` 与 `total` 一致。
- `faces` 中每一项都包含：
  - `id`
  - `created_at`

### 示例响应

```json
{
  "total": 1,
  "faces": [
    {
      "id": "Face001",
      "created_at": "2026-07-09T10:30:00"
    }
  ]
}
```
