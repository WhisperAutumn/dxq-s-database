import base64
import mimetypes
import os
from pathlib import Path

import pytest
import requests


TRUE_VALUES = {"1", "true", "yes", "on"}

TINY_PNG_BASE64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8"
    "/x8AAwMCAO+/p9sAAAAASUVORK5CYII="
)


def _env_bool(name: str) -> bool:
    return os.getenv(name, "").strip().lower() in TRUE_VALUES


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if not value:
        return default
    try:
        return float(value)
    except ValueError:
        return default


def pytest_addoption(parser):
    group = parser.getgroup("backend-api")
    group.addoption(
        "--api-base-url",
        action="store",
        default=os.getenv("API_BASE_URL", "http://101.36.121.223:8000"),
        help="Backend API base URL.",
    )
    group.addoption(
        "--api-test-image",
        action="store",
        default=os.getenv("API_TEST_IMAGE"),
        help="Optional image file path for upload tests.",
    )
    group.addoption(
        "--request-timeout",
        action="store",
        type=float,
        default=_env_float("API_REQUEST_TIMEOUT", 15.0),
        help="HTTP request timeout in seconds.",
    )
    group.addoption(
        "--run-upload",
        action="store_true",
        default=_env_bool("API_RUN_UPLOAD"),
        help="Run tests that call POST /api/upload.",
    )
    group.addoption(
        "--run-mutating",
        action="store_true",
        default=_env_bool("API_RUN_MUTATING"),
        help="Run tests that mutate or reset the face database.",
    )


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "upload: tests that call POST /api/upload"
    )
    config.addinivalue_line(
        "markers", "destructive: tests that mutate/reset face database data"
    )


def pytest_collection_modifyitems(config, items):
    skip_upload = pytest.mark.skip(
        reason="upload tests are disabled; pass --run-upload to enable"
    )
    skip_destructive = pytest.mark.skip(
        reason="destructive tests are disabled; pass --run-mutating to enable"
    )

    run_upload = config.getoption("--run-upload")
    run_mutating = config.getoption("--run-mutating")

    for item in items:
        if "upload" in item.keywords and not run_upload:
            item.add_marker(skip_upload)
        if "destructive" in item.keywords and not run_mutating:
            item.add_marker(skip_destructive)


@pytest.fixture(scope="session")
def api_base_url(pytestconfig) -> str:
    return pytestconfig.getoption("--api-base-url").rstrip("/")


@pytest.fixture(scope="session")
def request_timeout(pytestconfig) -> float:
    return pytestconfig.getoption("--request-timeout")


@pytest.fixture(scope="session")
def api_url(api_base_url):
    def build(path: str) -> str:
        return f"{api_base_url}/{path.lstrip('/')}"

    return build


@pytest.fixture(scope="session")
def api_session(api_base_url, request_timeout):
    session = requests.Session()
    try:
        session.get(f"{api_base_url}/", timeout=request_timeout)
    except requests.RequestException as exc:
        pytest.skip(f"backend API is not reachable at {api_base_url}: {exc}")
    return session


@pytest.fixture
def tiny_png_path(tmp_path) -> Path:
    image_path = tmp_path / "tiny.png"
    image_path.write_bytes(base64.b64decode(TINY_PNG_BASE64))
    return image_path


@pytest.fixture
def upload_image(pytestconfig, tiny_png_path):
    configured = pytestconfig.getoption("--api-test-image")
    if not configured:
        return tiny_png_path, "tiny.png", "image/png"

    image_path = Path(configured)
    if not image_path.exists():
        pytest.fail(f"API test image does not exist: {image_path}")
    if not image_path.is_file():
        pytest.fail(f"API test image is not a file: {image_path}")

    content_type = mimetypes.guess_type(str(image_path))[0] or "application/octet-stream"
    return image_path, image_path.name, content_type


def assert_json_object(response):
    content_type = response.headers.get("content-type", "")
    assert "application/json" in content_type
    data = response.json()
    assert isinstance(data, dict)
    return data


def assert_message_response(data):
    assert set(data.keys()) >= {"message"}
    assert isinstance(data["message"], str)
    assert data["message"]


def assert_error_response(data):
    assert set(data.keys()) >= {"detail"}
    assert data["detail"]


def assert_face_entry(data):
    assert set(data.keys()) >= {"id", "created_at"}
    assert isinstance(data["id"], str)
    assert isinstance(data["created_at"], str)


def assert_upload_response(data):
    required = {"total_faces", "recognized", "new_registered", "faces", "annotated_image"}
    assert set(data.keys()) >= required
    assert isinstance(data["total_faces"], int)
    assert isinstance(data["recognized"], int)
    assert isinstance(data["new_registered"], int)
    assert isinstance(data["faces"], list)
    assert isinstance(data["annotated_image"], str)
    assert data["annotated_image"]
    assert data["total_faces"] == len(data["faces"])

    for face in data["faces"]:
        assert_face_info(face)


def assert_face_info(face):
    required = {
        "face_id",
        "is_new",
        "similarity",
        "seat",
        "seat_cn",
        "gender",
        "age",
        "bbox",
    }
    assert set(face.keys()) >= required
    assert isinstance(face["face_id"], str)
    assert isinstance(face["is_new"], bool)
    assert isinstance(face["similarity"], (int, float))
    assert isinstance(face["seat"], str)
    assert isinstance(face["seat_cn"], str)
    assert isinstance(face["gender"], int)
    assert isinstance(face["age"], int)
    assert isinstance(face["bbox"], list)
    assert len(face["bbox"]) == 4
    assert all(isinstance(v, (int, float)) for v in face["bbox"])
