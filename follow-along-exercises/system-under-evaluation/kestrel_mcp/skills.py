"""Skills: a flow that worked, saved so that any later sandbox can run it again.

A skill is a folder with two files:

    skills/<name>/SKILL.md   name and description (front matter), then notes on when and how to use it
    skills/<name>/skill.py   def run(**kwargs): ...   using `tools` (and `skills`) as in the sandbox

The description is what a model reads when it decides whether a skill fits its task, so it says
what the skill does and what it returns. Sandboxes read skills; only the server writes them.
"""
from __future__ import annotations

import ast
import os
import re

NAME = re.compile(r"^[a-z][a-z0-9_]{2,47}$")


class SkillStore:
    def __init__(self, root: str):
        self.root = os.path.abspath(root)
        os.makedirs(self.root, exist_ok=True)

    def save(self, name: str, description: str, code: str, notes: str = "") -> dict:
        if not NAME.match(name):
            raise ValueError("a skill name is 3-48 characters: lower-case letters, digits and _ , starting with a letter")
        if not description.strip():
            raise ValueError("a skill needs a description: it is how a model finds the skill")
        tree = ast.parse(code)                         # a syntax error is reported before anything is written
        if not any(isinstance(n, ast.FunctionDef) and n.name == "run" for n in tree.body):
            raise ValueError("a skill's code must define a top-level function run(**kwargs)")
        folder = os.path.join(self.root, name)
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(f"---\nname: {name}\ndescription: {' '.join(description.split())}\n---\n\n"
                    f"{notes.strip() or description.strip()}\n\nRun it in a sandbox: `skills.run({name!r}, ...)`\n")
        with open(os.path.join(folder, "skill.py"), "w", encoding="utf-8") as f:
            f.write(code.rstrip() + "\n")
        return {"name": name, "saved": f"skills/{name}/SKILL.md, skills/{name}/skill.py"}

    def list(self) -> list[dict]:
        out = []
        for name in sorted(os.listdir(self.root)):
            md = os.path.join(self.root, name, "SKILL.md")
            if os.path.exists(md):
                with open(md, encoding="utf-8") as f:
                    desc = next((ln.split(":", 1)[1].strip() for ln in f if ln.startswith("description:")), "")
                out.append({"name": name, "description": desc})
        return out

    def read(self, name: str) -> dict:
        folder = os.path.join(self.root, name)
        if not NAME.match(name) or not os.path.isdir(folder):
            raise KeyError(f"no skill named {name!r}")
        with open(os.path.join(folder, "SKILL.md"), encoding="utf-8") as f, \
                open(os.path.join(folder, "skill.py"), encoding="utf-8") as g:
            return {"name": name, "skill_md": f.read(), "code": g.read()}

    def delete(self, name: str) -> bool:
        import shutil
        folder = os.path.join(self.root, name)
        if NAME.match(name) and os.path.isdir(folder):
            shutil.rmtree(folder)
            return True
        return False
