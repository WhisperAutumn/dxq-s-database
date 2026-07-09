# POST /api/upload 测试用例

## UPLOAD-001 上传有效 jpg 图片

| 项目 | 内容 |
|---|---|
| 优先级 | P0 |
| 请求方法 | `POST` |
| 请求路径 | `/api/upload` |
| Content-Type | `multipart/form-data` |
| 前置条件 | 后端服务已启动，准备一张小于 10MB 的 jpg 图片 |

### 请求

```bash
curl -X POST "http://101.36.121.223:8000/api/upload" \
  -F "file=@sample.jpg"
```

### 预期结果

- HTTP 状态码为 `200`。
- 响应包含：
  - `total_faces`
  - `recognized`
  - `new_registered`
  - `faces`
  - `annotated_image`
- `total_faces`、`recognized`、`new_registered` 为数字。
- `faces` 为数组。
- `annotated_image` 为非空 base64 字符串。
- 若 `faces` 不为空，每个对象应包含：
  - `face_id`
  - `is_new`
  - `similarity`
  - `seat`
  - `seat_cn`
  - `gender`
  - `age`
  - `bbox`

## UPLOAD-002 上传有效 png 图片

| 项目 | 内容 |
|---|---|
| 优先级 | P1 |
| 请求方法 | `POST` |
| 请求路径 | `/api/upload` |
| Content-Type | `multipart/form-data` |
| 前置条件 | 准备一张小于 10MB 的 png 图片 |

### 请求

```bash
curl -X POST "http://101.36.121.223:8000/api/upload" \
  -F "file=@sample.png"
```

### 预期结果

- HTTP 状态码为 `200`。
- 返回结构与 UPLOAD-001 一致。

## UPLOAD-003 上传不支持的文件类型

| 项目 | 内容 |
|---|---|
| 优先级 | P0 |
| 请求方法 | `POST` |
| 请求路径 | `/api/upload` |
| 前置条件 | 准备一个 txt、pdf 或其他非支持格式文件 |

### 请求

```bash
curl -X POST "http://101.36.121.223:8000/api/upload" \
  -F "file=@sample.txt;type=text/plain"
```

### 预期结果

- HTTP 状态码为 `400`。
- 响应包含 `detail` 字段。
- `detail` 中说明文件格式不支持。

### 示例响应

```json
{
  "detail": "不支持的文件格式: text/plain，仅支持 jpg/png/webp/bmp"
}
```

## UPLOAD-004 上传空文件

| 项目 | 内容 |
|---|---|
| 优先级 | P0 |
| 请求方法 | `POST` |
| 请求路径 | `/api/upload` |
| 前置条件 | 准备一个 0 字节文件 |

### 预期结果

- HTTP 状态码为 `400`。
- 响应包含 `detail` 字段。
- `detail` 为文件为空相关提示。

### 示例响应

```json
{
  "detail": "文件为空"
}
```

## UPLOAD-005 上传损坏图片

| 项目 | 内容 |
|---|---|
| 优先级 | P1 |
| 请求方法 | `POST` |
| 请求路径 | `/api/upload` |
| 前置条件 | 准备一个扩展名为 jpg/png 但无法解码的损坏图片 |

### 预期结果

- HTTP 状态码为 `400`。
- 响应包含 `detail` 字段。
- `detail` 中说明无法解码图片。

## UPLOAD-006 上传超过 10MB 文件

| 项目 | 内容 |
|---|---|
| 优先级 | P1 |
| 请求方法 | `POST` |
| 请求路径 | `/api/upload` |
| 前置条件 | 准备一个大于 10MB 的图片文件 |

### 预期结果

- HTTP 状态码为 `400`。
- 响应包含 `detail` 字段。
- `detail` 中说明文件过大。

## UPLOAD-007 缺少 file 字段

| 项目 | 内容 |
|---|---|
| 优先级 | P1 |
| 请求方法 | `POST` |
| 请求路径 | `/api/upload` |
| 前置条件 | 不传 `file` 字段 |

### 请求

```bash
curl -X POST "http://101.36.121.223:8000/api/upload"
```

### 预期结果

- HTTP 状态码为 `422`。
- 响应包含参数校验错误信息。

## UPLOAD-008 连续上传同一张图片

| 项目 | 内容 |
|---|---|
| 优先级 | P2 |
| 请求方法 | `POST` |
| 请求路径 | `/api/upload` |
| 前置条件 | 准备一张可检测出人脸的有效图片 |

### 预期结果

- 第一次上传返回 `200`。
- 第二次上传返回 `200`。
- 第二次上传中已注册人脸应优先被识别，`recognized` 可能增加。
- 服务不应重复异常注册同一张已知人脸。
