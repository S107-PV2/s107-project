from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import os
import redis

from flag_api import get_random_flag, get_countries_name

import os
from fastapi.templating import Jinja2Templates

# Importar Redis
try:
    import redis
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)
    redis_client.ping()  # Testa conexão
    REDIS_ENABLED = True
except:
    REDIS_ENABLED = False
    redis_client = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
router = APIRouter()

# Redis client
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=os.getenv("REDIS_PORT", 6379),
    db=0,
    decode_responses=True
)


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    country = await get_random_flag()
    
    # Pegar streak atual e melhor streak do Redis
    current_streak = 0
    best_streak = 0
    if REDIS_ENABLED:
        try:
            streak_value = redis_client.get("streak:player")
            current_streak = int(streak_value) if streak_value else 0
            
            best_value = redis_client.get("best_streak:player")
            best_streak = int(best_value) if best_value else 0
        except:
            current_streak = 0
            best_streak = 0

    # renderiza o template com a bandeira
    response = templates.TemplateResponse(
        request,
        "index.html",
        {
            "flag_url": country["flag"],
            "current_streak": current_streak,
            "best_streak": best_streak
        },
    )

    # seta o cookie com o país correto
    response.set_cookie(key="correct_country", value=country["name"])

    return response


@router.post("/guess")
async def guess(request: Request):
    data = await request.json()

    correct_flag = redis_client.get("correct_country")

    is_guess_correct = False
    current_streak = 0
    best_streak = 0
    
    if data["answer"].lower() == correct_flag.lower():
        is_guess_correct = True
        
        # Incrementar streak no Redis quando acerta
        if REDIS_ENABLED:
            try:
                current_streak = redis_client.incr("streak:player")
                
                # Atualizar melhor streak se necessário
                best_value = redis_client.get("best_streak:player")
                best_streak = int(best_value) if best_value else 0
                
                if current_streak > best_streak:
                    redis_client.set("best_streak:player", current_streak)
                    best_streak = current_streak
            except:
                current_streak = 0
                best_streak = 0
    else:
        # Resetar streak no Redis quando erra
        if REDIS_ENABLED:
            try:
                redis_client.set("streak:player", 0)
                current_streak = 0
                
                # Manter melhor streak
                best_value = redis_client.get("best_streak:player")
                best_streak = int(best_value) if best_value else 0
            except:
                current_streak = 0
                best_streak = 0

    # retorna se o palpite está correto junto com o país correto
    return {
        "correct_flag": correct_flag, 
        "is_guess_correct": is_guess_correct,
        "current_streak": current_streak,
        "best_streak": best_streak
    }


@router.get("/get_names")
async def get_names():
    countries = await get_countries_name()
    return countries


# Rotas para demonstrar Redis funcionando
@router.get("/redis/status")
async def redis_status():
    """Verifica se o Redis está conectado"""
    if REDIS_ENABLED:
        try:
            redis_client.ping()
            return {"status": "connected", "redis_enabled": True}
        except:
            return {"status": "disconnected", "redis_enabled": False}
    return {"status": "disabled", "redis_enabled": False}


@router.get("/redis/streak")
async def get_streak():
    """Retorna o streak atual e melhor streak salvos no Redis"""
    if REDIS_ENABLED:
        try:
            current = redis_client.get("streak:player")
            best = redis_client.get("best_streak:player")
            return {
                "current_streak": int(current) if current else 0,
                "best_streak": int(best) if best else 0,
                "redis_enabled": True
            }
        except Exception as e:
            return {"error": str(e), "redis_enabled": False}
    return {"current_streak": 0, "best_streak": 0, "redis_enabled": False}


@router.post("/redis/reset")
async def reset_streak():
    """Reseta o streak no Redis"""
    if REDIS_ENABLED:
        try:
            redis_client.set("streak:player", 0)
            return {"message": "Streak resetado!", "streak": 0}
        except Exception as e:
            return {"error": str(e)}
    return {"message": "Redis não está habilitado"}