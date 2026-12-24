"""Runs inside a sandbox, which provides `tools` (the connectors) and `skills` (the other skills)."""


def _author(name):
    rows = tools.hr_sql(sql=(
        "SELECT e.employee_id, e.name, e.title, e.office, e.manager_id, m.name AS manager "
        "FROM employees e LEFT JOIN employees m ON m.employee_id = e.manager_id "
        "WHERE e.name = '" + name.replace("'", "''") + "'"))
    return dict(zip(rows["columns"], rows["rows"][0])) if rows["rows"] else None


def run(issue: str, repo: str = "", limit: int = 3) -> dict:
    args = {"q": issue, "limit": limit, **({"repo": repo} if repo else {})}
    candidates = []
    for pr in tools.code_search(**args)["items"]:
        a = _author(pr["author"]) if pr.get("author") else None
        evidence = [pr["evidence_id"]] + ([f"employee:{a['employee_id']}"] if a else [])
        candidates.append({"pull": pr["evidence_id"], "title": pr["title"], "state": pr["state"],
                           "merged_at": pr.get("merged_at"), "author": a or {"name": pr.get("author")},
                           "evidence": evidence})
    return {"issue": issue, "candidates": candidates}
