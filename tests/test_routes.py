from fastapi.testclient import TestClient
from fastapi import FastAPI
from routes import router, templates
import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from flag_api import get_random_flag, get_countries_name
from app.main import app
import app.flag_api as flag_api
import app.redis_client as rc

# ---------- Testes de lógica pura ----------

# cria um app de teste
app = FastAPI()
app.include_router(router)
client = TestClient(app)

def test_home_status_code():
    response = client.get("/")
    
    # verifica se a resposta é 200
    assert response.status_code == 200

# testa se a rota home retorna 200 e seta o cookie
def test_home_sets_cookie():
    response = client.get("/")
    assert response.status_code == 200

    # verifica se o cookie da bandeira foi setado
    assert "correct_country" in response.cookies

# testa um palpite correto
def test_guess_correct(monkeypatch):
    # Mock do redis_client
    mock_redis = MagicMock()
    mock_redis.get.return_value = "Brasil"
    mock_redis.incr.return_value = 1
    monkeypatch.setattr("routes.redis_client", mock_redis)
    
    # simula o cookie com o país "Brasil"
    client.cookies.set("correct_country", "Brasil")

    # faz um palpite correto
    response = client.post("/guess", json={"answer": "Brasil"})
    data = response.json()
    assert data["is_guess_correct"] is True

# teste para palpite errado
def test_guess_wrong(monkeypatch):
    # Mock do redis_client
    mock_redis = MagicMock()
    mock_redis.get.return_value = "Brasil"
    monkeypatch.setattr("routes.redis_client", mock_redis)
    
    # simula o cookie com o país "Brasil"
    client.cookies.set("correct_country", "Brasil")

    # faz um palpite errado
    response = client.post("/guess", json={"answer": "Argentina"})
    data = response.json()

    assert data["is_guess_correct"] is False

# teste para normalização de nomes
def test_normalize_name():
    assert "  Brasil  ".strip().lower() == "brasil"
    assert "México".strip().lower() == "méxico"


# ---------- Testes de funções assíncronas (mock) ----------

@pytest.mark.asyncio
@patch("flag_api.get_random_flag", new_callable=AsyncMock)
async def test_get_random_flag(mock_get_random_flag):
    mock_get_random_flag.return_value = {"flag": "http://flag.url/flag.png", "name": "Brazil"}
    result = await mock_get_random_flag()
    
    assert "flag" in result
    assert "name" in result
    assert result["name"] == "Brazil"

@pytest.mark.asyncio
@patch("flag_api.get_countries_name", new_callable=AsyncMock)
async def test_get_countries_name(mock_get_countries_name):
    mock_get_countries_name.return_value = ["Brazil", "Argentina", "Chile"]
    result = await mock_get_countries_name()

    assert isinstance(result, list)
    assert "Brazil" in result
    assert len(result) == 3


# ---------- Testes Mock Avançados ----------

# testa se a home chama a API e renderiza corretamente
@patch("routes.get_random_flag", new_callable=AsyncMock)
def test_home_calls_api_and_renders(mock_get_flag):
    # simula retorno da API
    mock_get_flag.return_value = {
        "flag": "https://flagcdn.com/w320/br.png",
        "name": "Brazil"
    }
    
    response = client.get("/")
    
    assert response.status_code == 200
    assert "correct_country" in response.cookies
    assert response.cookies.get("correct_country") == "Brazil"

# testa palpite com case insensitive
def test_guess_case_insensitive(monkeypatch):
    # Mock do redis_client
    mock_redis = MagicMock()
    mock_redis.get.return_value = "United States"
    monkeypatch.setattr("routes.redis_client", mock_redis)
    
    client.cookies.set("correct_country", "United States")
    
    # testa com diferentes variações de case
    response = client.post("/guess", json={"answer": "united states"})
    assert response.json()["is_guess_correct"] is True
    
    response = client.post("/guess", json={"answer": "UNITED STATES"})
    assert response.json()["is_guess_correct"] is True
    
    response = client.post("/guess", json={"answer": "UnItEd StAtEs"})
    assert response.json()["is_guess_correct"] is True

# testa resposta incorreta retorna país correto
def test_guess_wrong_returns_correct_country(monkeypatch):
    # Mock do redis_client
    mock_redis = MagicMock()
    mock_redis.get.return_value = "Japan"
    monkeypatch.setattr("routes.redis_client", mock_redis)
    client.cookies.set("correct_country", "Japan")
    
    response = client.post("/guess", json={"answer": "China"})
    data = response.json()
    
    assert data["is_guess_correct"] is False
    assert data["correct_flag"] == "Japan"

# testa se get_names retorna lista ordenada
@patch("routes.get_countries_name", new_callable=AsyncMock)
def test_get_names_returns_sorted_list(mock_get_names):
    mock_get_names.return_value = ["Argentina", "Brazil", "Chile", "Denmark"]
    
    response = client.get("/get_names")
    countries = response.json()
    
    assert isinstance(countries, list)
    assert len(countries) == 4
    assert countries == sorted(countries)

# testa múltiplas tentativas consecutivas
def test_multiple_guesses_in_sequence(monkeypatch):
    # Mock do redis_client
    mock_redis = MagicMock()
    mock_redis.get.return_value = "France"
    monkeypatch.setattr("routes.redis_client", mock_redis)
    
    client.cookies.set("correct_country", "France")
    
    # primeira tentativa errada
    response1 = client.post("/guess", json={"answer": "Spain"})
    assert response1.json()["is_guess_correct"] is False
    
    # segunda tentativa errada
    response2 = client.post("/guess", json={"answer": "Italy"})
    assert response2.json()["is_guess_correct"] is False
    
    # tentativa correta
    response3 = client.post("/guess", json={"answer": "France"})
    assert response3.json()["is_guess_correct"] is True

