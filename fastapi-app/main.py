"""FastAPI bridge. Fallback mode uses real Spring data without an AI model."""
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ValidationError

from tools import TOOL_REGISTRY, Profession, execute_tool

app = FastAPI(title="Simultech Soft Skills", version="0.2.0")
frontend = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=frontend), name="static")


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1, max_length=2000,
        examples=["Какие soft skills нужны менеджеру продукта?"],
    )
    profession: Profession = "product_manager"


@app.get("/")
async def index():
    return FileResponse(frontend / "index.html")


@app.get("/api/tools", summary="Registered tools (cloud AI is not connected)")
async def registered_tools():
    return {
        "mode": "fallback",
        "ai_connected": False,
        "tools": [tool["definition"] for tool in TOOL_REGISTRY.values()],
    }


@app.post("/api/chat", summary="Call Spring recommendation tool in fallback mode")
async def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(status_code=422, detail="Введите вопрос.")
    arguments = {"profession": request.profession}
    try:
        result = await execute_tool("recommend_soft_skills", arguments)
    except (httpx.HTTPError, ValidationError, ValueError) as exc:
        raise HTTPException(
            status_code=502, detail="Spring API недоступен или вернул некорректные данные."
        ) from exc

    lines = ["Резервный режим, без ИИ. Рекомендации из базы Spring API:"]
    for skill in result.skills:
        methods = "; ".join(skill.trainingMethods)
        lines.append(f"{skill.name} (важность {skill.importance}/5): {methods}")
    if not result.skills:
        lines.append("Для этой профессии пока нет рекомендаций.")
    return {
        "mode": "fallback",
        "ai_connected": False,
        "tool": {"name": "recommend_soft_skills", "arguments": arguments, "source": "spring_api"},
        "answer": "\n".join(lines),
        "data": result.model_dump(),
    }
