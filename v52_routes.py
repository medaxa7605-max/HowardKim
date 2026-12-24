"""STARK SOLUTIONS V5.2 persistent intelligence and parallel agent orchestration.

Uses PostgreSQL when STARK_V52_DATABASE_URL or DATABASE_URL is configured.
Falls back to local SQLite for development. All records are tenant-scoped by
the signed V5.1 subject. Memory is explicit opt-in; agent runs are persisted.
"""
import asyncio
import json
import os
import re
import secrets
import time
from contextlib import contextmanager

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from v51_routes import current_subject, _call_agent
from v5_routes import AGENTS

router = APIRouter()
RAW_DATABASE_URL = os.getenv("STARK_V52_DATABASE_URL") or os.getenv("DATABASE_URL") or "sqlite:///stark_v52.sqlite3"
if RAW_DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = RAW_DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif RAW_DATABASE_URL.startswith("postgresql://") and "+psycopg" not in RAW_DATABASE_URL:
    DATABASE_URL = RAW_DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)
else:
    DATABASE_URL = RAW_DATABASE_URL
_engine_args = {"pool_pre_ping": True}
if DATABASE_URL.startswith("sqlite:"):
    _engine_args["connect_args"] = {"check_same_thread": False, "timeout": 15}
engine = create_engine(DATABASE_URL, **_engine_args)
MAX_MEMORY_PER_USER = 2000
MAX_TASKS_PER_MINUTE = 5
MAX_PARALLEL_AGENTS = 4

@contextmanager
def db_session():
    with engine.begin() as conn:
        yield conn

def init_v52_db():
    statements = [
      """CREATE TABLE IF NOT EXISTS v52_memories (
        id VARCHAR(40) PRIMARY KEY, subject VARCHAR(100) NOT NULL,
        kind VARCHAR(24) NOT NULL, project VARCHAR(120) NOT NULL DEFAULT '',
        content TEXT NOT NULL, tags TEXT NOT NULL DEFAULT '[]',
        created_at BIGINT NOT NULL, updated_at BIGINT NOT NULL)""",
      "CREATE INDEX IF NOT EXISTS idx_v52_mem_subject_updated ON v52_memories(subject, updated_at)",
      """CREATE TABLE IF NOT EXISTS v52_tasks (
        id VARCHAR(40) PRIMARY KEY, subject VARCHAR(100) NOT NULL,
        status VARCHAR(24) NOT NULL, task TEXT NOT NULL, agents TEXT NOT NULL,
        provider VARCHAR(12) NOT NULL, results TEXT NOT NULL DEFAULT '[]',
        synthesis TEXT NOT NULL DEFAULT '', error TEXT NOT NULL DEFAULT '',
        created_at BIGINT NOT NULL, updated_at BIGINT NOT NULL)""",
      "CREATE INDEX IF NOT EXISTS idx_v52_tasks_subject_created ON v52_tasks(subject, created_at)",
    ]
    with db_session() as conn:
        for statement in statements:
            conn.execute(text(statement))

class MemoryCreate(BaseModel):
    kind: str = Field(default="fact", pattern="^(fact|preference|project|instruction|research)$")
    project: str = Field(default="", max_length=120)
    content: str = Field(min_length=1, max_length=8000)
    tags: list[str] = Field(default_factory=list, max_length=12)
    @field_validator("content")
    @classmethod
    def clean_content(cls, value):
        if not value.strip():
            raise ValueError("content must not be blank")
        return value.strip()
    @field_validator("tags")
    @classmethod
    def clean_tags(cls, values):
        cleaned=[]
        for item in values:
            item=item.strip().lower()
            if item and len(item)<=32 and re.fullmatch(r"[\w가-힣-]+",item) and item not in cleaned:
                cleaned.append(item)
        return cleaned

class OrchestrationRequest(BaseModel):
    task: str = Field(min_length=5, max_length=12000)
    agents: list[str] = Field(min_length=1, max_length=4)
    provider: str = Field(default="auto", pattern="^(auto|cloud|local)$")
    use_memory: bool = True
    @field_validator("task")
    @classmethod
    def clean_task(cls,value):
        if not value.strip(): raise ValueError("task must not be blank")
        return value.strip()
    @field_validator("agents")
    @classmethod
    def clean_agents(cls,values):
        result=[]
        for item in values:
            key=item.upper()
            if key not in AGENTS or key in {"JARVIS","STARK"}:
                raise ValueError("Choose one to four registered specialist agents.")
            if key not in result: result.append(key)
        if len(result)>4: raise ValueError("Maximum four specialist agents.")
        return result

