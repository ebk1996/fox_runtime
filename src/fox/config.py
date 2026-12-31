from dataclasses import dataclass
import ipaddress
import os


@dataclass(frozen=True)
class FoxConfig:
    host: str = os.getenv("FOX_HOST", "127.0.0.1")
    port: int = int(os.getenv("FOX_PORT", "11435"))
    api_key: str = os.getenv("FOX_API_KEY", "")
    models_file: str = os.getenv("FOX_MODELS_FILE", "config/models.json")
    timeout_s: float = float(os.getenv("FOX_TIMEOUT_S", "180"))


def validate_bind_security(config: FoxConfig) -> None:
    """Require an API key whenever FOX listens beyond loopback."""
    host = config.host.strip().lower()
    try:
        loopback = ipaddress.ip_address(host).is_loopback
    except ValueError:
        loopback = host == "localhost"
    if not loopback and not config.api_key:
        raise RuntimeError("FOX_API_KEY is required when FOX_HOST is not loopback.")
    if not 1 <= config.port <= 65535:
        raise ValueError("FOX_PORT must be between 1 and 65535.")
    if config.timeout_s <= 0:
        raise ValueError("FOX_TIMEOUT_S must be greater than zero.")
