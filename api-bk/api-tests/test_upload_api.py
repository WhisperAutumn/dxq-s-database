import pytest

from conftest import assert_error_response, assert_json_object, assert_upload_response


def test_upload_requires_file(api_session, api_url, request_timeout):
    response = api_session.post(api_url("/api/upload"), timeout=request_timeout)

    assert response.status_code == 422
    data = assert_json_object(response)
    assert_error_response(data)


def test_upload_rejects_unsupported_content_type(api_session, api_url, request_timeout):
    files = {"file": ("sample.txt", b"not an image", "text/plain")}
    response = api_session.post(
        api_url("/api/upload"),
        files=files,
        timeout=request_timeout,
    )

    assert response.status_code == 400
    data = assert_json_object(response)
    assert_error_response(data)


def test_upload_rejects_empty_file(api_session, api_url, request_timeout):
    files = {"file": ("empty.jpg", b"", "image/jpeg")}
    response = api_session.post(
        api_url("/api/upload"),
        files=files,
        timeout=request_timeout,
    )

    assert response.status_code == 400
    data = assert_json_object(response)
    assert_error_response(data)


def test_upload_rejects_corrupt_image(api_session, api_url, request_timeout):
    files = {"file": ("corrupt.jpg", b"not a decodable image", "image/jpeg")}
    response = api_session.post(
        api_url("/api/upload"),
        files=files,
        timeout=request_timeout,
    )

    assert response.status_code == 400
    data = assert_json_object(response)
    assert_error_response(data)


def test_upload_rejects_oversized_file(api_session, api_url, request_timeout):
    oversized_payload = b"0" * (10 * 1024 * 1024 + 1)
    files = {"file": ("oversized.jpg", oversized_payload, "image/jpeg")}
    response = api_session.post(
        api_url("/api/upload"),
        files=files,
        timeout=request_timeout,
    )

    assert response.status_code == 400
    data = assert_json_object(response)
    assert_error_response(data)


@pytest.mark.upload
def test_upload_valid_image_contract(api_session, api_url, request_timeout, upload_image):
    image_path, filename, content_type = upload_image
    files = {"file": (filename, image_path.read_bytes(), content_type)}
    response = api_session.post(
        api_url("/api/upload"),
        files=files,
        timeout=max(request_timeout, 60),
    )

    assert response.status_code == 200
    data = assert_json_object(response)
    assert_upload_response(data)
