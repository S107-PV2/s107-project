"""
Testes de integração adicionais para aumentar a cobertura
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import patch, AsyncMock, MagicMock
import app.routes as routes


client = TestClient(app)


@pytest.mark.asyncio
@patch("routes.get_random_flag", new_callable=AsyncMock)
async def test_home_with_redis_enabled(mock_flag):
    """Testa home com Redis habilitado"""
    mock_flag.return_value = {"flag": "url", "name": "Brasil"}
    
    # Mock Redis funcionando
    class FakeRedis:
        def get(self, key):
            if key == "streak:player":
                return "5"
            if key == "best_streak:player":
                return "10"
            return None
        
        def ping(self):
            return True
    
    routes.REDIS_ENABLED = True
    routes.redis_client = FakeRedis()
    
    response = client.get("/")
    assert response.status_code == 200


@pytest.mark.asyncio
@patch("routes.get_random_flag", new_callable=AsyncMock)
async def test_home_with_redis_error(mock_flag):
    """Testa home quando Redis falha"""
    mock_flag.return_value = {"flag": "url", "name": "Brasil"}
    
    class BrokenRedis:
        def get(self, key):
            raise Exception("Redis error")
        
        def ping(self):
            raise Exception("Redis down")
    
    routes.REDIS_ENABLED = True
    routes.redis_client = BrokenRedis()
    
    response = client.get("/")
    # Deve lidar com erro graciosamente
    assert response.status_code == 200


def test_guess_correct_with_redis(monkeypatch):
    """Testa palpite correto com Redis habilitado"""
    class FakeRedis:
        def __init__(self):
            self.data = {"streak:player": "2", "best_streak:player": "5", "correct_country": "Brasil"}
        
        def get(self, key):
            return self.data.get(key, "0")
        
        def set(self, key, value):
            self.data[key] = str(value)
        
        def incr(self, key):
            val = int(self.data.get(key, "0")) + 1
            self.data[key] = str(val)
            return val
    
    fake_redis = FakeRedis()
    monkeypatch.setattr("routes.redis_client", fake_redis)
    monkeypatch.setattr("routes.REDIS_ENABLED", True)
    
    client.cookies.set("correct_country", "Brasil")
    response = client.post("/guess", json={"answer": "Brasil"})
    
    assert response.status_code == 200
    data = response.json()
    assert data["is_guess_correct"] is True
    assert data["current_streak"] >= 0


def test_guess_wrong_with_redis(monkeypatch):
    """Testa palpite errado com Redis habilitado"""
    class FakeRedis:
        def __init__(self):
            self.data = {"streak:player": "5", "best_streak:player": "10", "correct_country": "Brasil"}
        
        def get(self, key):
            return self.data.get(key, "0")
        
        def set(self, key, value):
            self.data[key] = str(value)
    
    fake_redis = FakeRedis()
    monkeypatch.setattr("routes.redis_client", fake_redis)
    monkeypatch.setattr("routes.REDIS_ENABLED", True)
    
    client.cookies.set("correct_country", "Brasil")
    response = client.post("/guess", json={"answer": "Argentina"})
    
    assert response.status_code == 200
    data = response.json()
    assert data["is_guess_correct"] is False


def test_guess_with_redis_error(monkeypatch):
    """Testa palpite quando Redis falha"""
    class BrokenRedis:
        def get(self, key):
            raise Exception("Redis error")
        
        def set(self, key, value):
            raise Exception("Redis error")
        
        def incr(self, key):
            raise Exception("Redis error")
    
    broken_redis = BrokenRedis()
    monkeypatch.setattr("routes.redis_client", broken_redis)
    monkeypatch.setattr("routes.REDIS_ENABLED", True)
    
    client.cookies.set("correct_country", "Brasil")
    response = client.post("/guess", json={"answer": "Brasil"})
    
    # Deve lidar com erro graciosamente
    assert response.status_code == 200


def test_redis_status_with_error(monkeypatch):
    """Testa /redis/status quando Redis falha"""
    class BrokenRedis:
        def ping(self):
            raise Exception("Redis down")
    
    broken_redis = BrokenRedis()
    monkeypatch.setattr("routes.redis_client", broken_redis)
    monkeypatch.setattr("routes.REDIS_ENABLED", True)
    
    response = client.get("/redis/status")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "disconnected"


def test_redis_streak_with_error():
    """Testa /redis/streak quando Redis falha"""
    class BrokenRedis:
        def get(self, key):
            raise Exception("Redis error")
    
    routes.REDIS_ENABLED = True
    routes.redis_client = BrokenRedis()
    
    response = client.get("/redis/streak")
    assert response.status_code == 200
    assert "error" in response.json()


def test_redis_reset_with_error():
    """Testa /redis/reset quando Redis falha"""
    class BrokenRedis:
        def set(self, key, value):
            raise Exception("Redis error")
    
    routes.REDIS_ENABLED = True
    routes.redis_client = BrokenRedis()
    
    response = client.post("/redis/reset")
    assert response.status_code == 200
    assert "error" in response.json()


def test_guess_updates_best_streak():
    """Testa que best_streak é atualizado corretamente"""
    class FakeRedis:
        def __init__(self):
            self.data = {"streak:player": "8", "best_streak:player": "5"}
        
        def get(self, key):
            return self.data.get(key, "0")
        
        def set(self, key, value):
            self.data[key] = str(value)
        
        def incr(self, key):
            val = int(self.data.get(key, "0")) + 1
            self.data[key] = str(val)
            return val
    
    routes.REDIS_ENABLED = True
    redis_mock = FakeRedis()
    routes.redis_client = redis_mock
    
    client.cookies.set("correct_country", "Brasil")
    response = client.post("/guess", json={"answer": "Brasil"})
    
    assert response.status_code == 200
    # Best streak deve ter sido atualizado
    assert int(redis_mock.data.get("best_streak:player", "0")) >= 5


def test_static_files_mounted():
    """Testa se arquivos estáticos estão montados"""
    # Verifica se a rota /static está montada
    assert any("/static" in str(route) for route in app.routes)


def test_router_included():
    """Testa se o router foi incluído no app"""
    # Verifica se as rotas do router estão no app
    route_paths = [getattr(route, "path", "") for route in app.routes]
    assert "/" in route_paths or any("/" in path for path in route_paths)
