from dataclasses import dataclass
import os


@dataclass(frozen=True)
class FoxConfig:
    host: str = os.getenv("FOX_HOST", "127.0.0.1")
    port: int = int(os.getenv("FOX_PORT", "11435"))
    api_key: str = os.getenv("FOX_API_KEY", "")
    models_file: str = os.getenv("FOX_MODELS_FILE", "config/models.json")
    timeout_s: float = float(os.getenv("FOX_TIMEOUT_S", "180"))
