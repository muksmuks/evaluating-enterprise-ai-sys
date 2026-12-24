"""The systems under evaluation.

    search-v1, search-v2, search-v3   Kestrel Search Assistant (deterministic, no model needed)
    agent                             Kestrel Agent (a language model calling the tools; needs credentials)
    mcp-current-system                          A model on the MCP workbench writing code in a sandbox (needs credentials)
    mcp-baseline                        A model on the MCP workbench calling each connector as a tool (needs credentials)

    from kestrel_env import Environment
    from kestrel_assistant import make_system
    with Environment() as env:
        system = make_system("search-v3", env)
        response = system.answer({"id": "Q0220", "question": "Which office is ..."})
"""
from .agent import ToolAgent
from .llm import AnthropicClient, available, cheapest_model, ensure_model, estimate_cost
from .response import Passage, Response
from .search import NOT_FOUND, VERSIONS, SearchAssistant, SearchConfig

SYSTEMS = ["search-v1", "search-v2", "search-v3", "agent", "mcp-current-system", "mcp-baseline"]
# How each MCP system calls the workbench: code in a sandbox, or one connector call per turn.
MCP_MODES = {"mcp-current-system": "code", "mcp-baseline": "direct"}


def make_system(name: str, env, **options):
    """Build a system by name. Options override its configuration, e.g. make_system("search-v3", env, k=10)."""
    if name.startswith("search-"):
        return SearchAssistant(env, name.split("-", 1)[1], **options)
    if name == "agent":
        return ToolAgent(env, **options)
    if name in MCP_MODES:
        return _mcp_agent(MCP_MODES[name], env, **options)
    raise ValueError(f"unknown system {name!r}; choose from {SYSTEMS}")


def _workbench_url(env) -> str:
    """One workbench per environment, started on first use and closed with the environment.

    It serves both the execute tool and the 23 connectors as direct tools, and starts with an empty skill
    store of its own, so skills saved in another notebook never change the system being evaluated."""
    wb = getattr(env, "_workbench", None)
    if wb is None:
        import tempfile
        from kestrel_env.env import _free_port
        from kestrel_mcp import Workbench
        wb = Workbench(env, skills_dir=tempfile.mkdtemp(prefix="kestrel-skills-"), direct_tools=True)
        wb.url = wb.serve_in_thread(port=_free_port())
        env._workbench, close = wb, env.close

        def close_both():
            wb.close()
            close()
        env.close = close_both
    return wb.url


def _mcp_agent(mode: str, env, model: str | None = None, effort: str = "medium", client=None, **options):
    from kestrel_mcp.host import McpAgent
    return McpAgent(_workbench_url(env), client=client or AnthropicClient(model=model, effort=effort),
                    mode=mode, env=env, **options)


__all__ = ["AnthropicClient", "NOT_FOUND", "Passage", "Response", "SYSTEMS", "SearchAssistant", "SearchConfig",
           "ToolAgent", "VERSIONS", "available", "cheapest_model", "ensure_model", "estimate_cost", "make_system"]
