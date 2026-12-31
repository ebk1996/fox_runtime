# FOX Runtime

A self-hosted local LLM control plane and OpenAI/Ollama-compatible proxy built to sit in front of `llama-server` (`llama.cpp`), `vLLM`, or `Ollama` backends.

## Why FOX over vanilla Ollama
- **Auth by default:** Optional Bearer token gate on `/api/*` and `/v1/*`.
- **Multi-backend registry:** Route model aliases to `llama-server`, `vLLM`, or `Ollama`.
- **Streaming passthrough:** NDJSON (`/api/chat`) and SSE (`/v1/chat/completions`) streaming.
- **Model manifest registry:** Local JSON registry (`config/models.json`) for aliases and context defaults.

## Docs
- Setup: [docs/SETUP.md](docs/SETUP.md)
- Usage: [docs/USAGE.md](docs/USAGE.md)
