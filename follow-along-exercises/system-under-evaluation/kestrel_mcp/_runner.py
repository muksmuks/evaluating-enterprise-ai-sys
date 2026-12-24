"""The process inside a sandbox. Standard library only: it holds no credentials and imports nothing of ours.

It reads one JSON request per line on stdin ({"code": ...}), runs the code in a namespace that persists
between requests, and writes one JSON reply per line on stdout. Code reaches the company systems only
through `tools`, which forwards each call to the bridge with this sandbox's token.

Names available to the code:
    tools.<name>(**args)     call a connector tool, e.g. tools.hr_sql(sql="SELECT ...")
    tools.call(name, **args) the same, by name
    tools.names()            the tool names; help(tools.hr_sql) shows a tool's description
    skills.list()            saved skills: name and description
    skills.run(name, **kw)   run a saved skill here, in this sandbox
    skills.source(name)      a skill's code
"""
import contextlib
import io
import json
import os
import sys
import traceback
import urllib.error
import urllib.request

BRIDGE, TOKEN, SKILLS_DIR = sys.argv[1], sys.argv[2], sys.argv[3]


def _post(path, body):
    req = urllib.request.Request(BRIDGE + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"content-type": "application/json", "authorization": "Bearer " + TOKEN})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"error": f"bridge refused the call: {e.read().decode(errors='replace')}"}


class _Tools:
    def __init__(self):
        self._specs = {t["name"]: t for t in _post("/tools", {})["tools"]}
        for name, spec in self._specs.items():
            def fn(_name=name, **args):
                return self.call(_name, **args)
            fn.__name__, fn.__doc__ = name, spec["description"] + "\nArguments: " + ", ".join(
                f"{k}{'' if k in spec['parameters'].get('required', []) else '?'}"
                for k in spec["parameters"]["properties"])
            setattr(self, name, fn)

    def call(self, tool, /, **args):          # positional-only: a connector may itself take a "name" argument
        return _post("/call", {"tool": tool, "args": args})

    def names(self):
        return sorted(self._specs)


class _Skills:
    def list(self):
        out = []
        for name in sorted(os.listdir(SKILLS_DIR)) if os.path.isdir(SKILLS_DIR) else []:
            md = os.path.join(SKILLS_DIR, name, "SKILL.md")
            if os.path.exists(md):
                desc = next((ln.split(":", 1)[1].strip() for ln in open(md, encoding="utf-8")
                             if ln.startswith("description:")), "")
                out.append({"name": name, "description": desc})
        return out

    def source(self, name):
        with open(os.path.join(SKILLS_DIR, name, "skill.py"), encoding="utf-8") as f:
            return f.read()

    def run(self, name, **kwargs):
        ns = {"tools": tools, "skills": self, "__name__": f"skill_{name}"}
        exec(compile(self.source(name), f"<skill {name}>", "exec"), ns)
        return ns["run"](**kwargs)


tools, skills = _Tools(), _Skills()
namespace = {"tools": tools, "skills": skills, "__name__": "__sandbox__"}

for line in sys.stdin:
    request = json.loads(line)
    out, err, error = io.StringIO(), io.StringIO(), None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            exec(compile(request["code"], "<execute>", "exec"), namespace)
        except BaseException as e:      # report the error to the model; the sandbox and its state live on
            error = "".join(traceback.format_exception(type(e), e, e.__traceback__.tb_next))   # from the code's frame
    sys.__stdout__.write(json.dumps({"stdout": out.getvalue(), "stderr": err.getvalue(), "error": error}) + "\n")
    sys.__stdout__.flush()
