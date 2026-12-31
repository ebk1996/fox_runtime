import json
import time
from typing import Any, AsyncIterator
import httpx
from .registry import ModelRoute


def _base(url: str) -> str:
    return url[:-1] if url.endswith("/") else url


async def stream_openai_chat(route: ModelRoute, messages: list[dict[str, Any]], timeout_s: float) -> AsyncIterator[str]:
    url = f"{_base(route.base_url)}/v1/chat/completions"
    body = {"model": route.model, "messages": messages, "stream": True}
    async with httpx.AsyncClient(timeout=timeout_s) as client:
        async with client.stream("POST", url, json=body) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line:
                    yield line + "\n"


async def stream_ollama_ndjson(route: ModelRoute, messages: list[dict[str, Any]], timeout_s: float) -> AsyncIterator[str]:
    started = time.perf_counter()
    if route.backend == "ollama":
        url = f"{_base(route.base_url)}/api/chat"
        body = {"model": route.model, "messages": messages, "stream": True, "options": {"num_ctx": route.num_ctx}}
        async with httpx.AsyncClient(timeout=timeout_s) as client:
            async with client.stream("POST", url, json=body) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line:
                        yield line + "\n"
        return

    url = f"{_base(route.base_url)}/v1/chat/completions"
    body = {"model": route.model, "messages": messages, "stream": True}
    async with httpx.AsyncClient(timeout=timeout_s) as client:
        async with client.stream("POST", url, json=body) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                raw = line[6:].strip()
                if raw == "[DONE]":
                    dur_ns = int((time.perf_counter() - started) * 1e9)
                    yield json.dumps({"model": route.name, "done": True, "total_duration": dur_ns}) + "\n"
                    break
                chunk = json.loads(raw)
                delta = chunk.get("choices", [{}])[0].get("delta", {}).get("content", "")
                if delta:
                    yield json.dumps({"model": route.name, "message": {"role": "assistant", "content": delta}, "done": False}) + "\n"
