# FOX Usage

- List models: `fox ps` or `GET /api/tags` / `GET /v1/models`
- Register an alias: `fox pull-alias <name> <backend_url> <backend_model>`
- Chat (NDJSON streaming): `POST /api/chat`
- OpenAI-compatible chat (SSE streaming): `POST /v1/chat/completions`
- CLI run: `fox run <model> "hello"`
