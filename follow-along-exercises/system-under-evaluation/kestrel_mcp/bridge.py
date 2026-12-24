"""The bridge: the only door from a sandbox to the company systems.

Code in a sandbox calls `tools.hr_sql(...)`; that becomes an HTTP request to this bridge with the
sandbox's token. The bridge checks the token (the sandbox must exist and not have expired), applies
the policy, and makes the call with the server's own access to the systems. Credentials therefore
never enter the sandbox, every call passes one place where it can be checked and logged, and each
call is recorded under the sandbox id, so a sandbox's trace is the trajectory of the query.
"""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Bridge:
    def __init__(self, env, pool_ref, host: str = "127.0.0.1", port: int = 0):
        self.env, self.pool_ref = env, pool_ref       # pool_ref() returns the SandboxPool
        bridge = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):                 # keep stdout clean (stdio transport uses it)
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or "{}")
                token = self.headers.get("authorization", "").removeprefix("Bearer ")
                status, out = bridge.handle(self.path, token, body)
                data = json.dumps(out, ensure_ascii=False).encode()
                self.send_response(status)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        self.httpd = ThreadingHTTPServer((host, port), Handler)
        self.url = f"http://{host}:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def handle(self, path: str, token: str, body: dict) -> tuple[int, dict]:
        pool = self.pool_ref()
        box = pool.by_token(token)
        if box is None:
            return 403, {"error": "unknown or expired sandbox"}
        if path == "/tools":
            return 200, {"tools": self.env.tool_specs()}
        if path != "/call":
            return 404, {"error": "no such endpoint"}
        if box.calls >= pool.policy.max_calls:            # a policy check: every call passes here
            return 429, {"error": f"tool-call limit of {pool.policy.max_calls} reached for this sandbox"}
        box.calls += 1
        args = body.get("args") or {}
        try:
            return 200, self.env.call(body.get("tool", ""), run_id=box.id, **args)
        except TypeError as e:
            return 200, {"error": f"bad arguments: {e}"}

    def close(self) -> None:
        self.httpd.shutdown()
