from typing import Any, Literal
from urllib.parse import urlsplit
import hmac

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, field_validator

from .config import FoxConfig, validate_bind_security
from .registry import ModelRegistry, ModelRoute
from .router import stream_ollama_ndjson, stream_openai_chat


cfg = FoxConfig()
validate_bind_security(cfg)
registry = ModelRegistry(cfg.models_file)
app = FastAPI(title="FOX Local LLM Runtime")


def require_auth(authorization: str | None = Header(default=None)) -> None:
    if not cfg.api_key:
        return
    expected = f"Bearer {cfg.api_key}"
    if not authorization or not hmac.compare_digest(authorization, expected):
        raise HTTPException(status_code=401, detail="Unauthorized")


def require_write_auth(authorization: str | None = Header(default=None)) -> None:
    if not cfg.api_key:
        raise HTTPException(status_code=503, detail="Set FOX_API_KEY before enabling API model registration.")
    require_auth(authorization)


class ChatReq(BaseModel):
    model: str = Field(min_length=1, max_length=128)
    messages: list[dict[str, Any]] = Field(min_length=1)
    stream: bool = True


class RegisterReq(BaseModel):
    name: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")
    backend: Literal["llama_cpp", "vllm", "ollama"]
    base_url: str = Field(min_length=8, max_length=2048)
    model: str = Field(min_length=1, max_length=128)
    num_ctx: int = Field(default=8192, ge=128, le=1048576)

    @field_validator("base_url")
    @classmethod
    def validate_base_url(cls, value: str) -> str:
        normalized = value.strip().rstrip("/")
        parsed = urlsplit(normalized)
        try:
            parsed.port
        except ValueError as exc:
            raise ValueError("base_url has an invalid port.") from exc
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("base_url must be an absolute HTTP(S) URL.")
        if parsed.username or parsed.password:
            raise ValueError("Do not embed credentials in base_url.")
        if parsed.query or parsed.fragment:
            raise ValueError("base_url cannot contain a query string or fragment.")
        return normalized


@app.get("/")
def root() -> str:
    return "FOX is running"


@app.get("/api/tags", dependencies=[Depends(require_auth)])
def api_tags() -> dict[str, Any]:
    routes = registry.load_all()
    return {
        "models": [
            {"name": route.name, "model": route.name, "details": {"family": route.backend}}
            for route in routes.values()
        ]
    }


@app.get("/v1/models", dependencies=[Depends(require_auth)])
def v1_models() -> dict[str, Any]:
    routes = registry.load_all()
    return {"object": "list", "data": [{"id": name, "object": "model"} for name in routes]}


@app.post("/api/aliases", dependencies=[Depends(require_write_auth)])
def register_alias(req: RegisterReq) -> dict[str, Any]:
    route = ModelRoute(
        name=req.name, backend=req.backend, base_url=req.base_url,
        model=req.model, num_ctx=req.num_ctx
    )
    registry.upsert(route)
    return {"ok": True, "alias": req.name}


@app.post("/api/chat", dependencies=[Depends(require_auth)])
async def api_chat(req: ChatReq):
    routes = registry.load_all()
    route = routes.get(req.model)
    if not route:
        raise HTTPException(status_code=404, detail=f"Model not registered: {req.model}")
    return StreamingResponse(
        stream_ollama_ndjson(route, req.messages, cfg.timeout_s),
        media_type="application/x-ndjson"
    )


@app.post("/v1/chat/completions", dependencies=[Depends(require_auth)])
async def v1_chat(req: ChatReq):
    routes = registry.load_all()
    route = routes.get(req.model)
    if not route:
        raise HTTPException(status_code=404, detail=f"Model not registered: {req.model}")
    return StreamingResponse(
        stream_openai_chat(route, req.messages, cfg.timeout_s),
        media_type="text/event-stream"
    )
