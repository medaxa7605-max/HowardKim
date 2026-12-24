"""Versioned V9 API: registry, diagnostics, and explicitly gated chat."""
import hmac
import os
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field, field_validator
from stark_v9.agents import get_agent, public_agents, system_message
from stark_v9.providers import complete, provider_status

router = APIRouter(prefix="/api/v9", tags=["STARK V9"])

class ChatRequest(BaseModel):
    agent: str = Field(default="JARVIS", min_length=1, max_length=32)
    message: str = Field(min_length=1, max_length=12000)
    provider: str = Field(default="auto")
    history: list[dict[str, str]] = Field(default_factory=list, max_length=20)

    @field_validator("message")
    @classmethod
    def non_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("message cannot be blank")
        return value.strip()

    @field_validator("provider")
    @classmethod
    def valid_provider(cls, value: str) -> str:
        if value not in {"auto", "cloud", "local"}:
            raise ValueError("provider must be auto, cloud, or local")
        return value

@router.get("/agents")
async def agents():
    return {"version":"9.0.0", "count":len(public_agents()), "agents":public_agents()}

@router.get("/providers")
async def providers():
    return provider_status()

def _authorize(api_key: str | None) -> None:
    enabled = os.getenv("STARK_V9_CHAT_ENABLED", "false").lower() == "true"
    expected = os.getenv("STARK_V9_API_KEY", "")
    if not enabled or not expected:
        raise HTTPException(503, detail={"code":"CHAT_DISABLED",
            "message":"Chat is disabled until an API key and provider budget controls are configured."})
    if not api_key or not hmac.compare_digest(api_key, expected):
        raise HTTPException(401, detail={"code":"UNAUTHORIZED","message":"A valid STARK API key is required."})

@router.post("/chat")
async def chat(request: ChatRequest, x_stark_api_key: str | None = Header(default=None)):
    _authorize(x_stark_api_key)
    try:
        agent = get_agent(request.agent)
    except KeyError:
        raise HTTPException(404, detail={"code":"AGENT_NOT_FOUND","message":"Unknown assistant."})
    history = []
    for item in request.history[-20:]:
        role, content = item.get("role"), item.get("content")
        if role in {"user","assistant"} and isinstance(content, str):
            history.append({"role":role,"content":content[:6000]})
    messages = [{"role":"system","content":system_message(agent)}]
    messages.extend(history)
    messages.append({"role":"user","content":request.message})
    try:
        answer, model = await complete(messages, request.provider)
    except Exception as exc:
        raise HTTPException(502, detail={"code":"PROVIDER_ERROR","message":type(exc).__name__})
    return {"agent":agent.name,"answer":answer,"model":model,"version":"9.0.0"}
