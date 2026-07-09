from conftest import assert_face_entry, assert_json_object


def test_root_metadata_contract(api_session, api_url, request_timeout):
    response = api_session.get(api_url("/"), timeout=request_timeout)

    assert response.status_code == 200
    data = assert_json_object(response)
    assert set(data.keys()) >= {"service", "version", "docs"}
    assert isinstance(data["service"], str)
    assert isinstance(data["version"], str)
    assert data["docs"] == "/docs"


def test_health_contract(api_session, api_url, request_timeout):
    response = api_session.get(api_url("/api/health"), timeout=request_timeout)

    assert response.status_code == 200
    data = assert_json_object(response)
    assert set(data.keys()) >= {"status", "model_loaded", "db_total"}
    assert data["status"] == "ok"
    assert isinstance(data["model_loaded"], bool)
    assert isinstance(data["db_total"], int)
    assert data["db_total"] >= 0


def test_faces_list_contract(api_session, api_url, request_timeout):
    response = api_session.get(api_url("/api/faces"), timeout=request_timeout)

    assert response.status_code == 200
    data = assert_json_object(response)
    assert set(data.keys()) >= {"total", "faces"}
    assert isinstance(data["total"], int)
    assert data["total"] >= 0
    assert isinstance(data["faces"], list)
    assert data["total"] == len(data["faces"])

    for face in data["faces"]:
        assert_face_entry(face)
