from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_create_get_delete_task():
    r = client.post("/tasks", json={"title": "Write CI pipeline"})
    assert r.status_code == 201
    task = r.json()
    assert task["title"] == "Write CI pipeline"
    assert task["done"] is False

    r = client.get(f"/tasks/{task['id']}")
    assert r.status_code == 200

    r = client.delete(f"/tasks/{task['id']}")
    assert r.status_code == 204

    r = client.get(f"/tasks/{task['id']}")
    assert r.status_code == 404


def test_rejects_empty_title():
    r = client.post("/tasks", json={"title": ""})
    assert r.status_code == 422
