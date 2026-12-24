"""STARK SOLUTIONS V5.1 unified services: signed sessions, scoped memory,
multi-agent delegation, and an approval queue for a future Windows bridge.
No arbitrary shell or filesystem execution is exposed by the web API.
"""
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field, field_validator

from v5_routes import AGENTS, ChatRequest, _cloud, _local, provider_status

router = APIRouter()
DB = os.getenv("STARK_V51_DB", "stark_v51.sqlite3")
MAX_MEMORY = 500
TOKEN_TTL = min(max(int(os.getenv("STARK_SESSION_TTL", "86400")), 300), 604800)

def _db():
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    return db

def init_v51_db():
    with closing(_db()) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS memories(
          id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT NOT NULL,
          kind TEXT NOT NULL, content TEXT NOT NULL, project TEXT NOT NULL DEFAULT '',
          created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_memories_subject ON memories(subject, updated_at DESC);
        CREATE TABLE IF NOT EXISTS action_requests(
          id TEXT PRIMARY KEY, subject TEXT NOT NULL, action TEXT NOT NULL,
          payload TEXT NOT NULL, status TEXT NOT NULL, created_at INTEGER NOT NULL,
          updated_at INTEGER NOT NULL, result TEXT NOT NULL DEFAULT ''
        );
        CREATE INDEX IF NOT EXISTS idx_actions_subject ON action_requests(subject,status,created_at);
        CREATE TABLE IF NOT EXISTS audit_events(
          id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT NOT NULL,
          event TEXT NOT NULL, object_id TEXT NOT NULL DEFAULT '',
          created_at INTEGER NOT NULL, detail TEXT NOT NULL DEFAULT ''
        );
        """)
        db.commit()

def _audit(subject, event, object_id="", detail=""):
    with closing(_db()) as db, db:
        db.execute("INSERT INTO audit_events(subject,event,object_id,created_at,detail) VALUES(?,?,?,?,?)",
                   (subject,event,object_id,int(time.time()),detail[:500]))

def _b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def _unb64(value):
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))

def _signing_secret():
    secret = os.getenv("STARK_AUTH_SIGNING_SECRET", "")
    if len(secret) < 32:
        raise HTTPException(503, detail={"code":"AUTH_NOT_CONFIGURED","message":"STARK_AUTH_SIGNING_SECRET에 32자 이상의 무작위 비밀값을 설정해야 합니다."})
    return secret.encode()

def _issue_token(subject):
    payload = _b64(json.dumps({"sub":subject,"exp":int(time.time())+TOKEN_TTL,"nonce":secrets.token_hex(8)},separators=(",",":")).encode())
    signature = _b64(hmac.new(_signing_secret(),payload.encode(),hashlib.sha256).digest())
    return payload + "." + signature

def current_subject(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401,detail={"code":"AUTH_REQUIRED","message":"Bearer 세션 토큰이 필요합니다."})
    token=authorization[7:].strip()
    try:
        payload, signature = token.split(".",1)
        expected=_b64(hmac.new(_signing_secret(),payload.encode(),hashlib.sha256).digest())
        if not hmac.compare_digest(signature,expected):
            raise ValueError("signature")
        data=json.loads(_unb64(payload))
        if int(data.get("exp",0)) < int(time.time()):
            raise ValueError("expired")
        subject=data["sub"]
        if not re.fullmatch(r"[A-Za-z0-9_.@-]{3,80}",subject):
            raise ValueError("subject")
        return subject
    except (ValueError,KeyError,TypeError,json.JSONDecodeError):
        raise HTTPException(401,detail={"code":"INVALID_SESSION","message":"세션 토큰이 유효하지 않거나 만료되었습니다."})

class SessionRequest(BaseModel):
    bootstrap_key: str = Field(min_length=1,max_length=256)
    subject: str = Field(min_length=3,max_length=80)
    @field_validator("subject")
    @classmethod
    def valid_subject(cls,value):
        if not re.fullmatch(r"[A-Za-z0-9_.@-]{3,80}",value):
            raise ValueError("subject must be a simple account identifier")
        return value

class MemoryRequest(BaseModel):
    kind: Literal["preference","project","fact","instruction"] = "fact"
    content: str = Field(min_length=1,max_length=4000)
    project: str = Field(default="",max_length=120)
    @field_validator("content")
    @classmethod
    def nonblank(cls,value):
        if not value.strip(): raise ValueError("content must not be blank")
        return value.strip()

class OrchestrateRequest(BaseModel):
    task: str = Field(min_length=5,max_length=10000)
    agents: list[str] = Field(min_length=1,max_length=3)
    provider: Literal["auto","cloud","local"] = "auto"
    @field_validator("task")
    @classmethod
    def task_nonblank(cls,value):
        if not value.strip(): raise ValueError("task must not be blank")
        return value.strip()
    @field_validator("agents")
    @classmethod
    def validate_agents(cls,value):
        cleaned=[]
        for item in value:
            key=item.upper()
            if key not in AGENTS or key=="JARVIS":
                raise ValueError("Choose one to three registered specialist agents, excluding JARVIS.")
            if key not in cleaned: cleaned.append(key)
        return cleaned

class ActionProposal(BaseModel):
    action: Literal["open_url","show_notification","open_app"]
    payload: dict
    @field_validator("payload")
    @classmethod
    def validate_payload(cls,value,info):
        return value

class ActionResult(BaseModel):
    result: str = Field(default="",max_length=1000)

@router.post("/api/v51/session")
def create_session(req: SessionRequest):
    bootstrap=os.getenv("STARK_AUTH_BOOTSTRAP_KEY","")
    if not bootstrap or not hmac.compare_digest(req.bootstrap_key,bootstrap):
        raise HTTPException(401,detail={"code":"BOOTSTRAP_REJECTED","message":"세션 발급 자격 증명이 올바르지 않습니다."})
    token=_issue_token(req.subject)
    _audit(req.subject,"session_issued")
    return {"access_token":token,"token_type":"bearer","expires_in":TOKEN_TTL,
            "subject":req.subject,"warning":"브라우저 localStorage에 장기 토큰을 저장하지 마세요. HTTPS와 비밀키 회전 정책을 적용하세요."}

@router.get("/api/v51/me")
def whoami(subject: str = Depends(current_subject)):
    return {"subject":subject,"permissions":["memory:own","actions:own","orchestrate"],"version":"5.1.0"}

@router.post("/api/v51/memory")
def save_memory(req: MemoryRequest, subject: str = Depends(current_subject)):
    now=int(time.time())
    with closing(_db()) as db, db:
        count=db.execute("SELECT COUNT(*) FROM memories WHERE subject=?",(subject,)).fetchone()[0]
        if count>=MAX_MEMORY:
            raise HTTPException(429,detail={"code":"MEMORY_LIMIT","message":"계정별 기억 저장 한도에 도달했습니다."})
        cur=db.execute("INSERT INTO memories(subject,kind,content,project,created_at,updated_at) VALUES(?,?,?,?,?,?)",
                       (subject,req.kind,req.content,req.project,now,now))
        memory_id=cur.lastrowid
    _audit(subject,"memory_created",str(memory_id),req.kind)
    return {"id":memory_id,"kind":req.kind,"content":req.content,"project":req.project,"created_at":now}

@router.get("/api/v51/memory")
def list_memories(project: str | None = None, limit: int = 100, subject: str = Depends(current_subject)):
    limit=max(1,min(limit,200))
    with closing(_db()) as db:
        if project:
            rows=db.execute("SELECT id,kind,content,project,created_at,updated_at FROM memories WHERE subject=? AND project=? ORDER BY updated_at DESC LIMIT ?",
                            (subject,project,limit)).fetchall()
        else:
            rows=db.execute("SELECT id,kind,content,project,created_at,updated_at FROM memories WHERE subject=? ORDER BY updated_at DESC LIMIT ?",
                            (subject,limit)).fetchall()
    return {"items":[dict(x) for x in rows]}

@router.delete("/api/v51/memory/{memory_id}")
def delete_memory(memory_id: int, subject: str = Depends(current_subject)):
    with closing(_db()) as db, db:
        cur=db.execute("DELETE FROM memories WHERE id=? AND subject=?",(memory_id,subject))
        if cur.rowcount==0:
            raise HTTPException(404,detail={"code":"MEMORY_NOT_FOUND","message":"해당 계정의 기억을 찾을 수 없습니다."})
    _audit(subject,"memory_deleted",str(memory_id))
    return {"deleted":True,"id":memory_id}

async def _call_agent(agent,task,provider):
    role=AGENTS[agent]["system"]
    prompt=ChatRequest(agent=agent,provider=provider,message=task,history=[])
    messages=[{"role":"system","content":role+"\n다음은 사용자가 승인한 연구 과제다. 제공된 입력만 사용하고 실행하지 않은 작업을 실행했다고 주장하지 말라."},
              {"role":"user","content":task}]
    mode=provider
    status=provider_status()
    if mode=="auto":
        mode=os.getenv("STARK_DEFAULT_PROVIDER","auto").lower()
        if mode not in ("cloud","local"):
            mode="cloud" if status["cloud_configured"] else "local"
    if mode=="cloud":
        answer,model=await _cloud(messages)
    else:
        answer,model=await _local(messages)
    return {"agent":agent,"model":model,"provider":mode,"answer":answer}

@router.post("/api/v51/orchestrate")
async def orchestrate(req: OrchestrateRequest, subject: str = Depends(current_subject)):
    if os.getenv("STARK_CHAT_ENABLED","false").lower()!="true":
        raise HTTPException(503,detail={"code":"CHAT_DISABLED","message":"AI 사용을 활성화하기 전에 인증·사용량 제한을 구성하세요."})
    reports=[]
    try:
        for agent in req.agents:
            reports.append(await _call_agent(agent,req.task,req.provider))
        synthesis="사용자 과제:\n"+req.task+"\n\n전문 비서 분석:\n"
        for item in reports:
            synthesis+=f"\n[{item['agent']}]\n{item['answer']}\n"
        final=await _call_agent("STARK", "다음 전문 분석을 통합해 한국어 최종 보고서를 작성하라. 서로 다른 결론은 표시하고 근거가 없는 주장은 채택하지 말라.\n"+synthesis,req.provider)
        _audit(subject,"multi_agent_completed",detail=",".join(req.agents))
        return {"status":"completed","task":req.task,"delegated_to":reports,"synthesis":final,
                "execution_note":"전문 에이전트는 순차 호출되었으며, 별도 외부 도구나 Windows 작업은 실행되지 않았습니다."}
    except Exception as exc:
        _audit(subject,"multi_agent_failed",detail=type(exc).__name__)
        if isinstance(exc,HTTPException): raise
        raise HTTPException(503,detail={"code":"ORCHESTRATION_FAILED","message":str(exc)[:300]})

@router.post("/api/v51/actions")
def propose_action(req: ActionProposal, subject: str = Depends(current_subject)):
    payload=dict(req.payload)
    if req.action=="open_url":
        url=payload.get("url","")
        if not isinstance(url,str) or not re.fullmatch(r"https://[^\s]{1,1000}",url):
            raise HTTPException(400,detail={"code":"INVALID_ACTION","message":"open_url은 https URL만 허용합니다."})
        payload={"url":url}
    elif req.action=="show_notification":
        title=payload.get("title","STARK SOLUTIONS")
        message=payload.get("message","")
        if not isinstance(title,str) or not isinstance(message,str) or len(title)>100 or not message or len(message)>500:
            raise HTTPException(400,detail={"code":"INVALID_ACTION","message":"알림 제목 또는 내용이 올바르지 않습니다."})
        payload={"title":title,"message":message}
    elif req.action=="open_app":
        app_name=payload.get("app","")
        allowed={"notepad":"notepad.exe","calculator":"calc.exe","paint":"mspaint.exe"}
        if app_name not in allowed:
            raise HTTPException(400,detail={"code":"INVALID_ACTION","message":"허용된 앱은 notepad, calculator, paint입니다."})
        payload={"app":app_name}
    now=int(time.time()); action_id=secrets.token_urlsafe(18)
    with closing(_db()) as db, db:
        db.execute("INSERT INTO action_requests(id,subject,action,payload,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",
                   (action_id,subject,req.action,json.dumps(payload,ensure_ascii=False),"pending",now,now))
    _audit(subject,"action_proposed",action_id,req.action)
    return {"id":action_id,"status":"pending_approval","action":req.action,"payload":payload,
            "message":"아직 실행되지 않았습니다. 사용자의 명시적 승인과 등록된 로컬 브리지 실행기가 필요합니다."}

@router.post("/api/v51/actions/{action_id}/approve")
def approve_action(action_id: str, subject: str = Depends(current_subject)):
    with closing(_db()) as db, db:
        cur=db.execute("UPDATE action_requests SET status='approved',updated_at=? WHERE id=? AND subject=? AND status='pending'",
                       (int(time.time()),action_id,subject))
        if cur.rowcount==0:
            raise HTTPException(404,detail={"code":"ACTION_NOT_PENDING","message":"승인 대기 중인 본인 작업을 찾을 수 없습니다."})
    _audit(subject,"action_approved",action_id)
    return {"id":action_id,"status":"approved","message":"승인 대기열에 등록했습니다. 로컬 브리지 연결 전까지 실제 PC 작업은 실행되지 않습니다."}

@router.post("/api/v51/actions/{action_id}/reject")
def reject_action(action_id: str, subject: str = Depends(current_subject)):
    with closing(_db()) as db, db:
        cur=db.execute("UPDATE action_requests SET status='rejected',updated_at=? WHERE id=? AND subject=? AND status='pending'",
                       (int(time.time()),action_id,subject))
        if cur.rowcount==0:
            raise HTTPException(404,detail={"code":"ACTION_NOT_PENDING","message":"거절할 대기 작업을 찾을 수 없습니다."})
    _audit(subject,"action_rejected",action_id)
    return {"id":action_id,"status":"rejected"}

@router.get("/api/v51/bridge/commands")
def bridge_commands(subject: str = Depends(current_subject)):
    with closing(_db()) as db:
        rows=db.execute("SELECT id,action,payload,created_at FROM action_requests WHERE subject=? AND status='approved' ORDER BY created_at LIMIT 20",(subject,)).fetchall()
    return {"commands":[{**dict(x),"payload":json.loads(x["payload"])} for x in rows],
            "note":"Allowlisted commands only. A local bridge must independently validate and confirm each command."}

@router.post("/api/v51/bridge/commands/{action_id}/ack")
def bridge_ack(action_id: str, req: ActionResult, subject: str = Depends(current_subject)):
    with closing(_db()) as db, db:
        cur=db.execute("UPDATE action_requests SET status='completed',result=?,updated_at=? WHERE id=? AND subject=? AND status='approved'",
                       (req.result,int(time.time()),action_id,subject))
        if cur.rowcount==0:
            raise HTTPException(404,detail={"code":"APPROVED_ACTION_NOT_FOUND","message":"승인된 작업을 찾을 수 없습니다."})
    _audit(subject,"action_completed",action_id,req.result[:200])
    return {"id":action_id,"status":"completed"}

@router.get("/api/v51/audit")
def audit_log(limit: int = 100, subject: str = Depends(current_subject)):
    limit=max(1,min(limit,200))
    with closing(_db()) as db:
        rows=db.execute("SELECT id,event,object_id,created_at,detail FROM audit_events WHERE subject=? ORDER BY id DESC LIMIT ?",
                        (subject,limit)).fetchall()
    return {"events":[dict(x) for x in rows]}
