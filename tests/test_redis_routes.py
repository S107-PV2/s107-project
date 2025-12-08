from fastapi.testclient import TestClient
import routes
from app.main import app


def test_redis_status_disabled():
    # Garantir que o app veja o Redis como desabilitado
    routes.REDIS_ENABLED = False
    client = TestClient(app)

    resp = client.get("/redis/status")
    assert resp.status_code == 200
    assert resp.json() == {"status": "disabled", "redis_enabled": False}


def test_redis_streak_disabled():
    routes.REDIS_ENABLED = False
    client = TestClient(app)

    resp = client.get("/redis/streak")
    assert resp.status_code == 200
    result = resp.json()
    assert result["current_streak"] == 0
    assert result["best_streak"] == 0
    assert result["redis_enabled"] is False
    assert result["streak_system_enabled"] is False


def test_redis_reset_disabled():
    routes.REDIS_ENABLED = False
    client = TestClient(app)

    resp = client.post("/redis/reset")
    assert resp.status_code == 200
    assert resp.json() == {"message": "Redis não está habilitado"}


def test_redis_status_connected_and_streak_and_reset():
    # Fake Redis para simular respostas
    class FakeRedis:
        def __init__(self):
            self._data = {"streak:player": "2", "best_streak:player": "5"}

        def ping(self):
            return True

        def get(self, key):
            return self._data.get(key)

        def set(self, key, value):
            self._data[key] = str(value)

        def setex(self, key, ttl, value):
            self._data[key] = value

        def incr(self, key):
            value = int(self._data.get(key, "0")) + 1
            self._data[key] = str(value)
            return value

    fake = FakeRedis()
    routes.REDIS_ENABLED = True
    routes.redis_client = fake

    client = TestClient(app)

    # status
    r_status = client.get("/redis/status")
    assert r_status.status_code == 200
    assert r_status.json()["status"] == "connected"
    assert r_status.json()["redis_enabled"] is True

    # streak
    r_streak = client.get("/redis/streak")
    assert r_streak.status_code == 200
    body = r_streak.json()
    assert body["current_streak"] == 2
    assert body["best_streak"] == 5
    assert body["redis_enabled"] is True

    # reset
    r_reset = client.post("/redis/reset")
    assert r_reset.status_code == 200
    assert r_reset.json()["message"] == "Streak resetado!"
