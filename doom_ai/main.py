import os
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from doom_ai import __version__
from doom_ai.agents import AGENTS, select_agent
from doom_ai.provider import OpenAICompatibleProvider, ProviderError

CHAT_ENABLED = os.getenv("DOOM_CHAT_ENABLED","false").lower() in {"1","true","yes","on"}
MAX_PROMPT = int(os.getenv("DOOM_MAX_PROMPT_CHARS","12000"))
BASE_URL = os.getenv("DOOM_LLM_BASE_URL","http://127.0.0.1:11434/v1")
MODEL = os.getenv("DOOM_LLM_MODEL","llama3.2")
provider = OpenAICompatibleProvider(BASE_URL, MODEL, os.getenv("DOOM_LLM_API_KEY",""),
                                    float(os.getenv("DOOM_LLM_TIMEOUT_SECONDS","60")),
                                    int(os.getenv("DOOM_LLM_MAX_TOKENS","2048")))
app = FastAPI(title="PROJECT DOOM UNIFIED AI",version=__version__,
              description="DOOM CORE and specialist-agent API. Chat disabled by default.")
app.mount("/static",StaticFiles(directory="static"),name="static")

class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: str = Field(min_length=1,max_length=12000)
    agent_id: str | None = Field(default=None,max_length=64)

class ChatResponse(BaseModel):
    answer: str
    agent_id: str
    agent_name: str
    model: str
    request_id: str

@app.get("/")
async def home():
    from fastapi.responses import FileResponse
    return FileResponse("static/index.html")

@app.get("/api/v1/health")
async def health():
    return {"status":"ok","service":"PROJECT DOOM UNIFIED AI","version":__version__,
            "chat_enabled":CHAT_ENABLED,"provider_configured":bool(MODEL and BASE_URL)}

@app.get("/api/v1/agents")
async def agents():
    return {"count":len(AGENTS),"agents":[{"id":a.id,"name":a.name,"role":a.role,
            "capabilities":list(a.capabilities)} for a in AGENTS]}

@app.post("/api/v1/chat",response_model=ChatResponse)
async def chat(body: ChatRequest):
    if not CHAT_ENABLED:
        raise HTTPException(503,detail={"code":"CHAT_DISABLED","message":"Chat is disabled; enable only on a protected private deployment."})
    message=body.message.strip()
    if not message:
        raise HTTPException(422,detail="Message cannot be blank")
    if len(message)>MAX_PROMPT:
        raise HTTPException(413,detail="Prompt exceeds configured size limit")
    try:
        agent=select_agent(message,body.agent_id)
    except ValueError as exc:
        raise HTTPException(422,detail=str(exc)) from exc
    request_id=str(uuid4())
    system=("You are an assistant in PROJECT DOOM UNIFIED AI. Respond in the user's language. "
            "Distinguish evidence, assumptions and uncertainty. Never claim unperformed actions. "
            "Do not execute tools or external actions. Specialist role: "+agent.name+". "+agent.prompt)
    try:
        answer=await provider.complete([{"role":"system","content":system},{"role":"user","content":message}])
    except ProviderError as exc:
        raise HTTPException(502,detail={"code":"MODEL_PROVIDER_ERROR","message":str(exc),"request_id":request_id}) from exc
    return ChatResponse(answer=answer,agent_id=agent.id,agent_name=agent.name,model=MODEL,request_id=request_id)
