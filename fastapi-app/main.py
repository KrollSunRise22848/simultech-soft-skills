"""Первый каркас: честный резервный режим на данных Spring API."""
import os
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(title="Simultech Soft Skills")
frontend = Path(__file__).resolve().parent.parent / "frontend"
spring_url = os.getenv("SPRING_API_URL", "http://127.0.0.1:8080").rstrip("/")
app.mount("/static", StaticFiles(directory=frontend), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    profession: str = Field(default="product_manager", pattern=r"^[a-z_]{1,64}$")


@app.get("/")
async def index():
    return FileResponse(frontend / "index.html")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(status_code=422, detail="Введите вопрос.")
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                spring_url + "/api/soft-skills/recommend",
                params={"profession": request.profession},
            )
            response.raise_for_status()
            data = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Spring API недоступен.") from exc

    lines = ["Резервный режим, без ИИ. Рекомендации из базы Spring API:"]
    for skill in data["skills"]:
        methods = "; ".join(skill["trainingMethods"])
        lines.append(f'{skill["name"]} (важность {skill["importance"]}/5): {methods}')
    if not data["skills"]:
        lines.append("Для этой профессии пока нет рекомендаций.")
    return {"mode": "fallback", "answer": "\n".join(lines), "data": data}
