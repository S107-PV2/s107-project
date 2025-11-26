import pytest
import httpx
from app.flag_api import get_countries_name

@pytest.mark.asyncio
async def test_get_countries_name(monkeypatch):
    async def mock_get(*args, **kwargs):
        class MockRes:
            def json(self):
                return [
                    {"name": {"common": "Brazil"}},
                    {"name": {"common": "Argentina"}},
                ]
        return MockRes()

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    names = await get_countries_name()
    assert names == ["Argentina", "Brazil"]
