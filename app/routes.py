from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import os
import redis

from flag_api import get_random_flag, get_countries_name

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

    redis_client.set("correct_country", country["name"])

    response = templates.TemplateResponse(
        request,
        "index.html",
        {"flag_url": country["flag"]},
    )

    return response


@router.post("/guess")
async def guess(request: Request):
    data = await request.json()

    correct_flag = redis_client.get("correct_country")

    is_guess_correct = False
    if correct_flag and data["answer"].lower() == correct_flag.lower():
        is_guess_correct = True

    return {"correct_flag": correct_flag, "is_guess_correct": is_guess_correct}


@router.get("/get_names")
async def get_names():
    countries = await get_countries_name()
    return countries