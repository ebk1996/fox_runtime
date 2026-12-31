# FOX Setup

## Requirements

- Python 3.10 or newer.
- A reachable Ollama, llama.cpp server, or vLLM backend.
- Linux, macOS or Windows with a supported Python environment.

## Install

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

## Configure

FOX reads environment variables directly. The .env.example file is a reference template; the current runtime does not automatically load .env files. Export values in your shell or set them in your service manager.

- FOX_HOST defaults to 127.0.0.1. Non-loopback binds require FOX_API_KEY and fail at startup without it.
- FOX_PORT defaults to 11435.
- FOX_API_KEY is a Bearer token. It is required for API model registration even on loopback.
- FOX_MODELS_FILE defaults to config/models.json.
- FOX_TIMEOUT_S defaults to 180 seconds.

Store keys in a protected environment or secret manager. Never commit secrets.

Edit config/models.json to map model aliases to backend URLs and model IDs. The registry is validated and written atomically with owner-only permissions.

## Start

```bash
export FOX_HOST=127.0.0.1
export FOX_PORT=11435
fox serve
```

Do not expose FOX directly to the public internet. Use an authenticated reverse proxy, firewall and TLS termination for remote access.
