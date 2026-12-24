"""Kestrelmark workbench: an MCP server where an agent's code runs in a sandbox per query.

    from kestrel_mcp import Workbench
    wb = Workbench()                  # starts the environment, the bridge and the sandbox pool
    url = wb.serve_in_thread()        # http://127.0.0.1:8765/mcp, for any MCP host
    ...
    wb.close()

From a shell: system-under-evaluation/start_mcp.sh (HTTP) or start_mcp.sh --stdio.
"""
from .sandbox import Policy, SandboxPool
from .server import Workbench, build_server
from .skills import SkillStore

__all__ = ["Policy", "SandboxPool", "SkillStore", "Workbench", "build_server"]
