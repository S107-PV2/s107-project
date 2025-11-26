from fastapi.testclient import TestClient
from app.main import app

def test_main_app_loads():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code in (200, 404)

def test_static_mount():
    mounts = [m for m in app.routes if getattr(m, "path", "") == "/static"]
    assert mounts