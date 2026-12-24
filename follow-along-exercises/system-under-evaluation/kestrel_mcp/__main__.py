"""python -m kestrel_mcp [--stdio | --port 8765] [--ttl 600] [--skills-dir DIR] [--manifest]"""
from __future__ import annotations

import argparse
import contextlib
import json
import sys

from .sandbox import Policy


def main() -> None:
    p = argparse.ArgumentParser(prog="python -m kestrel_mcp", description="Kestrelmark workbench MCP server")
    p.add_argument("--stdio", action="store_true", help="talk MCP over stdin/stdout (for hosts that launch the server)")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--ttl", type=float, default=600, help="seconds a sandbox lives (default 600)")
    p.add_argument("--exec-timeout", type=float, default=60, help="seconds one execute call may run (default 60)")
    p.add_argument("--skills-dir", default=None, help="where skills are saved (default system-under-evaluation/skills)")
    p.add_argument("--direct-tools", action="store_true",
                   help="also offer the 23 connectors as MCP tools, one call per tool call (for comparison)")
    p.add_argument("--manifest", action="store_true", help="print the manifest and exit")
    a = p.parse_args()

    from .server import Workbench
    with contextlib.redirect_stdout(sys.stderr):        # on stdio, stdout carries only MCP messages
        wb = Workbench(skills_dir=a.skills_dir, policy=Policy(ttl_s=a.ttl, exec_timeout_s=a.exec_timeout),
                       direct_tools=a.direct_tools)
    try:
        if a.manifest:
            print(json.dumps(wb.manifest(), indent=1))
        elif a.stdio:
            wb.mcp.run("stdio")
        else:
            import uvicorn
            print(f"Kestrelmark workbench: MCP at http://{a.host}:{a.port}/mcp  (Ctrl+C to stop)", file=sys.stderr)
            uvicorn.run(wb.mcp.streamable_http_app(host=a.host), host=a.host, port=a.port, log_level="warning")
    finally:
        wb.close()
        wb.env.close()


if __name__ == "__main__":
    main()
