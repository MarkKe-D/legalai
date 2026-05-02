"""CLI entry point — choose between api or a2a mode."""
import argparse
import sys

import uvicorn

from app.core.config import get_settings


def main() -> None:
    parser = argparse.ArgumentParser(description="LegalAI Agent Server")
    parser.add_argument(
        "--mode",
        choices=["api", "a2a"],
        default="api",
        help="Server mode: api (REST API) or a2a (Agent-to-Agent)",
    )
    parser.add_argument("--host", default=None)
    parser.add_argument("--port", type=int, default=None)
    parser.add_argument("--reload", action="store_true", default=False)
    args = parser.parse_args()

    settings = get_settings()

    if args.mode == "api":
        host = args.host or settings.host
        port = args.port or settings.port
        app_path = "app.main:app"
    else:
        host = args.host or settings.a2a_host
        port = args.port or settings.a2a_port
        app_path = "app.a2a:a2a_app"

    print(f"🚀 Starting LegalAI [{args.mode.upper()} mode] on {host}:{port}")
    uvicorn.run(app_path, host=host, port=port, reload=args.reload)


if __name__ == "__main__":
    main()
