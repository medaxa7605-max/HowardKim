"""V8 unified AI operating environment: saved workflows and bounded agent execution."""
import asyncio,json,secrets,time
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field,field_validator
from sqlalchemy import text
from v51_routes import current_subject,_audit
from v52_routes import db_session,_memory_search,_call_agent
from v5_routes import AGENTS

router=APIRouter()
MAX_WORKFLOW_STEPS=8
MAX_WORKFLOW_RUNS_PER_HOUR=3

def init_v8_db():
    with db_session() as conn:
        conn.execute(text("""CREATE TABLE IF NOT EXISTS v8_workflows(
          id VARCHAR(48) PRIMARY KEY,subject VARCHAR(100) NOT NULL,name VARCHAR(160) NOT NULL,
          description TEXT NOT NULL,steps TEXT NOT NULL,created_at BIGINT NOT NULL,updated_at BIGINT NOT NULL)"""))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_v8_workflows_subject ON v8_workflows(subject,updated_at)"))
        conn.execute(text("""CREATE TABLE IF NOT EXISTS v8_runs(
          id VARCHAR(48) PRIMARY KEY,subject VARCHAR(100) NOT NULL,workflow_id VARCHAR(48) NOT NULL,
          status VARCHAR(24) NOT NULL,results TEXT NOT NULL DEFAULT '[]',error TEXT NOT NULL DEFAULT '',
          created_at BIGINT NOT NULL,updated_at BIGINT NOT NULL)"""))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_v8_runs_subject ON v8_runs(subject,created_at)"))

class WorkflowStep(BaseModel):
    agent:str
    task:str=Field(min_length=5,max_length=6000)
    @field_validator("agent")
    @classmethod
    def validate_agent(cls,value):
        value=value.upper()
        if value not in AGENTS or value in {"STARK","JARVIS"}:
            raise ValueError("Choose a registered specialist agent.")
        return value

class WorkflowCreate(BaseModel):
    name:str=Field(min_length=2,max_length=160)
    description:str=Field(default="",max_length=2000)
    steps:list[WorkflowStep]=Field(min_length=1,max_length=MAX_WORKFLOW_STEPS)

@router.get("/api/v8/health")
def v8_health(subject:str=Depends(current_subject)):
    return {"version":"8.0.0","status":"ready","subject":subject,
      "components":["agent_orchestrator","workflow_engine","persistent_memory","research_knowledge_graph","device_security","windows_desktop_policy"],
      "execution_policy":"AI analysis only; external side effects require separate approval"}

@router.post("/api/v8/workflows")
def create_workflow(req:WorkflowCreate,subject:str=Depends(current_subject)):
    wid="wf_"+secrets.token_urlsafe(15); now=int(time.time())
    steps=[x.model_dump() for x in req.steps]
    with db_session() as conn:
        conn.execute(text("INSERT INTO v8_workflows(id,subject,name,description,steps,created_at,updated_at) VALUES(:id,:s,:n,:d,:steps,:t,:t)"),
          {"id":wid,"s":subject,"n":req.name,"d":req.description,"steps":json.dumps(steps,ensure_ascii=False),"t":now})
    return {"id":wid,"name":req.name,"step_count":len(steps),"status":"saved"}

@router.get("/api/v8/workflows")
def list_workflows(subject:str=Depends(current_subject)):
    with db_session() as conn:
        rows=conn.execute(text("SELECT id,name,description,steps,created_at,updated_at FROM v8_workflows WHERE subject=:s ORDER BY updated_at DESC"),{"s":subject}).mappings().all()
    return {"items":[{**dict(x),"steps":json.loads(x["steps"])} for x in rows]}

@router.post("/api/v8/workflows/{workflow_id}/run")
async def run_workflow(workflow_id:str,subject:str=Depends(current_subject)):
    if __import__("os").getenv("STARK_CHAT_ENABLED","false").lower()!="true":
        raise HTTPException(503,detail={"code":"CHAT_DISABLED","message":"AI 공급자 인증과 비용 제한을 구성한 뒤 활성화하세요."})
    now=int(time.time()); run_id="run_"+secrets.token_urlsafe(15)
    with db_session() as conn:
        wf=conn.execute(text("SELECT * FROM v8_workflows WHERE id=:id AND subject=:s"),{"id":workflow_id,"s":subject}).mappings().first()
        if not wf: raise HTTPException(404,detail={"code":"WORKFLOW_NOT_FOUND","message":"워크플로를 찾을 수 없습니다."})
        recent=conn.execute(text("SELECT COUNT(*) FROM v8_runs WHERE subject=:s AND created_at>:t"),{"s":subject,"t":now-3600}).scalar_one()
        if recent>=MAX_WORKFLOW_RUNS_PER_HOUR:
            raise HTTPException(429,detail={"code":"WORKFLOW_RATE_LIMIT","message":"시간당 워크플로 실행 한도에 도달했습니다."})
        conn.execute(text("INSERT INTO v8_runs(id,subject,workflow_id,status,created_at,updated_at) VALUES(:id,:s,:w,'running',:t,:t)"),
          {"id":run_id,"s":subject,"w":workflow_id,"t":now})
    steps=json.loads(wf["steps"]); context=[]
    memories=_memory_search(subject,wf["name"]+" "+wf["description"],5)
    try:
        for index,step in enumerate(steps,1):
            prompt=step["task"]+"\n\n이전 단계 결과(참고 정보):\n"+json.dumps(context,ensure_ascii=False)
            if index==1 and memories:
                prompt+="\n\n사용자가 저장한 관련 기억:\n"+json.dumps([{"content":m["content"],"project":m["project"]} for m in memories],ensure_ascii=False)
            result=await asyncio.wait_for(_call_agent(step["agent"],prompt,"auto"),timeout=150)
            context.append({"step":index,"agent":step["agent"],"answer":result["answer"],"model":result["model"]})
        with db_session() as conn:
            conn.execute(text("UPDATE v8_runs SET status='completed',results=:r,updated_at=:t WHERE id=:id AND subject=:s"),
              {"r":json.dumps(context,ensure_ascii=False),"t":int(time.time()),"id":run_id,"s":subject})
        _audit(subject,"v8_workflow_completed",workflow_id)
        return {"run_id":run_id,"workflow_id":workflow_id,"status":"completed","steps":context,"memory_context_count":len(memories),
                "execution_note":"워크플로는 AI 분석 단계만 수행했습니다. 외부 시스템 변경과 Windows 동작은 실행하지 않았습니다."}
    except Exception as exc:
        with db_session() as conn:
            conn.execute(text("UPDATE v8_runs SET status='failed',error=:e,updated_at=:t WHERE id=:id AND subject=:s"),
              {"e":str(exc)[:1000],"t":int(time.time()),"id":run_id,"s":subject})
        raise HTTPException(503,detail={"code":"WORKFLOW_FAILED","run_id":run_id,"message":str(exc)[:300]})

@router.get("/api/v8/runs")
def list_runs(limit:int=20,subject:str=Depends(current_subject)):
    limit=max(1,min(limit,100))
    with db_session() as conn:
        rows=conn.execute(text("SELECT id,workflow_id,status,results,error,created_at,updated_at FROM v8_runs WHERE subject=:s ORDER BY created_at DESC LIMIT :n"),{"s":subject,"n":limit}).mappings().all()
    return {"items":[{**dict(x),"results":json.loads(x["results"])} for x in rows]}
