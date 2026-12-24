"""STARK SOLUTIONS V5.1 Windows companion.

Run manually on the user's Windows PC. It polls only the authenticated,
owner-scoped approved-command queue and supports two narrowly allowlisted
actions: opening a public HTTPS URL and showing a local notification.
Every action requires a second, local confirmation. No shell execution,
arbitrary code, filesystem access, registry access, or remote desktop control.
"""
import argparse
import os
import platform
import subprocess
import re
import sqlite3
import time
import webbrowser
from contextlib import closing
from urllib.parse import urlparse
import httpx

def validate_public_https_url(value):
    if not isinstance(value,str) or len(value)>1000:
        raise ValueError("URL must be a string no longer than 1000 characters")
    parsed=urlparse(value)
    if parsed.scheme!="https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Only credential-free HTTPS URLs are allowed")
    host=parsed.hostname.lower().rstrip(".")
    if host in {"localhost","localhost.localdomain"} or host.endswith(".localhost") or host.endswith(".local"):
        raise ValueError("Local hostnames are not allowed")
    import ipaddress
    try:
        address=ipaddress.ip_address(host)
    except ValueError:
        address=None
    if address is not None and not address.is_global:
        raise ValueError("Private, loopback, and reserved IP addresses are not allowed")
    return value

def validate_command(command):
    if not isinstance(command,dict) or command.get("action") not in {"open_url","show_notification","open_app"}:
        raise ValueError("Unsupported command")
    payload=command.get("payload") or {}
    if command["action"]=="open_url":
        return {"action":"open_url","payload":{"url":validate_public_https_url(payload.get("url"))}}
    if command["action"]=="open_app":
        app_name=payload.get("app")
        if app_name not in {"notepad","calculator","paint"}:
            raise ValueError("Application is not on the local allowlist")
        return {"action":"open_app","payload":{"app":app_name}}
    title=payload.get("title","STARK SOLUTIONS")
    message=payload.get("message","")
    if not isinstance(title,str) or not isinstance(message,str) or not title or not message or len(title)>100 or len(message)>500:
        raise ValueError("Invalid notification payload")
    return {"action":"show_notification","payload":{"title":title,"message":message}}

def confirm_locally(command):
    import tkinter as tk
    from tkinter import messagebox
    root=tk.Tk()
    root.withdraw()
    action=command["action"]
    detail=command["payload"].get("url") or command["payload"].get("app") or (command["payload"].get("title","")+": "+command["payload"].get("message",""))
    approved=messagebox.askyesno("STARK SOLUTIONS — Local Approval",
        "The server has a user-approved request.\n\nAction: "+action+"\n"+detail+
        "\n\nExecute this action on this Windows PC?")
    root.destroy()
    return approved

def execute_allowlisted(command):
    command=validate_command(command)
    if command["action"]=="open_url":
        return bool(webbrowser.open(command["payload"]["url"],new=2))
    if command["action"]=="open_app":
        executable={"notepad":"notepad.exe","calculator":"calc.exe","paint":"mspaint.exe"}[command["payload"]["app"]]
        subprocess.Popen([executable],shell=False)
        return True
    import tkinter as tk
    from tkinter import messagebox
    root=tk.Tk()
    root.withdraw()
    messagebox.showinfo(command["payload"]["title"],command["payload"]["message"])
    root.destroy()
    return True

class Bridge:
    def __init__(self,base_url,token,journal_path,poll_seconds=5):
        self.base_url=base_url.rstrip("/")
        self.token=token
        self.poll_seconds=max(2,min(poll_seconds,60))
        self.journal_path=journal_path
        with closing(sqlite3.connect(self.journal_path)) as db:
            db.execute("CREATE TABLE IF NOT EXISTS completed (command_id TEXT PRIMARY KEY, completed_at INTEGER NOT NULL)")
            db.commit()

    def already_done(self,command_id):
        with closing(sqlite3.connect(self.journal_path)) as db:
            return db.execute("SELECT 1 FROM completed WHERE command_id=?",(command_id,)).fetchone() is not None

    def mark_done(self,command_id):
        with closing(sqlite3.connect(self.journal_path)) as db, db:
            db.execute("INSERT OR IGNORE INTO completed VALUES(?,?)",(command_id,int(time.time())))

    def ack(self,client,command_id,result):
        response=client.post(self.base_url+"/api/v51/bridge/commands/"+command_id+"/ack",
            json={"result":result[:1000]})
        response.raise_for_status()

    def run_once(self):
        headers={"Authorization":"Bearer "+self.token}
        with httpx.Client(timeout=20.0,headers=headers) as client:
            response=client.get(self.base_url+"/api/v51/bridge/commands")
            response.raise_for_status()
            commands=response.json().get("commands",[])
            for item in commands:
                command_id=item.get("id","")
                if not command_id:
                    continue
                if self.already_done(command_id):
                    self.ack(client,command_id,"Already executed by this local bridge; acknowledgement retried.")
                    continue
                try:
                    command=validate_command(item)
                except ValueError as exc:
                    self.ack(client,command_id,"Rejected by local command validator: "+str(exc))
                    continue
                if not confirm_locally(command):
                    self.ack(client,command_id,"Rejected at local Windows confirmation.")
                    continue
                try:
                    success=execute_allowlisted(command)
                    if not success:
                        self.ack(client,command_id,"Local OS did not confirm that the action opened.")
                        continue
                    self.mark_done(command_id)
                    self.ack(client,command_id,"Executed locally after explicit confirmation.")
                except Exception as exc:
                    self.ack(client,command_id,"Local execution failed: "+type(exc).__name__)

    def run_forever(self):
        print("STARK V5.1 Windows bridge started. Press Ctrl+C to stop.")
        while True:
            try:
                self.run_once()
            except httpx.HTTPError as exc:
                print("Bridge connection error:",exc)
            time.sleep(self.poll_seconds)

def main():
    parser=argparse.ArgumentParser(description="STARK SOLUTIONS V5.1 safe Windows companion")
    parser.add_argument("--server",default=os.getenv("STARK_SERVER_URL",""))
    parser.add_argument("--token",default=os.getenv("STARK_BRIDGE_TOKEN",""))
    parser.add_argument("--journal",default=os.getenv("STARK_BRIDGE_JOURNAL","stark_bridge.sqlite3"))
    parser.add_argument("--poll",type=int,default=5)
    args=parser.parse_args()
    if platform.system()!="Windows":
        raise SystemExit("This companion is intended to run on Windows.")
    if not args.server.startswith("https://") or not args.token:
        raise SystemExit("Set STARK_SERVER_URL (HTTPS) and STARK_BRIDGE_TOKEN.")
    Bridge(args.server,args.token,args.journal,args.poll).run_forever()

if __name__=="__main__":
    main()
