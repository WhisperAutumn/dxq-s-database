import pytest

from conftest import (
    assert_error_response,
    assert_json_object,
    assert_message_response,
    assert_upload_response,
)


@pytest.mark.destructive
def test_reset_database_contract(api_session, api_url, request_timeout):
    response = api_session.post(api_url("/api/reset"), timeout=request_timeout)

    assert response.status_code == 200
    data = assert_json_object(response)
    assert_message_response(data)

    faces_response = api_session.get(api_url("/api/faces"), timeout=request_timeout)
    assert faces_response.status_code == 200
    faces_data = assert_json_object(faces_response)
    assert faces_data["total"] == 0
    assert faces_data["faces"] == []


@pytest.mark.destructive
def test_delete_missing_face_returns_404(api_session, api_url, request_timeout):
    missing_id = "Face999999999"
    response = api_session.delete(
        api_url(f"/api/faces/{missing_id}"),
        timeout=request_timeout,
    )

    assert response.status_code == 404
    data = assert_json_object(response)
    assert_error_response(data)


@pytest.mark.upload
@pytest.mark.destructive
def test_upload_query_delete_flow(api_session, api_url, request_timeout, upload_image):
    reset_response = api_session.post(api_url("/api/reset"), timeout=request_timeout)
    assert reset_response.status_code == 200

    image_path, filename, content_type = upload_image
    upload_response = api_session.post(
        api_url("/api/upload"),
        files={"file": (filename, image_path.read_bytes(), content_type)},
        timeout=max(request_timeout, 60),
    )
    assert upload_response.status_code == 200
    upload_data = assert_json_object(upload_response)
    assert_upload_response(upload_data)

    if not upload_data["faces"]:
        pytest.skip("test image did not produce any face records to delete")

    face_id = upload_data["faces"][0]["face_id"]

    list_response = api_session.get(api_url("/api/faces"), timeout=request_timeout)
    assert list_response.status_code == 200
    list_data = assert_json_object(list_response)
    assert any(face["id"] == face_id for face in list_data["faces"])

    delete_response = api_session.delete(
        api_url(f"/api/faces/{face_id}"),
        timeout=request_timeout,
    )
    assert delete_response.status_code == 200
    assert_message_response(assert_json_object(delete_response))

    list_after_delete = api_session.get(api_url("/api/faces"), timeout=request_timeout)
    assert list_after_delete.status_code == 200
    after_data = assert_json_object(list_after_delete)
    assert all(face["id"] != face_id for face in after_data["faces"])
