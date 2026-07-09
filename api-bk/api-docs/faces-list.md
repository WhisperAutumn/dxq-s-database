# GET /api/faces

Returns all registered face records. Embedding vectors are not included.

## Request

```http
GET /api/faces
```

No request body.

## Response 200

```json
{
  "total": 2,
  "faces": [
    {
      "id": "Face001",
      "created_at": "2026-07-09T10:30:00"
    },
    {
      "id": "Face002",
      "created_at": "2026-07-09T10:35:00"
    }
  ]
}
```

## Response Fields

| Field | Type | Description |
|---|---|---|
| `total` | number | Total registered face count. |
| `faces` | array | Registered face list. |

## Face Entry

| Field | Type | Description |
|---|---|---|
| `id` | string | Face ID. |
| `created_at` | string | Registration time in ISO 8601 format. |

## cURL Example

```bash
curl "http://101.36.121.223:8000/api/faces"
```
