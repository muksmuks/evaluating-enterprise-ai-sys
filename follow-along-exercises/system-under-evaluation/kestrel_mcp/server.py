"""The Kestrelmark workbench as an MCP server.

    host (Claude, an OpenAI agent, any MCP client)
      |  MCP: tools execute, close_sandbox, get_trace, save_skill, list_skills, get_manifest
      v
    this server ---- sandbox pool: one Python process per query, removed after a fixed time
                       |  tools.<name>(...) from code in the sandbox
                       v
                     bridge (token check, policy, trace) --> Environment: HR, Boxshare, Meetings, CRM, ...

The host's model writes short programs; the programs call the systems; only what the program
prints returns to the model. Start it with start_mcp.sh, or from Python with Workbench().serve_in_thread().
"""
from __future__ import annotations

import inspect
import os
import threading
import time

from mcp.server.mcpserver import Context, MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from .bridge import Bridge
from .manifest import build_manifest, signature
from .sandbox import Policy, SandboxPool
from .skills import SkillStore

DEFAULT_SKILLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills")

GUIDE = """Answer questions about Kestrelmark (today is {today}) from its company systems, by running Python.

Call execute with code. The first call opens a sandbox for the query and returns its sandbox_id; pass that id
to later calls for the same query, and variables, imports and functions carry over. A sandbox lasts {ttl} s.
Only what the code prints comes back, so filter, join and count inside the code and print the result.

In the sandbox:
  tools.<name>(**args) returns a dict (an "error" key on failure). help(tools.<name>) gives details.
  skills.list(), skills.run(name, **kwargs): saved flows. Check them before writing a flow from scratch.

Connectors:
{signatures}

Results carry evidence ids (DOC-0042, MTG-0007, employee:E019, TCK-0123, ...): cite the ones you used.
When a flow works and could be reused, save it with save_skill as a function run(**kwargs)."""


class Workbench:
    """The environment, the sandbox pool, the bridge and the skill store, behind one MCP server."""

    def __init__(self, env=None, skills_dir: str | None = None, policy: Policy | None = None,
                 direct_tools: bool = False):
        if env is None:
            from kestrel_env import Environment
            env = Environment()
        self.env = env
        self.direct_tools = direct_tools      # also offer the 23 connectors as MCP tools (for comparison)
        self.skills = SkillStore(skills_dir or os.environ.get("KESTREL_SKILLS_DIR", DEFAULT_SKILLS))
        self.bridge = Bridge(env, lambda: self.pool)
        self.pool = SandboxPool(self.bridge.url, self.skills.root, policy)
        self.mcp = build_server(self)
        self._http = None

    def guide(self) -> str:
        sigs = "\n".join("  " + signature(t) for t in self.env.tool_specs())
        return GUIDE.format(today=self.env.today, ttl=int(self.pool.policy.ttl_s), signatures=sigs)

    def manifest(self) -> dict:
        names = ["execute", "close_sandbox", "get_trace", "save_skill", "list_skills", "get_manifest"]
        if self.direct_tools:
            names += [t["name"] for t in self.env.tool_specs()]
        return build_manifest(self.env.tool_specs(), names, self.pool.policy, self.skills.list(), self.env.today)

    # ---------------------------------------------------------------- serving
    def serve_in_thread(self, host: str = "127.0.0.1", port: int = 8765) -> str:
        """Serve MCP over streamable HTTP from a background thread; returns the URL. For notebooks and tests."""
        import uvicorn
        self._http = uvicorn.Server(uvicorn.Config(self.mcp.streamable_http_app(host=host), host=host, port=port,
                                                   log_level="warning"))
        thread = threading.Thread(target=self._http.run, daemon=True)
        thread.start()
        while not self._http.started:
            if not thread.is_alive():
                raise RuntimeError(f"could not serve on {host}:{port}; is the port in use? Pass another port.")
            time.sleep(0.05)
        return f"http://{host}:{port}/mcp"

    def close(self) -> None:
        if self._http:
            self._http.should_exit = True
        self.pool.close_all()
        self.bridge.close()


