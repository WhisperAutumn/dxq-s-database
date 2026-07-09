# POST /api/reset 测试用例

## RESET-001 重置数据库成功

| 项目 | 内容 |
|---|---|
| 优先级 | P0 |
| 请求方法 | `POST` |
| 请求路径 | `/api/reset` |
| 前置条件 | 后端服务已启动，当前为可清空的测试环境 |

### 请求

```bash
curl -X POST "http://101.36.121.223:8000/api/reset"
```

### 预期结果

- HTTP 状态码为 `200`。
- 响应包含 `message` 字段。
- 后续执行 `GET /api/faces` 时，`total` 为 `0`。

### 示例响应

```json
{
  "message": "数据库已重置"
}
```

## RESET-002 重复重置数据库

| 项目 | 内容 |
|---|---|
| 优先级 | P1 |
| 请求方法 | `POST` |
| 请求路径 | `/api/reset` |
| 前置条件 | 已执行过一次 `POST /api/reset` |

### 预期结果

- HTTP 状态码为 `200`。
- 响应包含 `message` 字段。
- 数据库仍为空，`GET /api/faces` 返回 `total = 0`。

## 注意事项

`POST /api/reset` 会清空全部已注册人脸数据，只应在测试环境或确认可清空的数据环境中执行。
