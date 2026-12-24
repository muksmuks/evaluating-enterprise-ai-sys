"""Stage 2, generate: ask the system under evaluation every question, and keep everything it did.

The system is the MCP configuration of notebook 04b: a language model as the host, the Kestrelmark
workbench as its only tool provider, writing programs that run in a fresh sandbox for each question.

Output
  2-responses/responses.jsonl    one line per (question, repeat): the answer, citations, abstention, the full
                                 trajectory (every connector call with its arguments, result ids and time),
                                 tokens, dollars, latency, and the error if the system failed
  2-responses/system_card.json   what answered: system, model, effort, MCP server and policy, tools offered,
                                 and the fingerprints of the system's code and of the harness

Why: the scores of stage 3 are only as trustworthy as this record. Every metric is computed from it, so a
score can always be traced back to the exact answer and trajectory behind it, and stage 3 can be rerun with
a new metric or a new judge without asking the system again. Each line is written as soon as it exists,
so an interrupted run resumes where it stopped instead of paying for the same answers twice.
"""
from __future__ import annotations

import json
import tempfile
import time
from contextlib import contextmanager

from .config import HARNESS_DIR, RunConfig, RunPaths
from .prepare import load_evalset


def resolve_model(name: str) -> str:
    from kestrel_assistant import cheapest_model
    return cheapest_model() if name in ("", "cheapest", None) else name


def code_fingerprint(*folders) -> str:
    import hashlib
    h = hashlib.sha256()
    for folder in folders:
        for p in sorted(folder.glob("*.py")):
            h.update(p.read_bytes())
    return h.hexdigest()[:12]


def harness_fingerprint() -> str:
    return code_fingerprint(HARNESS_DIR)


def freeze_skills(source: str, target: str) -> dict:
    """Copy the frozen skills into the run's own store, make it read-only, and check the copy is identical."""
    import os
    import shutil
    from .config import skill_store
    before = skill_store(source)
    for name in before["skills"]:
        shutil.copytree(os.path.join(source, name), os.path.join(target, name))
    for folder, _, files in os.walk(target):
        for f in files:
            os.chmod(os.path.join(folder, f), 0o444)
    after = skill_store(target)
    if after["sha"] != before["sha"]:
        raise RuntimeError("the skill store changed while it was being copied; run again")
    return {"sha": before["sha"], "skills": before["skills"], "source": source}


@contextmanager
def mcp_system(cfg: RunConfig, env, client=None):
    """The system under evaluation, built from the run configuration's MCP settings. Yields (agent, card)."""
    from kestrel_assistant import AnthropicClient
    from kestrel_mcp import Policy, Workbench
    from kestrel_mcp.host import McpAgent
    from evalkit.harness import system_fingerprint
    m = cfg.system.mcp
    wb, frozen = None, {"sha": None, "skills": []}
    if m.server == "in-process":
        from kestrel_env.env import _free_port
        # a skill store of its own: empty, or a read-only copy of the frozen skills the configuration names,
        # so skills saved elsewhere, or edited during the run, cannot change the system being measured
        skills_dir = tempfile.mkdtemp(prefix="harness-skills-")
        if m.skills:
            frozen = freeze_skills(m.skills, skills_dir)
        wb = Workbench(env, skills_dir=skills_dir, policy=Policy(ttl_s=m.sandbox_ttl_s))
        url = wb.serve_in_thread(port=_free_port())
        manifest = wb.manifest()
        server = dict(kind="in-process workbench (notebook 04b)", connectors=len(env.tool_specs()),
                      sandbox_ttl_s=m.sandbox_ttl_s, manifest_version=manifest.get("version"))
    else:
        url = m.server
        server = dict(kind="external MCP server", url=url)
    client = client or AnthropicClient(model=resolve_model(cfg.system.model), effort=cfg.system.effort)
    agent = McpAgent(url, client=client, max_turns=m.max_turns, mode=m.mode, env=env,
                     version=f"harness-{cfg.fingerprint()}")
    card = dict(system=cfg.system.name, label=agent.name, model=client.model, effort=getattr(client, "effort", None),
                mode=m.mode, max_turns=m.max_turns, tools_offered=list(agent.expose), server=server,
                repeats=cfg.system.repeats, system_code=system_fingerprint(), harness_code=harness_fingerprint(),
                skill_store=frozen)
    try:
        yield agent, card
    finally:
        if wb is not None:
            wb.close()


def load_responses(paths: RunPaths) -> list[dict]:
    if not paths.responses.exists():
        return []
    return [json.loads(x) for x in paths.responses.read_text(encoding="utf-8").splitlines() if x.strip()]


def generate(cfg: RunConfig, paths: RunPaths, env=None, client=None, progress: bool = True) -> dict:
    from kestrel_assistant import Response
    from evalkit.harness import system_fingerprint
    evalset = load_evalset(paths)
    code = system_fingerprint()
    saved = load_responses(paths)
    stale = {r.get("system_code") for r in saved} - {code, None}
    if stale:                                       # resuming would mix answers from two versions of the system
        raise RuntimeError(f"the system's code changed since {paths.root.name} saved its answers; "
                           "delete that run folder or give this run a new run id")
    done = {(r["question_id"], r["repeat"]) for r in saved if not r.get("error")}
    if done and paths.responses.exists():           # keep successful answers; failed ones are asked again
        keep = [r for r in load_responses(paths) if (r["question_id"], r["repeat"]) in done]
        paths.responses.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
    todo = [(q, k) for q in evalset for k in range(cfg.system.repeats) if (q["id"], k) not in done]
    if not todo:
        if progress:
            print(f"generate: all {len(done)} answers already saved in {paths.responses.parent.name}/, nothing to ask")
        return json.loads(paths.system_card.read_text()) if paths.system_card.exists() else {}

    own_env = env is None
    if own_env:
        from kestrel_env import Environment
        env = Environment()
    run_id = paths.root.name
    started = time.time()
    try:
        with mcp_system(cfg, env, client) as (agent, card):
            if progress:
                print(f"generate: {len(todo)} answers to get from {card['label']}"
                      + (f" ({len(done)} already saved)" if done else ""))
            with paths.responses.open("a", encoding="utf-8") as f:
                for n, (q, k) in enumerate(todo, 1):
                    try:
                        r = agent.answer(q, run_id=f"{run_id}:{q['id']}:{k}")
                    except Exception as e:  # noqa: BLE001 - a failed question is a result, not a crash
                        r = Response(q["id"], q["question"], "", True, 0.0, [], [], [], {}, 0.0, card["label"],
                                     error=f"{type(e).__name__}: {e}")
                    r.question_id = q["id"]
                    f.write(json.dumps(dict(r.to_dict(), repeat=k, system_code=code), ensure_ascii=False) + "\n")
                    f.flush()
                    if progress:
                        u = r.usage or {}
                        status = f"error: {r.error[:60]}" if r.error else f"{len(r.trace)} connector calls"
                        print(f"  [{n}/{len(todo)}] {q['id']} repeat {k}: {r.latency_ms / 1000:.1f} s, "
                              f"{u.get('input_tokens', 0) + u.get('output_tokens', 0):,} tokens, "
                              f"USD {u.get('cost_usd', 0):.4f}, {status}")
            card = dict(card, generated_at=time.strftime("%Y-%m-%dT%H:%M:%S"), seconds=round(time.time() - started, 1))
            paths.system_card.write_text(json.dumps(card, indent=1), encoding="utf-8")
    finally:
        if own_env:
            env.close()
    return card
