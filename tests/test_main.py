from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app

def test_main_app_loads():
    """Testa que a aplicação carrega corretamente"""
    # Mock da API externa de bandeiras para evitar timeout
    async def mock_get_random_flag():
        return {
            "name": "Brazil",
            "flag": "https://flagcdn.com/w320/br.png"
        }
    
    with patch("app.routes.get_random_flag", side_effect=mock_get_random_flag):
        client = TestClient(app)
        response = client.get("/")
        assert response.status_code == 200

def test_static_mount():
    mounts = [m for m in app.routes if getattr(m, "path", "") == "/static"]
    assert mounts