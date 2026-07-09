# DELETE /api/faces/{face_id} 测试用例

## DELETE-001 删除存在的人脸 ID

| 项目 | 内容 |
|---|---|
| 优先级 | P0 |
| 请求方法 | `DELETE` |
| 请求路径 | `/api/faces/{face_id}` |
| 前置条件 | 已通过 `GET /api/faces` 获取一个真实存在的 `face_id` |

### 请求

```bash
curl -X DELETE "http://101.36.121.223:8000/api/faces/Face001"
```

### 预期结果

- HTTP 状态码为 `200`。
- 响应包含 `message` 字段。
- `message` 中包含被删除的 `face_id`。
- 再次执行 `GET /api/faces`，该 `face_id` 不再出现。

### 示例响应

```json
{
  "message": "已删除 Face001"
}
```

## DELETE-002 删除不存在的人脸 ID

| 项目 | 内容 |
|---|---|
| 优先级 | P1 |
| 请求方法 | `DELETE` |
| 请求路径 | `/api/faces/{face_id}` |
| 前置条件 | 使用一个不存在的 `face_id`，例如 `Face999999` |

### 请求

```bash
curl -X DELETE "http://101.36.121.223:8000/api/faces/Face999999"
```

### 预期结果

- HTTP 状态码为 `404`。
- 响应包含 `detail` 字段。
- `detail` 中说明该人脸不存在。

### 示例响应

```json
{
  "detail": "人脸 Face999999 不存在"
}
```

## DELETE-003 删除特殊字符 ID

| 项目 | 内容 |
|---|---|
| 优先级 | P2 |
| 请求方法 | `DELETE` |
| 请求路径 | `/api/faces/{face_id}` |
| 前置条件 | 使用不存在且包含特殊字符的 ID |

### 预期结果

- 服务不应崩溃。
- 如果 ID 不存在，返回 `404`。
- 响应体应包含 `detail` 字段。
