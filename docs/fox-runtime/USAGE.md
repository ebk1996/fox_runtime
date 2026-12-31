# FOX Usage

## CLI

```bash
fox serve
fox ps
fox pull-alias local-qwen http://127.0.0.1:11434 qwen3:4b --backend ollama
fox run local-qwen "Explain this repository"
```

The CLI operates on the local model registry. Protect the machine account and registry file because a trusted local operator can change backend URLs.

## HTTP endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Liveness response |
| GET | /api/tags | Ollama-compatible model list |
| GET | /v1/models | OpenAI-compatible model list |
| POST | /api/aliases | Register/update alias; Bearer API key required |
| POST | /api/chat | Ollama NDJSON chat stream |
| POST | /v1/chat/completions | OpenAI SSE chat stream |

When FOX_API_KEY is configured, protected endpoints require:

```http
Authorization: Bearer YOUR_FOX_API_KEY
```

Example:

```bash
curl http://127.0.0.1:11435/api/tags
curl -N http://127.0.0.1:11435/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"model":"local-qwen","messages":[{"role":"user","content":"Hello"}],"stream":true}'
```

API alias registration is disabled until FOX_API_KEY is set. Backend URL registration is privileged because the gateway can connect to reachable services.

## Tests

```bash
python -m pip install -e ".[test]"
pytest -q
```
