from typing import Any
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from .config import FoxConfig
from .registry import ModelRegistry, ModelRoute
from .router import stream_ollama_ndjson, stream_openai_chat


cfg = FoxConfig()
registry = ModelRegistry(cfg.models_file)
app = FastAPI(title="FOX Local LLM Runtime")


def require_auth(authorization: str | None = Header(default=None)) -> None:
    if not cfg.api_key:
        return
    if authorization != f"Bearer {cfg.api_key}":
        raise HTTPException(status_code=401, detail="Unauthorized")


class ChatReq(BaseModel):
    model: str
    messages: list[dict[str, Any]]
    stream: bool = True


class RegisterReq(BaseModel):
    name: str
    backend: str
    base_url: str
    model: str
    num_ctx: int = 8192


@app.get("/")
def root() -> str:
    return "FOX is running"


@app.get("/api/tags", dependencies=[Depends(require_auth)])
def api_tags() -> dict[str, Any]:
    routes = registry.load_all()
    return {
        "models": [
            {"name": r.name, "model": r.name, "details": {"family": r.backend, "base_url": r.base_url}}
            for r in routes.values()
        ]
    }


@app.get("/v1/models", dependencies=[Depends(require_auth)])
def v1_models() -> dict[str, Any]:
    routes = registry.load_all()
    return {"object": "list", "data": [{"id": name, "object": "model"} for name in routes]}


@app.post("/api/aliases", dependencies=[Depends(require_auth)])
def register_alias(req: RegisterReq) -> dict[str, Any]:
    route = ModelRoute(name=req.name, backend=req.backend, base_url=req.base_url, model=req.model, num_ctx=req.num_ctx)
    registry.upsert(route)
    return {"ok": True, "alias": req.name}


@app.post("/api/chat", dependencies=[Depends(require_auth)])
async def api_chat(req: ChatReq):
    routes = registry.load_all()
    route = routes.get(req.model)
    if not route:
        raise HTTPException(status_code=404, detail=f"Model not registered: {req.model}")
    return StreamingResponse(stream_ollama_ndjson(route, req.messages, cfg.timeout_s), media_type="application/x-ndjson")


@app.post("/v1/chat/completions", dependencies=[Depends(require_auth)])
async def v1_chat(req: ChatReq):
    routes = registry.load_all()
    route = routes.get(req.model)
    if not route:
        raise HTTPException(status_code=404, detail=f"Model not registered: {req.model}")
    return StreamingResponse(stream_openai_chat(route, req.messages, cfg.timeout_s), media_type="text/event-stream")
