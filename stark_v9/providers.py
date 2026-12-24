"""Provider adapters for Ollama and OpenAI-compatible chat APIs."""
import os
from typing import Any
import httpx

def provider_status() -> dict[str, dict[str, Any]]:
    cloud_base = os.getenv("STARK_CLOUD_BASE_URL", "https://api.openai.com/v1")
    local_base = os.getenv("STARK_LOCAL_BASE_URL", "http://127.0.0.1:11434")
    return {
        "cloud": {"configured": bool(os.getenv("STARK_CLOUD_API_KEY")), "base_url": cloud_base,
                  "model_configured": bool(os.getenv("STARK_CLOUD_MODEL"))},
        "local": {"configured": True, "base_url": local_base,
                  "model": os.getenv("STARK_LOCAL_MODEL", "qwen2.5:3b")},
    }

async def _openai_compatible(messages: list[dict], model: str, base_url: str, api_key: str | None) -> str:
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=10.0)) as client:
        response = await client.post(base_url.rstrip("/") + "/chat/completions",
            headers=headers, json={"model": model, "messages": messages, "temperature": 0.3})
        response.raise_for_status()
        payload = response.json()
    answer = payload.get("choices", [{}])[0].get("message", {}).get("content")
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("Provider returned an empty completion")
    return answer.strip()

async def _ollama(messages: list[dict], model: str, base_url: str) -> str:
    async with httpx.AsyncClient(timeout=httpx.Timeout(120.0, connect=5.0)) as client:
        response = await client.post(base_url.rstrip("/") + "/api/chat",
            json={"model": model, "messages": messages, "stream": False})
        response.raise_for_status()
        payload = response.json()
    answer = payload.get("message", {}).get("content")
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("Ollama returned an empty completion")
    return answer.strip()

async def complete(messages: list[dict], provider: str = "auto") -> tuple[str, str]:
    provider = provider.lower()
    if provider not in {"auto", "cloud", "local"}:
        raise ValueError("provider must be auto, cloud, or local")
    cloud_key = os.getenv("STARK_CLOUD_API_KEY", "")
    cloud_model = os.getenv("STARK_CLOUD_MODEL", "")
    cloud_base = os.getenv("STARK_CLOUD_BASE_URL", "https://api.openai.com/v1")
    local_model = os.getenv("STARK_LOCAL_MODEL", "qwen2.5:3b")
    local_base = os.getenv("STARK_LOCAL_BASE_URL", "http://127.0.0.1:11434")
    order = ["cloud", "local"] if provider == "auto" else [provider]
    errors = []
    for candidate in order:
        try:
            if candidate == "cloud":
                if not cloud_key or not cloud_model:
                    raise RuntimeError("Cloud provider is not configured")
                return await _openai_compatible(messages, cloud_model, cloud_base, cloud_key), "cloud:" + cloud_model
            return await _ollama(messages, local_model, local_base), "ollama:" + local_model
        except (httpx.HTTPError, RuntimeError, ValueError) as exc:
            errors.append(candidate + ": " + type(exc).__name__)
            if provider != "auto":
                raise
    raise RuntimeError("No configured provider succeeded (" + "; ".join(errors) + ")")
