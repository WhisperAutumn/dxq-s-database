# POST /api/upload

Uploads one image and runs face detection, recognition, seat assignment, and image annotation.

## Request

```http
POST /api/upload
Content-Type: multipart/form-data
```

## Form Data

| Field | Type | Required | Description |
|---|---|---|---|
| `file` | file | Yes | Image file. Supported formats: jpg, png, webp, bmp. |

## Limits

- Max file size: `10MB`
- Supported content types:
  - `image/jpeg`
  - `image/png`
  - `image/webp`
  - `image/bmp`

## Response 200

```json
{
  "total_faces": 2,
  "recognized": 1,
  "new_registered": 1,
  "faces": [
    {
      "face_id": "Face001",
      "is_new": false,
      "similarity": 95.4,
      "seat": "master_driver",
      "seat_cn": "主驾",
      "gender": 1,
      "age": 32,
      "bbox": [120.5, 80.0, 210.2, 190.8]
    }
  ],
  "annotated_image": "<jpeg-base64>"
}
```

## Response Fields

| Field | Type | Description |
|---|---|---|
| `total_faces` | number | Total detected face count. |
| `recognized` | number | Count of faces matched to existing records. |
| `new_registered` | number | Count of newly registered faces. |
| `faces` | array | Face detail list. |
| `annotated_image` | string | Annotated JPEG image encoded as base64. |

## Face Object

| Field | Type | Description |
|---|---|---|
| `face_id` | string | Face ID, for example `Face001`. |
| `is_new` | boolean | Whether the face was newly registered. |
| `similarity` | number | Match similarity, from `0.0` to `100.0`. New faces use `0`. |
| `seat` | string | Seat label in English, for example `master_driver`. |
| `seat_cn` | string | Seat label in Chinese, for example `主驾`. |
| `gender` | number | Gender, `1` means male and `0` means female. |
| `age` | number | Estimated age. |
| `bbox` | number[] | Face box coordinates: `[x1, y1, x2, y2]`. |

## Error Responses

### 400

Invalid file type, empty file, oversized file, or image decode failure.

```json
{
  "detail": "error message"
}
```

### 500

Internal detection or processing error.

```json
{
  "detail": "检测失败: error message"
}
```

## WeChat Mini Program Example

```js
wx.uploadFile({
  url: `${baseUrl}/api/upload`,
  filePath,
  name: 'file',
  success(res) {
    const data = JSON.parse(res.data)
    console.log(data)
  }
})
```

## cURL Example

```bash
curl -X POST "http://101.36.121.223:8000/api/upload" \
  -F "file=@sample.jpg"
```
