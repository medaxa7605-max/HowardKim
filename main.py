"""STARK SOLUTIONS V2.0 — EARTH-1438."""
import os
import json
import sqlite3
import urllib.request
from contextlib import closing

AGENTS = {
    "JARVIS": "General assistant and system coordination",
    "FRIDAY": "Analysis and productivity",
    "EDITH": "Defensive security and information analysis",
    "KAREN": "Contextual assistance",
    "TADASHI": "Scientific research and computation",
    "STARK": "Unified research and engineering assistant",
}
MODEL = os.getenv("STARK_MODEL", "llama3.2")
DB = os.getenv("STARK_DB", "stark_memory.sqlite3")

def connect():
    db = sqlite3.connect(DB)
    db.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, agent TEXT NOT NULL, role TEXT NOT NULL, content TEXT NOT NULL)")
    return db

def chat(agent, prompt):
    agent = agent.upper()
    if agent not in AGENTS or not prompt.strip():
        raise ValueError("Invalid agent or empty prompt")
    with closing(connect()) as db:
        rows = db.execute("SELECT role, content FROM messages WHERE agent=? ORDER BY id DESC LIMIT 20", (agent,)).fetchall()
        messages = [{"role": "system", "content": AGENTS[agent] + ". Respond in the user's language. Do not claim unperformed actions."}]
        messages.extend({"role": role, "content": content} for role, content in reversed(rows))
        messages.append({"role": "user", "content": prompt})
        data = json.dumps({"model": MODEL, "messages": messages, "stream": False}).encode()
        req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as response:
            answer = json.load(response)["message"]["content"]
        with db:
            db.executemany("INSERT INTO messages(agent,role,content) VALUES(?,?,?)", [(agent,"user",prompt),(agent,"assistant",answer)])
        return answer

def main():
    agent = "JARVIS"
    print("STARK SOLUTIONS V2.0 | EARTH-1438")
    print("Commands: /agents, /agent NAME, /clear, /exit")
    while True:
        try:
            prompt = input(f"{agent}> ").strip()
            if prompt == "/exit":
                break
            if prompt == "/agents":
                print(", ".join(AGENTS))
            elif prompt.startswith("/agent "):
                name = prompt.split(maxsplit=1)[1].upper()
                if name in AGENTS:
                    agent = name
                else:
                    print("Unknown agent")
            elif prompt == "/clear":
                if input("Delete this agent's history? [y/N] ").lower() == "y":
                    with closing(connect()) as db, db:
                        db.execute("DELETE FROM messages WHERE agent=?", (agent,))
            elif prompt:
                print(chat(agent, prompt))
        except (EOFError, KeyboardInterrupt):
            break
        except (OSError, ValueError, KeyError, sqlite3.Error) as exc:
            print(f"Error: {exc}")

if __name__ == "__main__":
    main()
