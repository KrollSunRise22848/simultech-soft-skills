"""FastAPI bridge: Groq with a registered Spring tool, or explicit fallback."""
import asyncio
import os
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ValidationError

from groq_adapter import GroqError, answer_with_groq
from tools import TOOL_REGISTRY, Profession, execute_tool

app = FastAPI(title="Simultech Soft Skills", version="0.3.0")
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


@app.get("/api/tools", summary="Registered recommendation tool")
async def registered_tools():
    return {
        "configured_mode": "groq" if os.getenv("GROQ_API_KEY") else "fallback",
        "tools": [tool["definition"] for tool in TOOL_REGISTRY.values()],
    }


@app.post("/api/chat", summary="Groq with Spring tool, or explicit fallback")
async def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(status_code=422, detail="Введите вопрос.")
    fallback_reason = "Ключ Groq не настроен."
    if os.getenv("GROQ_API_KEY"):
        try:
            async with asyncio.timeout(65):
                return await answer_with_groq(request.message, request.profession)
        except GroqError as exc:
            fallback_reason = str(exc) + " Использованы данные Spring API."
        except (httpx.TimeoutException, TimeoutError):
            fallback_reason = "Истекло время ожидания Groq. Использованы данные Spring API."
        except httpx.RequestError:
            fallback_reason = "Нет сетевого соединения с Groq. Использованы данные Spring API."
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
            # Never return provider error text or authentication details.
            fallback_reason = "Groq не вернул корректный ответ. Использованы данные Spring API."
    arguments = {"profession": request.profession}
    try:
        result = await execute_tool("recommend_soft_skills", arguments)
    except (httpx.HTTPError, ValidationError, ValueError) as exc:
        raise HTTPException(
            status_code=502, detail="Spring API недоступен или вернул некорректные данные."
        ) from exc
    lines = ["Резервный режим, без ИИ. Рекомендации из базы Spring API:"]
    for skill in result.skills:
        lines.append(f"{skill.name} (важность {skill.importance}/5): " + "; ".join(skill.trainingMethods))
    if not result.skills:
        lines.append("Для этой профессии пока нет рекомендаций.")
    return {
        "mode": "fallback", "ai_connected": False, "fallback_reason": fallback_reason,
        "tool": {"name": "recommend_soft_skills", "arguments": arguments, "source": "spring_api"},
        "answer": "\n".join(lines), "data": result.model_dump(),
    }
