# POST /api/reset

Clears all registered face data and restores the face database to its initial state.

## Request

```http
POST /api/reset
```

No request body.

## Response 200

```json
{
  "message": "数据库已重置"
}
```

## Notes

- This operation removes all registered face records.
- Use this endpoint carefully during testing and debugging.

## cURL Example

```bash
curl -X POST "http://101.36.121.223:8000/api/reset"
```