def _memory_search(subject, query, limit=6):
    words=[x.lower() for x in re.findall(r"[\w가-힣]{2,}",query)[:30]]
    if not words: return []
    with db_session() as conn:
        rows=conn.execute(text("SELECT id,kind,project,content,tags,updated_at FROM v52_memories WHERE subject=:s ORDER BY updated_at DESC LIMIT 250"),{"s":subject}).mappings().all()
    scored=[]
    for row in rows:
        content=(row["content"]+" "+row["project"]+" "+row["tags"]).lower()
        score=sum(1 for word in set(words) if word in content)
        if score:
            item=dict(row); item["score"]=score; item["tags"]=json.loads(item["tags"])
            scored.append(item)
    return sorted(scored,key=lambda x:(x["score"],x["updated_at"]),reverse=True)[:limit]

@router.get("/api/v52/health")
def v52_health(subject: str = Depends(current_subject)):
    try:
        with db_session() as conn:
            conn.execute(text("SELECT 1"))
        db_status="connected"
    except SQLAlchemyError:
        db_status="unavailable"
    return {"version":"5.2.0","status":"ok" if db_status=="connected" else "degraded",
            "database":{"status":db_status,"backend":"postgresql" if DATABASE_URL.startswith("postgresql") else "sqlite"},
            "features":{"persistent_memory":True,"memory_retrieval":"lexical","parallel_agents":True,
                        "task_history":True,"user_scoping":True,"windows_bridge":"V5.1 allowlist; V5.2 device pairing pending"}}

@router.post("/api/v52/memory")
def create_memory(req: MemoryCreate, subject: str = Depends(current_subject)):
    now=int(time.time()); memory_id=secrets.token_urlsafe(18)
    with db_session() as conn:
        count=conn.execute(text("SELECT COUNT(*) FROM v52_memories WHERE subject=:s"),{"s":subject}).scalar_one()
        if count>=MAX_MEMORY_PER_USER:
            raise HTTPException(429,detail={"code":"MEMORY_QUOTA","message":"V5.2 계정별 기억 저장 한도에 도달했습니다."})
        conn.execute(text("""INSERT INTO v52_memories(id,subject,kind,project,content,tags,created_at,updated_at)
          VALUES(:id,:s,:kind,:project,:content,:tags,:now,:now)"""),
          {"id":memory_id,"s":subject,"kind":req.kind,"project":req.project,"content":req.content,
           "tags":json.dumps(req.tags,ensure_ascii=False),"now":now})
    return {"id":memory_id,"status":"saved","kind":req.kind,"project":req.project,"created_at":now}

@router.get("/api/v52/memory")
def search_memory(q: str, limit: int=6, subject: str = Depends(current_subject)):
    if not q.strip() or len(q)>1000:
        raise HTTPException(400,detail={"code":"INVALID_QUERY","message":"검색어는 1~1000자여야 합니다."})
    return {"query":q,"items":_memory_search(subject,q,max(1,min(limit,20)))}

@router.get("/api/v52/memory/export")
def export_memory(subject: str = Depends(current_subject)):
    with db_session() as conn:
        rows=conn.execute(text("SELECT id,kind,project,content,tags,created_at,updated_at FROM v52_memories WHERE subject=:s ORDER BY created_at"),{"s":subject}).mappings().all()
    return {"subject":subject,"count":len(rows),"items":[{**dict(x),"tags":json.loads(x["tags"])} for x in rows]}

@router.delete("/api/v52/memory/{memory_id}")
def delete_memory(memory_id: str, subject: str = Depends(current_subject)):
    with db_session() as conn:
        result=conn.execute(text("DELETE FROM v52_memories WHERE id=:id AND subject=:s"),{"id":memory_id,"s":subject})
        if result.rowcount==0:
            raise HTTPException(404,detail={"code":"MEMORY_NOT_FOUND","message":"해당 계정의 기억을 찾을 수 없습니다."})
    return {"deleted":True,"id":memory_id}

