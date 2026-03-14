import pytest


pytestmark = pytest.mark.regression


@pytest.mark.smoke
@pytest.mark.parametrize(
    "endpoint",
    ["/posts", "/comments", "/albums", "/users"],
)
def test_get_collections_return_200_and_list(session, base_url, endpoint):
    response = session.get(f"{base_url}{endpoint}")

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    assert len(body) > 0


@pytest.mark.parametrize(
    "endpoint, expected_fields",
    [
        ("/posts/1", {"userId": int, "id": int, "title": str, "body": str}),
        ("/todos/1", {"userId": int, "id": int, "title": str, "completed": bool}),
        ("/users/1", {"id": int, "name": str, "username": str, "email": str}),
    ],
)
def test_single_resource_schema_and_types(session, base_url, endpoint, expected_fields):
    response = session.get(f"{base_url}{endpoint}")

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, dict)
    for field, expected_type in expected_fields.items():
        assert field in body
        assert isinstance(body[field], expected_type)


@pytest.mark.parametrize("resource_id", [0, 9999])
def test_boundary_ids(session, base_url, resource_id):
    response = session.get(f"{base_url}/posts/{resource_id}")

    assert response.status_code in {200, 404}
    body = response.json()
    assert isinstance(body, dict)
    if response.status_code == 200 and body:
        assert body.get("id") == resource_id


@pytest.mark.smoke
@pytest.mark.parametrize("path", ["/posts/abc", "/unknown", "/posts/-1"])
def test_invalid_routes_return_404(session, base_url, path):
    response = session.get(f"{base_url}{path}")
    assert response.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"title": "qa post", "body": "created by test", "userId": 1},
        {"title": "edge", "body": "", "userId": 99},
    ],
)
def test_create_post_returns_201_and_payload(session, base_url, payload):
    response = session.post(f"{base_url}/posts", json=payload)

    assert response.status_code == 201
    body = response.json()
    for key, value in payload.items():
        assert body[key] == value
    assert "id" in body


@pytest.mark.parametrize("endpoint", ["/posts", "/comments?postId=1", "/todos/1"])
def test_response_time_under_2_seconds(session, base_url, endpoint):
    response = session.get(f"{base_url}{endpoint}")

    assert response.elapsed.total_seconds() < 2
    assert response.status_code == 200


@pytest.mark.parametrize("endpoint", ["/posts/1", "/users/1"])
def test_response_content_type_json(session, base_url, endpoint):
    response = session.get(f"{base_url}{endpoint}")
    assert "application/json" in response.headers.get("Content-Type", "")


@pytest.mark.smoke
def test_query_filtering_by_post_id(session, base_url):
    response = session.get(f"{base_url}/comments", params={"postId": 1})

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    assert len(body) > 0
    assert all(item["postId"] == 1 for item in body)
