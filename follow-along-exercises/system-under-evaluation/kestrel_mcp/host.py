"""A minimal MCP host: a language model as the outer loop, the workbench as its only tool provider.

This is what Claude Desktop, Claude Code or an OpenAI agent do when connected to the server, cut down
to the part an evaluation needs: list the server's tools, hand them to the model, run the calls it
makes, and stop when it submits an answer. The result is a Response like every other system's, with
the sandbox traces as its trajectory, so evalkit scores it the same way.

It is a stand-in. What the company ships is the server (manifest, tools, sandbox, skills); by default
the reasoning loop belongs to the assistant the user brings. This host exists so that an evaluation can
drive the server, and a score made with it is a score of this host, this model and the server together.

    from kestrel_mcp.host import McpAgent
    agent = McpAgent("http://127.0.0.1:8765/mcp")                  # code mode: the model writes programs
    agent = McpAgent(url, mode="direct")                             # direct mode: one connector call per tool call
    response = agent.answer({"id": "Q0220", "question": "..."})

Direct mode needs a server started with direct tools (python -m kestrel_mcp --direct-tools). Its calls carry
the run id in request metadata, so the server logs them under one trace, as a sandbox does for code mode.
"""
from __future__ import annotations

import asyncio
import json
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

from mcp import Client

from kestrel_assistant.agent import SUBMIT
from kestrel_assistant.llm import AnthropicClient, turn_cost
from kestrel_assistant.response import Passage, Response

SYSTEM = """You are Kestrelmark's internal search assistant, connected to the company's systems through an MCP
server. Answer the employee's question using only what the server's tools return.

- Write code that does the work: search, follow references between systems, filter, join and count inside the
  sandbox, and print only what you need.
- If the sources do not contain the answer, or the question assumes something the sources contradict, say so
  and set found to false. Never guess.
- Finish by calling submit_answer once, with a short answer and the evidence ids of the records you used.

The server's own guide:
{guide}"""

SYSTEM_DIRECT = """You are Kestrelmark's internal search assistant, connected to the company's systems through an MCP
server. Answer the employee's question using only what the server's tools return.

- Call the connector tools to search, look up records and follow references between systems.
- If the sources do not contain the answer, or the question assumes something the sources contradict, say so
  and set found to false. Never guess.
- Finish by calling submit_answer once, with a short answer and the evidence ids of the records you used.

Today is {today}."""

RUN_ID_META = "kestrel/run_id"
WORKBENCH_TOOLS = {"execute", "close_sandbox", "get_trace", "save_skill", "list_skills", "get_manifest"}


