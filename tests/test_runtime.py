import json
import stat
from fastapi.testclient import TestClient
from fastapi import HTTPException
import pytest

from fox.config import FoxConfig, validate_bind_security
from fox.registry import ModelRegistry, ModelRoute
import fox.server as server


def test_default_bind_is_loopback_safe():
    validate_bind_security(FoxConfig(host="127.0.0.1", api_key=""))


@pytest.mark.parametrize("host", ["0.0.0.0", "192.168.1.20", "::"])
def test_non_loopback_requires_api_key(host):
    with pytest.raises(RuntimeError):
        validate_bind_security(FoxConfig(host=host, api_key=""))


def test_non_loopback_with_api_key_is_allowed():
    validate_bind_security(FoxConfig(host="0.0.0.0", api_key="secret"))


def test_invalid_port_and_timeout_rejected():
    with pytest.raises(ValueError):
        validate_bind_security(FoxConfig(port=70000))
    with pytest.raises(ValueError):
        validate_bind_security(FoxConfig(timeout_s=0))


def test_register_request_validates_backend_and_url():
    req = server.RegisterReq(name="local-model", backend="ollama", base_url="http://127.0.0.1:11434/", model="qwen3:4b")
    assert req.base_url == "http://127.0.0.1:11434"
    with pytest.raises(ValueError):
        server.RegisterReq(name="bad model", backend="ollama", base_url="http://127.0.0.1:11434", model="qwen3")
    with pytest.raises(ValueError):
        server.RegisterReq(name="local", backend="other", base_url="http://127.0.0.1:11434", model="qwen3")
    with pytest.raises(ValueError):
        server.RegisterReq(name="local", backend="ollama", base_url="file:///etc/passwd", model="qwen3")
    with pytest.raises(ValueError):
        server.RegisterReq(name="local", backend="ollama", base_url="http://user:pass@127.0.0.1:11434", model="qwen3")
    with pytest.raises(ValueError):
        server.RegisterReq(name="local", backend="ollama", base_url="http://127.0.0.1:99999", model="qwen3")


def test_write_api_requires_configured_key(monkeypatch):
    monkeypatch.setattr(server, "cfg", FoxConfig(api_key=""))
    with pytest.raises(HTTPException) as exc:
        server.require_write_auth()
    assert exc.value.status_code == 503


def test_registry_round_trip(tmp_path):
    registry = ModelRegistry(str(tmp_path / "models.json"))
    registry.upsert(ModelRoute(name="local", backend="ollama", base_url="http://127.0.0.1:11434", model="qwen3"))
    assert registry.load_all()["local"].backend == "ollama"


def test_root_health_endpoint():
    response = TestClient(server.app).get("/")
    assert response.status_code == 200
    assert response.json() == "FOX is running"

def test_registry_file_is_private_and_invalid_routes_are_rejected(tmp_path):
    path = tmp_path / "private-models.json"
    registry = ModelRegistry(str(path))
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    path.write_text(json.dumps({
        "bad": {"backend": "unknown", "base_url": "http://127.0.0.1:11434", "model": "qwen"}
    }), encoding="utf-8")
    with pytest.raises(ValueError):
        registry.load_all()
