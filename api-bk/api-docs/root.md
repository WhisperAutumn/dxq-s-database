# GET /

Returns basic service metadata.

## Request

```http
GET /
```

No request body.

## Response 200

```json
{
  "service": "多人脸采集素材自动化清洗 API",
  "version": "1.0.0",
  "docs": "/docs"
}
```

## Notes

- This endpoint is useful for a quick service reachability check.
- Detailed interactive API documentation is exposed by FastAPI at `/docs`.
