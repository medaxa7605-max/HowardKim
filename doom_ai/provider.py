import httpx

class ProviderError(RuntimeError):
    pass

class OpenAICompatibleProvider:
    def __init__(self, base_url: str, model: str, api_key: str = "", timeout: float = 60, max_tokens: int = 2048):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout
        self.max_tokens = max_tokens

    async def complete(self, messages: list[dict[str,str]]) -> str:
        headers = {"Content-Type":"application/json"}
        if self.api_key:
            headers["Authorization"] = "Bearer " + self.api_key
        payload = {"model":self.model,"messages":messages,"temperature":0.2,"max_tokens":self.max_tokens,"stream":False}
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(self.base_url + "/chat/completions", headers=headers, json=payload)
                response.raise_for_status()
                answer = response.json()["choices"][0]["message"]["content"]
                if not isinstance(answer,str) or not answer.strip():
                    raise ProviderError("Provider returned an empty response")
                return answer.strip()
        except ProviderError:
            raise
        except (httpx.HTTPError,KeyError,IndexError,TypeError,ValueError) as exc:
            raise ProviderError("Model provider request failed: " + type(exc).__name__) from exc
