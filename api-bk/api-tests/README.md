# Backend API Pytest Cases

This directory contains executable pytest cases generated from `api-bk/api-test-docs`.

The tests are black-box API tests. They call a running backend service instead of importing backend modules directly.

## Install

```bash
pip install -r requirements.txt
```

## Run Safe Tests

Safe tests only read data or verify validation errors.

```bash
pytest D:\dxq\dxq-s-database\api-bk\api-tests
```

Default base URL:

```text
http://101.36.121.223:8000
```

Override it with:

```bash
pytest D:\dxq\dxq-s-database\api-bk\api-tests --api-base-url http://101.36.121.223:8000
```

or:

```bash
set API_BASE_URL=http://101.36.121.223:8000
pytest D:\dxq\dxq-s-database\api-bk\api-tests
```

## Run Upload Tests

Upload tests are skipped by default because they invoke the face model.

```bash
pytest D:\dxq\dxq-s-database\api-bk\api-tests --run-upload
```

By default, upload tests use a tiny generated PNG. To use a real test image:

```bash
pytest D:\dxq\dxq-s-database\api-bk\api-tests --run-upload --api-test-image D:\path\to\sample.jpg
```

## Run Mutating Tests

Mutating tests can reset the face database or delete records, so they are skipped by default.

```bash
pytest D:\dxq\dxq-s-database\api-bk\api-tests --run-mutating
```

Full flow with upload and data mutation:

```bash
pytest D:\dxq\dxq-s-database\api-bk\api-tests --run-upload --run-mutating --api-test-image D:\path\to\face.jpg
```

## Environment Variables

| Variable | Description |
|---|---|
| `API_BASE_URL` | Backend base URL. |
| `API_TEST_IMAGE` | Optional image path for upload tests. |
| `API_REQUEST_TIMEOUT` | Request timeout in seconds. Default: `15`. |
| `API_RUN_UPLOAD` | Set to `1`, `true`, `yes`, or `on` to enable upload tests. |
| `API_RUN_MUTATING` | Set to `1`, `true`, `yes`, or `on` to enable mutating tests. |
