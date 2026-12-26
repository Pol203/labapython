from fastapi.testclient import TestClient

from app import app, service


def _client() -> TestClient:
    service.reset()
    return TestClient(app)


def test_control_scenario():
    client = _client()

    r = client.post("/bookings", json={"id": "b1", "room": "A", "start": 10, "end": 12})
    assert r.status_code == 201
    assert r.json() == {"id": "b1"}

    r = client.post("/bookings", json={"id": "b2", "room": "A", "start": 11, "end": 12})
    assert r.status_code == 409
    assert r.json() == {"detail": "overlap"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}

    r = client.post("/bookings", json={"id": "b3", "room": "A", "start": 12, "end": 13})
    assert r.status_code == 201

    r = client.post("/bookings", json={"id": "b4", "room": "B", "start": 10, "end": 12})
    assert r.status_code == 201
    assert client.get("/state").json() == {"active_ids": ["b1", "b3", "b4"]}

    r = client.delete("/bookings/b1")
    assert r.status_code == 204
    assert r.content == b""

    r = client.post("/bookings", json={"id": "b5", "room": "A", "start": 10, "end": 12})
    assert r.status_code == 201
    assert client.get("/state").json() == {"active_ids": ["b3", "b4", "b5"]}


def test_duplicate_id_http():
    client = _client()
    client.post("/bookings", json={"id": "b1", "room": "A", "start": 10, "end": 12})
    r = client.post("/bookings", json={"id": "b1", "room": "B", "start": 10, "end": 12})
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}


def test_unknown_room_http():
    client = _client()
    r = client.post("/bookings", json={"id": "b1", "room": "C", "start": 10, "end": 12})
    assert r.status_code == 404
    assert r.json() == {"detail": "unknown_room"}


def test_invalid_interval_http():
    client = _client()
    r = client.post("/bookings", json={"id": "b1", "room": "A", "start": 12, "end": 10})
    assert r.status_code == 422
    assert r.json() == {"detail": "invalid_interval"}


def test_cancel_not_active_http():
    client = _client()
    r = client.delete("/bookings/nope")
    assert r.status_code == 404
    assert r.json() == {"detail": "not_active"}


def test_missing_field_422():
    client = _client()
    r = client.post("/bookings", json={"room": "A", "start": 10, "end": 12})
    assert r.status_code == 422


def test_bad_id_format_422():
    client = _client()
    r = client.post("/bookings", json={"id": "bad id!", "room": "A", "start": 10, "end": 12})
    assert r.status_code == 422