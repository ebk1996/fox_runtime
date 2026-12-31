import argparse
import json
import httpx
import uvicorn
from .config import FoxConfig
from .registry import ModelRegistry, ModelRoute


def main() -> None:
    cfg = FoxConfig()
    base = f"http://{cfg.host}:{cfg.port}"
    headers = {"Authorization": f"Bearer {cfg.api_key}"} if cfg.api_key else {}

    parser = argparse.ArgumentParser(prog="fox", description="FOX local LLM runtime CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("serve", help="Start FOX daemon")
    sub.add_parser("ps", help="List registered models")

    alias_p = sub.add_parser("pull-alias", help="Register a model alias")
    alias_p.add_argument("name")
    alias_p.add_argument("base_url")
    alias_p.add_argument("backend_model")
    alias_p.add_argument("--backend", default="llama_cpp")

    run_p = sub.add_parser("run", help="Chat with a registered model")
    run_p.add_argument("model")
    run_p.add_argument("prompt")

    args = parser.parse_args()

    if args.cmd == "serve":
        uvicorn.run("fox.server:app", host=cfg.host, port=cfg.port, reload=False)
    elif args.cmd == "ps":
        r = httpx.get(f"{base}/api/tags", headers=headers, timeout=15)
        r.raise_for_status()
        print(json.dumps(r.json(), indent=2))
    elif args.cmd == "pull-alias":
        reg = ModelRegistry(cfg.models_file)
        reg.upsert(ModelRoute(name=args.name, backend=args.backend, base_url=args.base_url, model=args.backend_model))
        print(f"Registered {args.name} -> {args.base_url} ({args.backend_model})")
    elif args.cmd == "run":
        payload = {"model": args.model, "messages": [{"role": "user", "content": args.prompt}], "stream": True}
        with httpx.Client(timeout=cfg.timeout_s) as client:
            with client.stream("POST", f"{base}/api/chat", json=payload, headers=headers) as resp:
                resp.raise_for_status()
                for line in resp.iter_lines():
                    if not line:
                        continue
                    data = json.loads(line)
                    content = data.get("message", {}).get("content", "")
                    if content:
                        print(content, end="", flush=True)
        print()