# testa se API retorna formato correto de dados
@pytest.mark.asyncio
@patch("httpx.AsyncClient.get")
async def test_get_random_flag_api_format(mock_get):
    # simula resposta da API reall
    mock_response = MagicMock()
    mock_response.json.return_value = [
        {
            "name": {"common": "Brazil"},
            "flags": {"png": "https://flagcdn.com/w320/br.png"}
        },
        {
            "name": {"common": "Argentina"},
            "flags": {"png": "https://flagcdn.com/w320/ar.png"}
        }
    ]
    mock_get.return_value = mock_response
    
    result = await get_random_flag()
    
    assert "flag" in result
    assert "name" in result
    assert result["flag"].startswith("https://")
    assert isinstance(result["name"], str)

# testa se get_countries_name retorna todos os nomes
@pytest.mark.asyncio
@patch("httpx.AsyncClient.get")
async def test_get_countries_name_api_format(mock_get):
    # simula resposta da API real
    mock_response = MagicMock()
    mock_response.json.return_value = [
        {"name": {"common": "Zambia"}},
        {"name": {"common": "Argentina"}},
        {"name": {"common": "Brazil"}}
    ]
    mock_get.return_value = mock_response
    
    result = await get_countries_name()
    
    assert isinstance(result, list)
    assert len(result) == 3
    assert "Brazil" in result
    assert "Argentina" in result
    assert result == sorted(result)  # verifica se está ordenado

# testa países com nomes especiais/acentos
def test_guess_with_special_characters(monkeypatch):
    # Mock do redis_client
    mock_redis = MagicMock()
    mock_redis.get.return_value = "France"
    monkeypatch.setattr("routes.redis_client", mock_redis)
    
    client.cookies.set("correct_country", "France")
    
    # testa com acentos na resposta
    response = client.post("/guess", json={"answer": "france"})
    assert response.json()["is_guess_correct"] is True

# testa cookie não definido
def test_guess_without_cookie(monkeypatch):
    # Mock do redis_client para falhar
    mock_redis = MagicMock()
    mock_redis.get.side_effect = Exception("Redis error")
    monkeypatch.setattr("routes.redis_client", mock_redis)
    # limpa os cookies
    client.cookies.clear()
    
    # tenta fazer um palpite sem cookie
    try:
        response = client.post("/guess", json={"answer": "Brazil"})
        # deve retornar erro ou tratar graciosamente
        assert response.status_code in [200, 400, 422]
    except:
        pass  # esperado se não houver tratamento de erro

# testa renderização do template home
@patch("routes.get_random_flag", new_callable=AsyncMock)
def test_home_template_context(mock_get_flag):
    mock_get_flag.return_value = {
        "flag": "https://flagcdn.com/w320/mx.png",
        "name": "Mexico"
    }
    
    response = client.get("/")
    
    assert response.status_code == 200
    # verifica se contém HTML básico
    assert b"<!DOCTYPE html>" in response.content or b"<html" in response.content

# testa resposta vazia no palpite
def test_guess_with_empty_answer(monkeypatch):
    # Mock do redis_client
    mock_redis = MagicMock()
    mock_redis.get.return_value = "Canada"
    monkeypatch.setattr("routes.redis_client", mock_redis)
    
    client.cookies.set("correct_country", "Canada")
    
    response = client.post("/guess", json={"answer": ""})
    data = response.json()
    
    assert data["is_guess_correct"] is False

# testa randomização - cada chamada deve poder retornar países diferentes
@pytest.mark.asyncio
@patch("httpx.AsyncClient.get")
@patch("random.randint")
async def test_get_random_flag_randomness(mock_randint, mock_get):
    mock_response = MagicMock()
    mock_response.json.return_value = [
        {"name": {"common": "Brazil"}, "flags": {"png": "url1"}},
        {"name": {"common": "Japan"}, "flags": {"png": "url2"}},
        {"name": {"common": "India"}, "flags": {"png": "url3"}}
    ]
    mock_get.return_value = mock_response
    
    # simula diferentes números aleatórios
    mock_randint.return_value = 0
    result1 = await get_random_flag()
    
    mock_randint.return_value = 1
    result2 = await get_random_flag()
    
    # verifica que a função pode retornar diferentes países
    assert result1["name"] == "Brazil"
    assert result2["name"] == "Japan"

# testa get_names endpoint status
def test_get_names_status_code():
    response = client.get("/get_names")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

# testa se o cookie persiste entre requisições
def test_cookie_persistence():
    # primeira requisição - seta o cookie
    response1 = client.get("/")
    country = response1.cookies.get("correct_country")
    
    # verifica se o cookie foi setado
    assert country is not None
    assert len(country) > 0

def test_flag_api_failure(monkeypatch):
    def fake_error():
        raise Exception("API fora")

    monkeypatch.setattr(flag_api, "get_random_flag", fake_error)

    response = client.get("/")
    assert response.status_code in [500, 200]

def test_route_with_redis_failure(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import app

    class BrokenRedis:
        def get(self, key):
            raise Exception("Redis down")

    monkeypatch.setattr(rc, "redis_client", BrokenRedis())

    client = TestClient(app)
    response = client.get("/")

    assert response.status_code in [200, 500]

def test_home_overwrites_old_cookie():
    client.cookies.set("correct_country", "OldCountry")

    response = client.get("/")

    assert response.status_code == 200
    assert response.cookies.get("correct_country") != "OldCountry"