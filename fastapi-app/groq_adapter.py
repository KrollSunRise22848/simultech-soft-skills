"""Groq API adapter. The key stays in the process environment."""
import json
import os

import httpx

from tools import TOOL_REGISTRY, execute_tool

MODEL = "openai/gpt-oss-20b"
URL = "https://api.groq.com/openai/v1/chat/completions"


class GroqError(RuntimeError):
    pass


async def answer_with_groq(question: str, profession: str) -> dict:
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key:
        raise ValueError("Groq key is not configured.")
    messages = [
        {"role": "system", "content": (
            "Отвечай кратко по-русски. Используй инструмент recommend_soft_skills, "
            "затем объясни его реальные данные. Не выдумывай навыки или важность. "
            "Профессия пользователя: " + profession
        )},
        {"role": "user", "content": question},
    ]
    async with httpx.AsyncClient(timeout=25, trust_env=False) as client:
        async def complete(payload):
            response = await client.post(
                URL, headers={"Authorization": "Bearer " + key}, json=payload
            )
            if response.is_error:
                stage = "tool_selection" if payload.get("tool_choice") != "none" else "final_answer"
                raise GroqError(f"Groq HTTP {response.status_code}, stage={stage}.")
            return response.json()["choices"][0]["message"]

        first = await complete({
            "model": MODEL, "messages": messages,
            "tools": [entry["definition"] for entry in TOOL_REGISTRY.values()],
            "tool_choice": {"type": "function", "function": {"name": "recommend_soft_skills"}},
            "parallel_tool_calls": False,
            "reasoning_effort": "low", "max_completion_tokens": 1500,
        })
        calls = first.get("tool_calls") or []
        if len(calls) != 1:
            raise ValueError("Expected one recommendation tool call.")
        call = calls[0]
        name = call["function"]["name"]
        arguments = json.loads(call["function"]["arguments"])
        if name != "recommend_soft_skills" or arguments != {"profession": profession}:
            raise ValueError("Unexpected tool arguments.")
        data = await execute_tool(name, arguments)
        messages.append({
            "role": "assistant", "content": first.get("content"), "tool_calls": calls
        })
        messages.append({
            "role": "tool", "tool_call_id": call["id"],
            "content": json.dumps(data.model_dump(), ensure_ascii=False),
        })
        final = await complete({
            "model": MODEL, "messages": messages,
            "tools": [entry["definition"] for entry in TOOL_REGISTRY.values()],
            "tool_choice": "none",
            "reasoning_effort": "low", "max_completion_tokens": 1800,
        })
        answer = final.get("content")
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Empty model response.")
    return {
        "mode": "groq", "ai_connected": True, "model": MODEL,
        "tool": {"name": name, "arguments": arguments, "source": "spring_api"},
        "answer": answer, "data": data.model_dump(),
    }