class McpAgent:
    # Tools the model may call during an evaluation. save_skill is left out on purpose: a skill saved while
    # answering one question would change the system that answers the next one.
    EXPOSE = ("execute", "list_skills")

    def __init__(self, url: str, client=None, max_turns: int = 12, expose=None, version: str = "m1",
                 mode: str = "code", env=None):
        if mode not in ("code", "direct"):
            raise ValueError("mode is 'code' or 'direct'")
        self.url, self.max_turns, self.mode, self.env = url, max_turns, mode, env
        self.expose = tuple(expose) if expose is not None else (self.EXPOSE if mode == "code" else None)
        self.client = client or AnthropicClient()
        system = "mcp-current-system" if mode == "code" else "mcp-baseline"
        self.name = f"{system} {version} ({self.client.model})"

    def answer(self, question: dict | str, run_id: str | None = None) -> Response:
        """Synchronous, so the evaluation harness can call it; the MCP client runs on its own event loop."""
        run_id = f"{run_id or 'run'}#{uuid.uuid4().hex[:8]}"   # unique, so a rerun never joins an earlier trace
        with ThreadPoolExecutor(1) as pool:
            return pool.submit(asyncio.run, self._answer(question, run_id)).result()

    async def _answer(self, question, run_id: str) -> Response:
        q = question["question"] if isinstance(question, dict) else question
        qid = question.get("id", "") if isinstance(question, dict) else ""
        started, tokens_in, tokens_out, turns, spent = time.time(), 0, 0, 0, 0.0
        final, error, sandboxes, executes = None, None, [], 0
        async with Client(self.url) as mcp:
            listed = await mcp.list_tools()
            expose = self.expose or tuple(t.name for t in listed.tools if t.name not in WORKBENCH_TOOLS)
            if self.mode == "direct" and not expose:
                raise RuntimeError("the server offers no connector tools; start it with direct tools")
            tools = [{"name": t.name, "description": t.description or "", "parameters": t.input_schema}
                     for t in listed.tools if t.name in expose] + [SUBMIT]
            today = getattr(self.env, "today", "") if self.env is not None else ""
            system = (SYSTEM.format(guide=mcp.instructions or "") if self.mode == "code"
                      else SYSTEM_DIRECT.format(today=today or "given by the records"))
            messages: list[dict] = [{"role": "user", "content": q}]
            try:
                for turns in range(1, self.max_turns + 1):
                    turn = self.client.turn(system, messages, tools)
                    tokens_in, tokens_out = tokens_in + turn.input_tokens, tokens_out + turn.output_tokens
                    spent += turn_cost(self.client.model, turn)
                    if turn.stop_reason == "refusal":
                        error = "the model declined the request"
                        break
                    messages.append(self.client.assistant_message(turn))
                    if not turn.tool_calls:
                        final = {"answer": turn.text.strip(), "evidence_ids": [], "found": True}
                        break
                    results = []
                    for call in turn.tool_calls:
                        if call.name == "submit_answer":
                            final = call.args
                            results.append((call, "submitted", False))
                            continue
                        if call.name not in expose:
                            results.append((call, f"tool {call.name} is not available here", True))
                            continue
                        r = await mcp.call_tool(call.name, call.args, meta={RUN_ID_META: run_id})
                        text = "".join(getattr(c, "text", "") for c in r.content)
                        if call.name == "execute":
                            executes += 1
                            sid = json.loads(text).get("sandbox_id") if text.startswith("{") else None
                            if sid and sid not in sandboxes:
                                sandboxes.append(sid)
                        results.append((call, text, bool(r.is_error)))
                    if final is not None:
                        break
                    messages.append(self.client.tool_results_message(results))
            except Exception as e:             # a failed run is a result too
                error = f"{type(e).__name__}: {e}"
            trace = []
            if self.mode == "direct":          # direct calls were logged under the run id
                r = await mcp.call_tool("get_trace", {"sandbox_id": run_id})
                trace += json.loads(r.content[0].text)["calls"]
            for sid in sandboxes:              # the trajectory: every connector call the sandboxes made
                r = await mcp.call_tool("get_trace", {"sandbox_id": sid})
                trace += json.loads(r.content[0].text)["calls"]
                await mcp.call_tool("close_sandbox", {"sandbox_id": sid})
        final = final or {"answer": "", "evidence_ids": [], "found": False}
        abstained = not final.get("found", True) or not final.get("answer")
        seen = {e for c in trace for e in c["evidence_ids"]}
        citations = [e for e in final.get("evidence_ids", []) if isinstance(e, str)]
        return Response(
            question_id=qid, question=q, answer=final.get("answer", ""), abstained=abstained,
            confidence=0.0 if abstained else 1.0, citations=citations,
            passages=[Passage(e, "cited", "") for e in citations if e in seen], trace=trace,
            usage=dict(tool_calls=len(trace), turns=turns, executes=executes, sandboxes=len(sandboxes),
                       context_chars=0, input_tokens=tokens_in, output_tokens=tokens_out,
                       cost_usd=round(spent, 6)),
            latency_ms=round((time.time() - started) * 1000, 1), system=self.name,
            config=dict(model=self.client.model, effort=getattr(self.client, "effort", None),
                        max_turns=self.max_turns, mode=self.mode, tools=sorted(expose) if self.mode == "code" else "connectors"),
            error=error)
