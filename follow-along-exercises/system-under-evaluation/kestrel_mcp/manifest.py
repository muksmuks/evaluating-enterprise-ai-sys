"""The manifest: one document that says what this server offers and on what terms.

A host can read it before the first call (resource kestrel://manifest, or the get_manifest tool).
It lists the MCP tools, the connectors a sandbox can reach and how each system is accessed, the
sandbox policy, and the saved skills. It is also the record an evaluation report cites: which
tools, which policy and which skills were in place when a run was scored.
"""
from __future__ import annotations

from dataclasses import asdict

SERVER = {"name": "kestrelmark-workbench", "version": "1.0.0",
          "description": "Kestrelmark's company systems for an agent: code runs in a short-lived sandbox per query, "
                         "calls the systems through typed connectors, and can be saved as a skill."}

SYSTEMS = {   # system -> (how it is reached, tool-name prefix)
    "HR": ("sql", "hr_"), "Boxshare": ("vector", "boxshare_"), "Meetings": ("vector", "meetings_"),
    "CRM": ("api", "crm_"), "Support": ("api", "support_"), "Chat": ("api", "chat_"), "Code": ("api", "code_"),
}


def signature(spec: dict) -> str:
    p = spec["parameters"]
    args = ", ".join(k if k in p.get("required", []) else f"{k}=None" for k in p["properties"])
    return f"tools.{spec['name']}({args})"


def connectors(tool_specs: list[dict]) -> list[dict]:
    return [{"system": system, "access": access,
             "tools": [signature(t) for t in tool_specs if t["name"].startswith(prefix)]}
            for system, (access, prefix) in SYSTEMS.items()]


def build_manifest(tool_specs: list[dict], mcp_tools: list[str], policy, skills: list[dict], today: str) -> dict:
    return {**SERVER, "today": today,
            "transports": ["stdio", "streamable-http"],
            "mcp": {"tools": mcp_tools, "resources": ["kestrel://manifest", "kestrel://skills/{name}"],
                    "prompts": ["answer_question"]},
            "connectors": connectors(tool_specs),
            "sandbox": {**asdict(policy), "language": "python",
                        "names": ["tools.<name>(**args)", "tools.call(name, **args)", "tools.names()",
                                  "skills.list()", "skills.run(name, **kwargs)", "skills.source(name)"],
                        "credentials": "none inside the sandbox; calls go through the bridge"},
            "skills": skills}
