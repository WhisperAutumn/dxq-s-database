# DELETE /api/faces/{face_id}

Deletes a registered face by ID.

## Request

```http
DELETE /api/faces/{face_id}
```

## Path Parameters

| Name | Type | Required | Description |
|---|---|---|---|
| `face_id` | string | Yes | Face ID to delete, for example `Face001`. |

## Response 200

```json
{
  "message": "已删除 Face001"
}
```

## Error Responses

### 404

Returned when the face ID does not exist.

```json
{
  "detail": "人脸 Face001 不存在"
}
```

## cURL Example

```bash
curl -X DELETE "http://101.36.121.223:8000/api/faces/Face001"
```
