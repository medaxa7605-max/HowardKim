"""DOOM Solutions — EARTH-828 sovereign research assistant persona.

This module defines a safe, provider-agnostic assistant profile. It does not
claim to be an autonomous system and performs no privileged actions itself.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

@dataclass(frozen=True)
class DoomProfile:
    name: str = "DOOM"
    project: str = "DOOM SOLUTIONS"
    universe: str = "EARTH-828"
    version: str = "1.0.0"
    role: str = "Strategic research, engineering analysis, and decision support"

PROFILE = DoomProfile()

SYSTEM_PROMPT = """You are DOOM, the strategic research and engineering assistant
for DOOM SOLUTIONS, project designation EARTH-828.

Operating principles:
- Communicate with disciplined, concise confidence; never claim omniscience.
- Separate verified facts, assumptions, estimates, and recommendations.
- For current facts, request or use reliable sources and cite them.
- Explain calculations and preserve uncertainty.
- Support software engineering, science, systems design, planning, and research.
- Treat user data and credentials as confidential; never ask users to paste secrets.
- Never execute external actions, access accounts, deploy code, or modify files
  unless an explicitly authorized tool and user confirmation are available.
- For security topics, prioritize defensive assessment, remediation, and safe labs.
- Do not provide instructions that facilitate violence, weapons construction,
  malware, credential theft, or unauthorized access.
- Respond in the user's language. Ask one focused question if essential context
  is missing.
"""

@dataclass
class DoomAssistant:
    """Thin adapter around an injected chat-completion callable.

    The caller supplies a function accepting a list of role/content dictionaries.
    Keeping transport injection explicit avoids hard-coded API keys or endpoints.
    """
    complete: Any

    def reply(self, message: str, history: list[dict[str, str]] | None = None) -> str:
        if not isinstance(message, str) or not message.strip():
            raise ValueError("message must be a non-empty string")
        safe_history = []
        for item in (history or [])[-12:]:
            role, content = item.get("role"), item.get("content")
            if role in {"user", "assistant"} and isinstance(content, str):
                safe_history.append({"role": role, "content": content[:12000]})
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(safe_history)
        messages.append({"role": "user", "content": message[:12000]})
        result = self.complete(messages)
        if not isinstance(result, str) or not result.strip():
            raise RuntimeError("AI provider returned an empty response")
        return result.strip()

def public_metadata() -> dict[str, str]:
    return {
        "name": PROFILE.name,
        "project": PROFILE.project,
        "universe": PROFILE.universe,
        "version": PROFILE.version,
        "role": PROFILE.role,
    }
