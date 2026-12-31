# FOX Setup

1. Create a Python 3.10+ venv and install dependencies:
   `pip install -e .`
2. Copy `.env.example` to `.env` and set `FOX_API_KEY` if exposing beyond loopback.
3. Edit `config/models.json` to map model aliases to your `llama-server` / `vLLM` / `Ollama` URLs.
4. Start FOX:
   `fox serve`