def build_server(wb: Workbench) -> MCPServer:
    mcp = MCPServer("kestrelmark-workbench", version="1.0.0", instructions=wb.guide(), log_level="WARNING")

    @mcp.tool(description="Run Python in this query's sandbox and return what it printed.\n\n" + wb.guide())
    def execute(code: str, sandbox_id: str = "") -> dict:
        """code: Python to run. sandbox_id: from an earlier execute for the same query; leave empty to open one."""
        note = ""
        box = wb.pool.get(sandbox_id) if sandbox_id else None
        if box is None:
            if sandbox_id:
                note = f"sandbox {sandbox_id} has expired or does not exist; opened a new one, earlier variables are gone"
            box = wb.pool.create()
        result = wb.pool.execute(box, code)
        return {**result, **({"note": note} if note else {})}

    if wb.direct_tools:
        for spec in wb.env.tool_specs():
            mcp.add_tool(_direct_tool(wb, spec), name=spec["name"], description=spec["description"])

    @mcp.tool(description="Close a sandbox when the query is answered. Its trace stays available.")
    def close_sandbox(sandbox_id: str) -> dict:
        return {"sandbox_id": sandbox_id, "closed": wb.pool.close(sandbox_id)}

    @mcp.tool(description="The connector calls made for one query: tool, arguments, success, evidence ids, time. "
                          "Pass a sandbox id, or the run id a host sent with direct tool calls. For evaluation.")
    def get_trace(sandbox_id: str) -> dict:
        return {"sandbox_id": sandbox_id, "calls": wb.env.calls(sandbox_id)}

    @mcp.tool(description="Save a working flow as a skill that later sandboxes can run with skills.run(name, ...). "
                          "code must define run(**kwargs) and may use tools and skills. The description says what it "
                          "does, what arguments it takes and what it returns.")
    def save_skill(name: str, description: str, code: str, notes: str = "") -> dict:
        try:
            return wb.skills.save(name, description, code, notes)
        except (ValueError, SyntaxError) as e:     # ToolError: the reason reaches the model, so it can fix the code
            raise ToolError(str(e)) from e

    @mcp.tool(description="List saved skills: name and description.")
    def list_skills() -> dict:
        return {"skills": wb.skills.list()}

    @mcp.tool(description="The server manifest: connectors and how each system is reached, sandbox policy, skills.")
    def get_manifest() -> dict:
        return wb.manifest()

    @mcp.resource("kestrel://manifest", mime_type="application/json", description="The server manifest")
    def manifest_resource() -> dict:
        return wb.manifest()

    @mcp.resource("kestrel://skills/{name}", mime_type="application/json", description="A saved skill: SKILL.md and code")
    def skill_resource(name: str) -> dict:
        return wb.skills.read(name)

    @mcp.prompt(description="Ask a question of Kestrelmark's systems")
    def answer_question(question: str) -> str:
        return (f"{question}\n\nUse the Kestrelmark execute tool. Give a short answer, then the evidence ids it rests "
                "on. If the systems do not contain the answer, or the question assumes something they contradict, "
                "say so instead of guessing.")

    return mcp


RUN_ID_META = "kestrel/run_id"   # request metadata a host sets on direct tool calls, so they join one trace
_JSON_TYPES = {"string": str, "integer": int}


def _direct_tool(wb: Workbench, spec: dict):
    """One connector as an MCP tool, with its own typed arguments. Calls are logged under the host's run id."""
    props, required = spec["parameters"]["properties"], spec["parameters"].get("required", [])

    def call(ctx: Context, **args):
        meta = getattr(ctx.request_context, "meta", None) or {}
        run_id = meta.get(RUN_ID_META, "direct") if isinstance(meta, dict) else "direct"
        return wb.env.call(spec["name"], run_id=run_id, **args)

    params = [inspect.Parameter("ctx", inspect.Parameter.KEYWORD_ONLY, annotation=Context)]
    for name, p in props.items():
        kind = _JSON_TYPES.get(p.get("type"), str)
        params.append(inspect.Parameter(name, inspect.Parameter.KEYWORD_ONLY, annotation=kind) if name in required
                      else inspect.Parameter(name, inspect.Parameter.KEYWORD_ONLY, default=None,
                                             annotation=kind | None))
    call.__signature__ = inspect.Signature(params, return_annotation=dict)
    call.__annotations__ = {p.name: p.annotation for p in params} | {"return": dict}
    call.__name__ = spec["name"]
    return call
