# FOX Runtime

FOX is a self-hosted local LLM gateway and CLI. It routes model aliases to local or reachable inference backends and exposes an Ollama-style chat endpoint plus an OpenAI-compatible streaming endpoint.

## Capabilities in this source snapshot

- FastAPI HTTP service with a small model alias registry.
- Ollama-compatible model listing at GET /api/tags.
- OpenAI-style model listing at GET /v1/models.
- Ollama NDJSON streaming at POST /api/chat.
- OpenAI SSE passthrough at POST /v1/chat/completions.
- Backends recognized by the registration API: llama_cpp, vllm, and ollama.
- CLI commands for serving, listing models, registering aliases and streaming a prompt.

## Security model and important defaults

FOX binds to 127.0.0.1 by default. That loopback default is intentional.

- If FOX_HOST is set to a non-loopback address, FOX_API_KEY is mandatory; startup fails without it.
- Authenticated endpoints use a Bearer token. Store the API key in a protected environment variable or secret manager, never in Git.
- API model registration is disabled unless FOX_API_KEY is configured, including when the service is loopback-only.
- Backend URLs must be absolute HTTP(S) URLs; credentials must not be embedded in URLs.
- Do not expose FOX directly to the public internet. Put it behind an authenticated reverse proxy, firewall and TLS termination when remote access is required.
- Backend URL registration is a privileged action. Only trusted operators should hold FOX_API_KEY because they can direct the gateway to reachable services.

This is a local development gateway, not a hardened multi-tenant SaaS service. It does not yet provide per-user authorization, quotas, request auditing, TLS termination, distributed secrets, or backend network allowlists.

## Requirements

- Python 3.10 or newer.
- A reachable inference backend: Ollama, llama.cpp server, or vLLM.
- Linux, macOS or Windows with a supported Python environment.

## Install from a checkout

```bash
git clone https://github.com/ebk1996/fox_runtime.git
cd fox_runtime
python -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

## Configure

Copy .env.example to .env as a reference. The current runtime reads environment variables directly; it does not automatically load .env files. Export variables in your shell or configure them in your service manager.

| Variable | Default | Purpose |
|---|---|---|
| FOX_HOST | 127.0.0.1 | Bind address. Non-loopback requires FOX_API_KEY. |
| FOX_PORT | 11435 | HTTP port. |
| FOX_API_KEY | empty | Bearer token. Required for non-loopback binds and API alias registration. |
| FOX_MODELS_FILE | config/models.json | JSON model alias registry. |
| FOX_TIMEOUT_S | 180 | Backend request timeout in seconds. |

Edit config/models.json to map aliases to the model and base URL on your inference service:

```json
{
  "local-qwen": {
    "backend": "ollama",
    "base_url": "http://127.0.0.1:11434",
    "model": "qwen3:4b",
    "num_ctx": 8192
  }
}
```

## Run

```bash
export FOX_HOST=127.0.0.1
export FOX_PORT=11435
fox serve
```

Set FOX_API_KEY before registering aliases through the HTTP API:

```bash
export FOX_API_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
```

Start the server with the same environment variable.

## API quick reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Liveness response |
| GET | /api/tags | Ollama-compatible model list |
| GET | /v1/models | OpenAI-compatible model list |
| POST | /api/aliases | Register or update a model alias; API key required |
| POST | /api/chat | Ollama-compatible NDJSON chat stream |
| POST | /v1/chat/completions | OpenAI-compatible SSE chat stream |

Example model listing:

```bash
curl http://127.0.0.1:11435/api/tags
```

Example chat request:

```bash
curl -N http://127.0.0.1:11435/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"model":"local-qwen","messages":[{"role":"user","content":"Hello"}],"stream":true}'
```

Authenticated alias registration:

```bash
curl http://127.0.0.1:11435/api/aliases \
  -H "Authorization: Bearer $FOX_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"name":"local-qwen","backend":"ollama","base_url":"http://127.0.0.1:11434","model":"qwen3:4b","num_ctx":8192}'
```

## CLI

```bash
fox serve
fox ps
fox pull-alias local-qwen http://127.0.0.1:11434 qwen3:4b --backend ollama
fox run local-qwen "Explain this repository"
```

The CLI reads the same environment variables and model registry as the service.

## Tests and CI

Run:

```bash
python -m pip install -e ".[test]"
pytest -q
```

GitHub Actions runs tests across supported Python versions and performs bytecode compilation. CI does not require a running model backend.

## Known limitations

- No backend health checks or automatic failover.
- No per-user API keys, role-based access, quotas, or audit log.
- No backend network allowlist or egress sandbox; only trusted operators should register aliases.
- No built-in .env loader.
- No model downloads or model-weight distribution.
- Streaming assumes compatible Ollama NDJSON and OpenAI SSE response shapes.

## Project layout

- src/fox/ — service, router, model registry, config and CLI.
- config/models.json — example alias registry.
- docs/ — setup and usage notes from the source snapshot.
- tests/ — API and security regression tests.
- pyproject.toml — installable Python package and fox console entry point.

## NOVA links

- [NOVA Fleet](https://fleet.novacode.win/)
- [FOX Runtime product page](https://fleet.novacode.win/fox-runtime/)
- [NOVA Engineering Resource Library](https://fleet.novacode.win/resource-library/)
- [Source repository](https://github.com/ebk1996/fox_runtime)

## License

See [LICENSE](./LICENSE).
