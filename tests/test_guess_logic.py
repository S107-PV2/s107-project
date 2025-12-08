import pytest
from fastapi.testclient import TestClient
from fastapi import FastAPI
from routes import router
from unittest.mock import MagicMock


# monta app de teste
app = FastAPI()
app.include_router(router)
client = TestClient(app)


def test_guess_correct(monkeypatch):
    # Mock da chamada get_random_flag usada na rota /
    async def mock_random_flag():
        return {"flag": "url_fake", "name": "Brasil"}

    monkeypatch.setattr("routes.get_random_flag", mock_random_flag)
    
    # Mock do redis_client
    mock_redis = MagicMock()
    mock_redis.get.return_value = "Brasil"
    mock_redis.set.return_value = True
    mock_redis.incr.return_value = 2
    monkeypatch.setattr("routes.redis_client", mock_redis)

    # Primeiro acessa a home para setar o cookie
    response = client.get("/")
    assert response.status_code == 200
    assert response.cookies.get("correct_country") == "Brasil"

    # Agora envia palpite correto
    payload = {"answer": "Brasil"}
    response = client.post("/guess", json=payload)

    assert response.status_code == 200
    assert response.json()["is_guess_correct"] is True


def test_guess_incorrect(monkeypatch):
    async def mock_random_flag():
        return {"flag": "url_fake", "name": "Brasil"}

    monkeypatch.setattr("routes.get_random_flag", mock_random_flag)
    
    # Mock do redis_client
    mock_redis = MagicMock()
    mock_redis.get.return_value = "Brasil"
    mock_redis.set.return_value = True
    mock_redis.incr.return_value = 1
    monkeypatch.setattr("routes.redis_client", mock_redis)

    # acessa home para setar cookie
    client.get("/")

    # envia palpite errado
    payload = {"answer": "Japão"}
    response = client.post("/guess", json=payload)

    assert response.status_code == 200
    assert response.json()["is_guess_correct"] is False


def test_get_names(monkeypatch):
    async def mock_names():
        return ["Brasil", "Japão", "Alemanha"]

    monkeypatch.setattr("routes.get_countries_name", mock_names)

    response = client.get("/get_names")

    assert response.status_code == 200
    assert response.json() == ["Brasil", "Japão", "Alemanha"]
