import pytest
import httpx
from app.flag_api import get_random_flag, get_countries_name

@pytest.mark.asyncio
async def test_get_random_flag(monkeypatch):
    # Mock da resposta da API externa
    async def mock_get(*args, **kwargs):
        class MockResponse:
            def json(self):
                return [
                    {"flags": {"png": "url_flag_1"}, "name": {"common": "Brasil"}},
                    {"flags": {"png": "url_flag_2"}, "name": {"common": "Japão"}},
                ]
        return MockResponse()

    # Substitui o método .get do AsyncClient
    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    result = await get_random_flag()

    assert "flag" in result
    assert "name" in result
    assert result["flag"].startswith("url_flag_")
    assert result["name"] in ["Brasil", "Japão"]


@pytest.mark.asyncio
async def test_get_countries_name(monkeypatch):
    async def mock_get(*args, **kwargs):
        class MockResponse:
            def json(self):
                return [
                    {"name": {"common": "Brasil"}},
                    {"name": {"common": "Japão"}},
                    {"name": {"common": "Alemanha"}},
                ]
        return MockResponse()

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    names = await get_countries_name()

    assert names == sorted(["Brasil", "Japão", "Alemanha"])

@pytest.mark.asyncio
async def test_get_random_flag_error(monkeypatch):
    async def mock_get(*args, **kwargs):
        raise httpx.ConnectError("fail", request=None)

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    with pytest.raises(httpx.ConnectError):
        await get_random_flag()

@pytest.mark.asyncio
async def test_get_countries_name_empty(monkeypatch):
    async def mock_get(*args, **kwargs):
        class MockResponse:
            def json(self):
                return []
        return MockResponse()

    monkeypatch.setattr("httpx.AsyncClient.get", mock_get)

    result = await get_countries_name()
    assert result == []

