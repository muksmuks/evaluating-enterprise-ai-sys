"""Sandboxes: one Python process per query, kept for a fixed time, where programmatic tool calls run.

A sandbox here is a separate Python process (`python -I`) with an empty environment and its own
working directory. It has no credentials: the only way out is the bridge, which checks its token.
That is enough to show the design, not to contain hostile code: production systems run each
sandbox in a container or micro-VM with no network except the bridge.
"""
from __future__ import annotations

import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field

RUNNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_runner.py")


@dataclass
class Policy:
    ttl_s: float = 600            # a sandbox lives this long after it is created, then it is removed
    exec_timeout_s: float = 60    # one execute call may run this long; past it the sandbox is killed
    max_output_chars: int = 8000  # what goes back to the model is cut to this
    max_calls: int = 200          # tool calls one sandbox may make through the bridge


@dataclass
class Sandbox:
    id: str
    token: str
    created: float
    expires: float
    proc: subprocess.Popen
    workdir: str
    executions: int = 0
    calls: int = 0
    lock: threading.Lock = field(default_factory=threading.Lock)

    @property
    def expires_in_s(self) -> int:
        return max(0, round(self.expires - time.time()))

    def alive(self) -> bool:
        return self.proc.poll() is None and time.time() < self.expires


class SandboxPool:
    def __init__(self, bridge_url: str, skills_dir: str, policy: Policy | None = None):
        self.bridge_url, self.skills_dir = bridge_url, skills_dir
        self.policy = policy or Policy()
        self.sandboxes: dict[str, Sandbox] = {}
        self._lock = threading.Lock()
        self._stop = threading.Event()
        threading.Thread(target=self._reap, daemon=True).start()

    # ---------------------------------------------------------------- lifecycle
    def create(self) -> Sandbox:
        sid, token = "sbx-" + secrets.token_hex(4), secrets.token_urlsafe(24)
        workdir = tempfile.mkdtemp(prefix=sid + "-")
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT") if k in os.environ}   # no keys, no tokens
        proc = subprocess.Popen([sys.executable, "-I", "-u", RUNNER, self.bridge_url, token, self.skills_dir],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                cwd=workdir, env=env, text=True, encoding="utf-8")
        now = time.time()
        box = Sandbox(sid, token, now, now + self.policy.ttl_s, proc, workdir)
        with self._lock:
            self.sandboxes[sid] = box
        return box

    def get(self, sid: str) -> Sandbox | None:
        box = self.sandboxes.get(sid)
        return box if box and box.alive() else None

    def by_token(self, token: str) -> Sandbox | None:
        return next((b for b in list(self.sandboxes.values()) if b.token == token and b.alive()), None)

    def close(self, sid: str) -> bool:
        with self._lock:
            box = self.sandboxes.pop(sid, None)
        if box:
            box.proc.kill()
            box.proc.wait()
            shutil.rmtree(box.workdir, ignore_errors=True)
        return box is not None

    def close_all(self) -> None:
        self._stop.set()
        for sid in list(self.sandboxes):
            self.close(sid)

    def _reap(self) -> None:
        while not self._stop.wait(1.0):
            for sid, box in list(self.sandboxes.items()):
                if not box.alive():
                    self.close(sid)

    # ---------------------------------------------------------------- running code
    def execute(self, box: Sandbox, code: str) -> dict:
        """Run code in the sandbox. Variables, imports and functions persist until the sandbox expires."""
        calls_before = box.calls
        reply: dict = {}
        with box.lock:                      # one execution at a time per sandbox
            box.executions += 1
            box.proc.stdin.write(json.dumps({"code": code}) + "\n")
            box.proc.stdin.flush()
            reader = threading.Thread(target=lambda: reply.update(json.loads(box.proc.stdout.readline() or "{}")))
            reader.start()
            reader.join(self.policy.exec_timeout_s)
        if reader.is_alive() or not reply:
            self.close(box.id)
            reply = {"stdout": "", "stderr": "", "error": f"execution stopped after {self.policy.exec_timeout_s:.0f}s; "
                     "the sandbox was removed and its state is gone"}
        return {"sandbox_id": box.id, "stdout": self._cut(reply.get("stdout", "")),
                "stderr": self._cut(reply.get("stderr", "")), "error": reply.get("error"),
                "tool_calls": box.calls - calls_before, "expires_in_s": box.expires_in_s}

    def _cut(self, text: str) -> str:
        n = self.policy.max_output_chars
        return text if len(text) <= n else text[:n] + f"\n... [{len(text) - n} more characters cut: print less]"
