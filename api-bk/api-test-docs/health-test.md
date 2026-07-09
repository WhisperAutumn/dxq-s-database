# GET /api/health 测试用例

## HEALTH-001 健康检查成功

| 项目 | 内容 |
|---|---|
| 优先级 | P0 |
| 请求方法 | `GET` |
| 请求路径 | `/api/health` |
| 前置条件 | 后端服务已启动 |

### 请求

```bash
curl "http://101.36.121.223:8000/api/health"
```

### 预期结果

- HTTP 状态码为 `200`。
- `status` 为 `ok`。
- `model_loaded` 为布尔值。
- `db_total` 为数字，且大于等于 `0`。

### 示例响应

```json
{
  "status": "ok",
  "model_loaded": true,
  "db_total": 0
}
```

## HEALTH-002 重置后健康检查

| 项目 | 内容 |
|---|---|
| 优先级 | P1 |
| 请求方法 | `GET` |
| 请求路径 | `/api/health` |
| 前置条件 | 已执行 `POST /api/reset` |

### 预期结果

- HTTP 状态码为 `200`。
- `status` 为 `ok`。
- `db_total` 为 `0`。