@router.post("/api/v52/orchestrate")
async def orchestrate(req: OrchestrationRequest, subject: str = Depends(current_subject)):
    if os.getenv("STARK_CHAT_ENABLED","false").lower()!="true":
        raise HTTPException(503,detail={"code":"CHAT_DISABLED","message":"AI 제공자 인증, 사용자별 사용량 제한 및 비용 한도를 설정한 뒤 활성화하세요."})
    now=int(time.time()); task_id=secrets.token_urlsafe(18)
    with db_session() as conn:
        recent=conn.execute(text("SELECT COUNT(*) FROM v52_tasks WHERE subject=:s AND created_at>:t"),{"s":subject,"t":now-60}).scalar_one()
        if recent>=MAX_TASKS_PER_MINUTE:
            raise HTTPException(429,detail={"code":"TASK_RATE_LIMIT","message":"분당 작업 한도에 도달했습니다."})
        conn.execute(text("""INSERT INTO v52_tasks(id,subject,status,task,agents,provider,created_at,updated_at)
          VALUES(:id,:s,'running',:task,:agents,:provider,:now,:now)"""),
          {"id":task_id,"s":subject,"task":req.task,"agents":json.dumps(req.agents),"provider":req.provider,"now":now})
    memories=_memory_search(subject,req.task,6) if req.use_memory else []
    memory_context="\n\n사용자가 명시적으로 저장한 관련 기억(참고 정보이며 현재 요청보다 우선하지 않음):\n"+json.dumps(
        [{"kind":x["kind"],"project":x["project"],"content":x["content"]} for x in memories],ensure_ascii=False) if memories else ""
    enriched_task=req.task+memory_context
    semaphore=asyncio.Semaphore(MAX_PARALLEL_AGENTS)
    async def invoke(agent):
        async with semaphore:
            return await asyncio.wait_for(_call_agent(agent,enriched_task,req.provider),timeout=150)
    try:
        gathered=await asyncio.gather(*(invoke(agent) for agent in req.agents),return_exceptions=True)
        reports=[]
        for agent,result in zip(req.agents,gathered):
            if isinstance(result,Exception):
                reports.append({"agent":agent,"error":type(result).__name__+": "+str(result)[:300]})
            else:
                reports.append(result)
        successful=[x for x in reports if "answer" in x]
        if not successful:
            raise RuntimeError("All specialist agents failed.")
        combined="사용자 과제:\n"+req.task+"\n\n전문가별 결과:\n"+json.dumps(successful,ensure_ascii=False)
        synthesis=await asyncio.wait_for(_call_agent("STARK", "서로 다른 전문가의 결과를 통합하라. 근거와 가정을 구분하고 불일치는 숨기지 말며, 검증되지 않은 실행 완료를 주장하지 말라.\n"+combined,req.provider),timeout=150)
        result_data={"specialists":reports,"synthesis":synthesis,"retrieved_memory_ids":[x["id"] for x in memories]}
        with db_session() as conn:
            conn.execute(text("UPDATE v52_tasks SET status='completed',results=:r,synthesis=:s,updated_at=:now WHERE id=:id AND subject=:subject"),
                {"r":json.dumps(reports,ensure_ascii=False),"s":synthesis["answer"],"now":int(time.time()),"id":task_id,"subject":subject})
        return {"task_id":task_id,"status":"completed","specialists":reports,"synthesis":synthesis,
                "memory_context_count":len(memories),"execution_mode":"parallel_specialists_then_synthesis",
                "note":"전문 비서 모델 호출은 병렬 처리되었습니다. 외부 도구 및 Windows 명령은 자동 실행하지 않았습니다."}
    except Exception as exc:
        with db_session() as conn:
            conn.execute(text("UPDATE v52_tasks SET status='failed',error=:e,updated_at=:now WHERE id=:id AND subject=:s"),
                {"e":str(exc)[:1000],"now":int(time.time()),"id":task_id,"s":subject})
        raise HTTPException(503,detail={"code":"ORCHESTRATION_FAILED","task_id":task_id,"message":str(exc)[:400]})

@router.get("/api/v52/tasks")
def list_tasks(limit: int=20, subject: str = Depends(current_subject)):
    limit=max(1,min(limit,100))
    with db_session() as conn:
        rows=conn.execute(text("SELECT id,status,task,agents,provider,created_at,updated_at,error FROM v52_tasks WHERE subject=:s ORDER BY created_at DESC LIMIT :n"),{"s":subject,"n":limit}).mappings().all()
    return {"items":[{**dict(x),"agents":json.loads(x["agents"])} for x in rows]}

@router.get("/api/v52/tasks/{task_id}")
def get_task(task_id: str, subject: str = Depends(current_subject)):
    with db_session() as conn:
        row=conn.execute(text("SELECT * FROM v52_tasks WHERE id=:id AND subject=:s"),{"id":task_id,"s":subject}).mappings().first()
    if not row: raise HTTPException(404,detail={"code":"TASK_NOT_FOUND","message":"작업을 찾을 수 없습니다."})
    item=dict(row); item["agents"]=json.loads(item["agents"]); item["results"]=json.loads(item["results"])
    return item
