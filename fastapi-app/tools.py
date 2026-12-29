"""Registered recommendation tool shared by fallback and future cloud AI."""
import os
from typing import Annotated

import httpx
from pydantic import BaseModel, ConfigDict, Field

Profession = Annotated[str, Field(pattern=r"^[a-z_]{1,64}$")]


class RecommendationArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profession: Profession


class Skill(BaseModel):
    id: int
    name: str
    importance: int = Field(ge=1, le=5)
    trainingMethods: list[str]


class Recommendation(BaseModel):
    profession: str
    skills: list[Skill]


async def recommend_soft_skills(arguments: RecommendationArguments) -> Recommendation:
    spring_url = os.getenv("SPRING_API_URL", "http://127.0.0.1:8080").rstrip("/")
    async with httpx.AsyncClient(timeout=10, trust_env=False) as client:
        response = await client.get(
            spring_url + "/api/soft-skills/recommend",
            params={"profession": arguments.profession},
        )
        response.raise_for_status()
        return Recommendation.model_validate(response.json())


TOOL_REGISTRY = {
    "recommend_soft_skills": {
        "definition": {
            "type": "function",
            "function": {
                "name": "recommend_soft_skills",
                "description": "Get the top soft skills and training methods for a profession from Spring API.",
                "parameters": RecommendationArguments.model_json_schema(),
            },
        },
        "arguments_model": RecommendationArguments,
        "handler": recommend_soft_skills,
    }
}


async def execute_tool(name: str, arguments: dict) -> Recommendation:
    if name not in TOOL_REGISTRY:
        raise ValueError("Unknown tool.")
    tool = TOOL_REGISTRY[name]
    validated = tool["arguments_model"].model_validate(arguments)
    return await tool["handler"](validated)
