import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ModelRoute:
    name: str
    backend: str
    base_url: str
    model: str
    num_ctx: int = 8192


class ModelRegistry:
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("{}\n", encoding="utf-8")

    def load_all(self) -> dict[str, ModelRoute]:
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        return {name: ModelRoute(name=name, **cfg) for name, cfg in raw.items()}

    def upsert(self, route: ModelRoute) -> None:
        routes = self.load_all()
        routes[route.name] = route
        payload = {
            k: {"backend": v.backend, "base_url": v.base_url, "model": v.model, "num_ctx": v.num_ctx}
            for k, v in routes.items()
        }
        self.path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
