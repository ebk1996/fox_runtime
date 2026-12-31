import json
import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class ModelRoute:
    name: str
    backend: str
    base_url: str
    model: str
    num_ctx: int = 8192


class ModelRegistry:
    allowed_backends = {"llama_cpp", "vllm", "ollama"}

    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._atomic_write("{}\n")
        elif self.path.is_file():
            try:
                os.chmod(self.path, 0o600)
            except OSError:
                pass

    @classmethod
    def _validate_route(cls, name: str, config: dict) -> ModelRoute:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,63}", name):
            raise ValueError(f"Invalid model alias name: {name!r}")
        if not isinstance(config, dict):
            raise ValueError(f"Model alias {name!r} must be an object.")
        backend = config.get("backend")
        if backend not in cls.allowed_backends:
            raise ValueError(f"Unsupported backend for alias {name!r}.")
        base_url = config.get("base_url")
        model = config.get("model")
        num_ctx = config.get("num_ctx", 8192)
        if not isinstance(base_url, str):
            raise ValueError(f"Model alias {name!r} requires a base_url.")
        parsed = urlsplit(base_url.strip())
        try:
            parsed.port
        except ValueError as exc:
            raise ValueError(f"Model alias {name!r} has an invalid base_url port.") from exc
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError(f"Model alias {name!r} has an invalid base_url.")
        if not isinstance(model, str) or not model.strip() or len(model) > 128:
            raise ValueError(f"Model alias {name!r} requires a valid model name.")
        if not isinstance(num_ctx, int) or isinstance(num_ctx, bool) or not 128 <= num_ctx <= 1048576:
            raise ValueError(f"Model alias {name!r} has an invalid num_ctx.")
        return ModelRoute(name=name, backend=backend, base_url=base_url.strip().rstrip("/"), model=model.strip(), num_ctx=num_ctx)

    def load_all(self) -> dict[str, ModelRoute]:
        if self.path.stat().st_size > 1024 * 1024:
            raise ValueError("FOX model registry exceeds the 1 MiB safety limit.")
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValueError(f"FOX model registry is not valid UTF-8 JSON: {exc}") from exc
        if not isinstance(raw, dict):
            raise ValueError("FOX model registry root must be a JSON object.")
        return {name: self._validate_route(name, config) for name, config in raw.items()}

    def _atomic_write(self, content: str) -> None:
        fd, temp_name = tempfile.mkstemp(prefix=".fox-models-", suffix=".tmp", dir=self.path.parent)
        try:
            if hasattr(os, "fchmod"):
                os.fchmod(fd, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, self.path)
            try:
                os.chmod(self.path, 0o600)
            except OSError:
                pass
        except Exception:
            try:
                os.unlink(temp_name)
            except FileNotFoundError:
                pass
            raise

    def upsert(self, route: ModelRoute) -> None:
        validated = self._validate_route(route.name, {
            "backend": route.backend,
            "base_url": route.base_url,
            "model": route.model,
            "num_ctx": route.num_ctx,
        })
        routes = self.load_all()
        routes[validated.name] = validated
        payload = {
            name: {
                "backend": item.backend,
                "base_url": item.base_url,
                "model": item.model,
                "num_ctx": item.num_ctx,
            }
            for name, item in routes.items()
        }
        self._atomic_write(json.dumps(payload, indent=2) + "\n")
