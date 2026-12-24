"""Runs inside a sandbox, which provides `tools` (the connectors) and `skills` (the other skills)."""


def _person(employee_id):
    """One employee with their manager, from the HR database; None if the id is unknown."""
    rows = tools.hr_sql(sql=(
        "SELECT e.employee_id, e.name, e.title, e.office, e.manager_id, m.name AS manager "
        "FROM employees e LEFT JOIN employees m ON m.employee_id = e.manager_id "
        f"WHERE e.employee_id = '{employee_id}'"))
    return dict(zip(rows["columns"], rows["rows"][0])) if rows["rows"] else None


def run(customer: str) -> dict:
    found = tools.crm_list_customers(name=customer)["items"]
    matches = []
    for c in found:
        team, evidence = {}, [c["evidence_id"]]
        for role, key in (("account_executive", "account_executive_id"), ("customer_success_manager", "csm_id")):
            p = _person(c[key]) if c.get(key) else None
            team[role] = p
            if p:
                evidence.append(f"employee:{p['employee_id']}")
                if p.get("manager_id"):
                    evidence.append(f"employee:{p['manager_id']}")
        matches.append({"customer_id": c["customer_id"], "customer": c["name"], **team, "evidence": evidence})
    return {"query": customer, "matches": matches}
