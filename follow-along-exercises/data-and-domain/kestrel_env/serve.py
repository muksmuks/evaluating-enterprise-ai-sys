"""Run the CRM, Support, Chat and Code APIs on their own, to explore them in a browser.

    python -m kestrel_env.serve --port 8800      # then open http://127.0.0.1:8800/docs
"""
from __future__ import annotations

import argparse

import uvicorn

from .api import create_app
from .data import load


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8800)
    ap.add_argument("--latency-ms", type=int, default=0)
    ap.add_argument("--error-rate", type=float, default=0.0)
    a = ap.parse_args()
    app = create_app(load(), latency_ms=a.latency_ms, error_rate=a.error_rate)
    uvicorn.run(app, host="127.0.0.1", port=a.port, log_level="info")


if __name__ == "__main__":
    main()
