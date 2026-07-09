# GET /api/health

Returns backend service health and face database statistics.

## Request

```http
GET /api/health
```

No request body.

## Response 200

```json
{
  "status": "ok",
  "model_loaded": true,
  "db_total": 3
}
```

## Response Fields

| Field | Type | Description |
|---|---|---|
| `status` | string | Service status. Expected value: `ok`. |
| `model_loaded` | boolean | Whether the face model is loaded. |
| `db_total` | number | Total face records in the database. |

## cURL Example

```bash
curl "http://101.36.121.223:8000/api/health"
```
