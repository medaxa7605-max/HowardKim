"""V5.3 security foundation: device enrollment, HMAC-authenticated heartbeats and replay defense."""
import hashlib
import hmac
import json
import secrets
import time
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from v51_routes import current_subject
from v52_routes import db_session

router=APIRouter()

def init_v53_db():
    with db_session() as conn:
        conn.execute(text("""CREATE TABLE IF NOT EXISTS v53_devices(
          id VARCHAR(48) PRIMARY KEY, subject VARCHAR(100) NOT NULL,
          name VARCHAR(100) NOT NULL, platform VARCHAR(40) NOT NULL,
          secret_hash VARCHAR(64) NOT NULL, capabilities TEXT NOT NULL,
          status VARCHAR(20) NOT NULL DEFAULT 'active',
          created_at BIGINT NOT NULL, last_seen_at BIGINT NOT NULL DEFAULT 0)"""))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_v53_devices_subject ON v53_devices(subject,created_at)"))
        conn.execute(text("""CREATE TABLE IF NOT EXISTS v53_nonces(
          device_id VARCHAR(48) NOT NULL, nonce VARCHAR(80) NOT NULL,
          seen_at BIGINT NOT NULL, PRIMARY KEY(device_id,nonce))"""))

class DeviceCreate(BaseModel):
    name: str=Field(min_length=1,max_length=100)
    platform: str=Field(default="windows",pattern="^(windows|linux|macos|android|ios|web)$")
    capabilities: list[str]=Field(default_factory=list,max_length=12)

class Heartbeat(BaseModel):
    nonce: str=Field(min_length=16,max_length=80)
    timestamp: int
    status: dict=Field(default_factory=dict)

def _device_secret(secret: str, device_id: str, timestamp: int, nonce: str, status: dict):
    body=json.dumps(status,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    payload=f"{device_id}.{timestamp}.{nonce}.{body}".encode()
    return hmac.new(secret.encode(),payload,hashlib.sha256).hexdigest()

def _authenticated_device(device_id, secret, subject=None):
    with db_session() as conn:
        row=conn.execute(text("SELECT * FROM v53_devices WHERE id=:id"),{"id":device_id}).mappings().first()
    if not row or row["status"]!="active":
        raise HTTPException(404,detail={"code":"DEVICE_NOT_FOUND","message":"등록된 활성 기기를 찾을 수 없습니다."})
    if subject is not None and row["subject"]!=subject:
        raise HTTPException(404,detail={"code":"DEVICE_NOT_FOUND","message":"등록된 활성 기기를 찾을 수 없습니다."})
    if not secret or not hmac.compare_digest(row["secret_hash"],hashlib.sha256(secret.encode()).hexdigest()):
        raise HTTPException(401,detail={"code":"DEVICE_AUTH_FAILED","message":"기기 인증에 실패했습니다."})
    return row

@router.post("/api/v53/devices")
def register_device(req: DeviceCreate, subject: str=Depends(current_subject)):
    device_id="dev_"+secrets.token_urlsafe(18)
    secret=secrets.token_urlsafe(36)
    now=int(time.time())
    caps=sorted(set(x.strip().lower() for x in req.capabilities if x.strip() and len(x)<=40))[:12]
    with db_session() as conn:
        count=conn.execute(text("SELECT COUNT(*) FROM v53_devices WHERE subject=:s AND status='active'"),{"s":subject}).scalar_one()
        if count>=10:
            raise HTTPException(429,detail={"code":"DEVICE_LIMIT","message":"계정당 활성 기기는 최대 10대입니다."})
        conn.execute(text("""INSERT INTO v53_devices(id,subject,name,platform,secret_hash,capabilities,status,created_at,last_seen_at)
          VALUES(:id,:s,:name,:platform,:hash,:caps,'active',:now,0)"""),
          {"id":device_id,"s":subject,"name":req.name,"platform":req.platform,
           "hash":hashlib.sha256(secret.encode()).hexdigest(),"caps":json.dumps(caps),"now":now})
    return {"device_id":device_id,"device_secret":secret,"status":"active",
            "warning":"기기 비밀키는 지금 한 번만 표시됩니다. 안전한 OS 비밀 저장소에 보관하세요."}

@router.get("/api/v53/devices")
def list_devices(subject: str=Depends(current_subject)):
    with db_session() as conn:
        rows=conn.execute(text("SELECT id,name,platform,capabilities,status,created_at,last_seen_at FROM v53_devices WHERE subject=:s ORDER BY created_at DESC"),{"s":subject}).mappings().all()
    return {"items":[{**dict(x),"capabilities":json.loads(x["capabilities"])} for x in rows]}

@router.delete("/api/v53/devices/{device_id}")
def revoke_device(device_id: str, subject: str=Depends(current_subject)):
    with db_session() as conn:
        result=conn.execute(text("UPDATE v53_devices SET status='revoked' WHERE id=:id AND subject=:s AND status='active'"),{"id":device_id,"s":subject})
        if result.rowcount==0:
            raise HTTPException(404,detail={"code":"DEVICE_NOT_FOUND","message":"활성 기기를 찾을 수 없습니다."})
    return {"device_id":device_id,"status":"revoked"}

@router.post("/api/v53/devices/{device_id}/heartbeat")
def device_heartbeat(device_id: str, req: Heartbeat,
                     x_device_secret: str=Header(default=""),
                     x_device_signature: str=Header(default="")):
    row=_authenticated_device(device_id,x_device_secret)
    now=int(time.time())
    if abs(now-req.timestamp)>90:
        raise HTTPException(401,detail={"code":"STALE_DEVICE_REQUEST","message":"기기 요청 시간이 허용 범위를 벗어났습니다."})
    expected=_device_secret(x_device_secret,device_id,req.timestamp,req.nonce,req.status)
    if not x_device_signature or not hmac.compare_digest(expected,x_device_signature):
        raise HTTPException(401,detail={"code":"INVALID_DEVICE_SIGNATURE","message":"기기 서명이 올바르지 않습니다."})
    safe_status={k:v for k,v in req.status.items() if k in {"online","app_version","os_version","cpu_percent","memory_percent"}}
    if len(json.dumps(safe_status))>1200:
        raise HTTPException(400,detail={"code":"STATUS_TOO_LARGE","message":"기기 상태 데이터가 너무 큽니다."})
    with db_session() as conn:
        try:
            conn.execute(text("INSERT INTO v53_nonces(device_id,nonce,seen_at) VALUES(:id,:nonce,:now)"),
                         {"id":device_id,"nonce":req.nonce,"now":now})
        except Exception:
            raise HTTPException(409,detail={"code":"REPLAY_DETECTED","message":"이미 사용한 기기 요청 nonce입니다."})
        conn.execute(text("DELETE FROM v53_nonces WHERE device_id=:id AND seen_at<:cutoff"),{"id":device_id,"cutoff":now-600})
        conn.execute(text("UPDATE v53_devices SET last_seen_at=:now WHERE id=:id AND status='active'"),{"now":now,"id":device_id})
    return {"device_id":device_id,"accepted":True,"server_time":now,"status":safe_status}

@router.get("/api/v53/security/policy")
def security_policy(subject: str=Depends(current_subject)):
    return {"version":"5.3.0","subject":subject,"principles":["least_privilege","tenant_isolation","signed_device_requests","nonce_replay_protection","explicit_user_approval"],
            "device_limits":{"active_per_user":10,"clock_skew_seconds":90,"nonce_retention_seconds":600},
            "windows_execution":"allowlisted commands only; local confirmation required",
            "not_implemented":["oauth_oidc_identity_provider","hardware_attestation","enterprise_sso"]}
