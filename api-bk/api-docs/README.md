# Backend API Docs

Base URL:

```text
http://101.36.121.223:8000
```

The backend is a FastAPI service. After starting it, the generated Swagger UI is also available at:

```text
/docs
```

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | Service metadata |
| POST | `/api/upload` | Upload one image and run face detection |
| GET | `/api/faces` | List registered faces |
| DELETE | `/api/faces/{face_id}` | Delete one registered face |
| POST | `/api/reset` | Reset the face database |
| GET | `/api/health` | Service health check |

## Files

- [GET /](./root.md)
- [POST /api/upload](./upload.md)
- [GET /api/faces](./faces-list.md)
- [DELETE /api/faces/{face_id}](./faces-delete.md)
- [POST /api/reset](./reset.md)
- [GET /api/health](./health.md)
