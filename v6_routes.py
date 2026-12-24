"""V6 Windows desktop integration API. Desktop actions are proposals, never remote shell execution."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from v51_routes import current_subject, ActionProposal, propose_action
from v53_routes import list_devices

router=APIRouter()

@router.get("/api/v6/desktop/manifest")
def desktop_manifest(subject: str=Depends(current_subject)):
    return {"version":"6.0.0","platforms":["windows-10","windows-11"],
      "capabilities":[
       {"id":"open_url","mode":"approval_queue","risk":"low"},
       {"id":"show_notification","mode":"approval_queue","risk":"low"},
       {"id":"open_app","mode":"approval_queue","risk":"low","allowlist":["notepad","calculator","paint"]},
       {"id":"voice_input","mode":"local","risk":"low"},
       {"id":"system_status","mode":"read_only","risk":"low"}],
      "blocked":["arbitrary_shell","arbitrary_powershell","arbitrary_python","registry_write","credential_read","silent_screen_capture","remote_input"],
      "requires_local_confirmation":True}

@router.post("/api/v6/desktop/actions")
def desktop_action(req: ActionProposal, subject: str=Depends(current_subject)):
    result=propose_action(req,subject)
    return {"version":"6.0.0","queued":True,"approval":result,
            "message":"Windows companion에서 사용자 확인을 거쳐야 실행됩니다."}

@router.get("/api/v6/desktop/devices")
def desktop_devices(subject: str=Depends(current_subject)):
    result=list_devices(subject)
    return {"items":[x for x in result["items"] if x["platform"]=="windows"]}

@router.get("/api/v6/desktop/health")
def desktop_health(subject: str=Depends(current_subject)):
    result=list_devices(subject)
    return {"version":"6.0.0","status":"ready","registered_windows_devices":sum(1 for x in result["items"] if x["platform"]=="windows"),
            "execution":"local_companion_and_explicit_confirmation","arbitrary_command_execution":False}
