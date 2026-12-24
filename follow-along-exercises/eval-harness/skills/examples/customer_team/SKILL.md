---
name: customer_team
description: The account team of a customer, found by name. Returns the account executive and the customer success manager, each with their employee id, title, office and manager, plus the evidence ids. Use it for questions about who looks after a customer and who those people report to.
---

Use it for questions such as "Who manages Brightwater Energy's customer success manager?" or "Which
office is Larkspur Manufacturing's account executive in?".

    skills.run("customer_team", customer="Brightwater Energy")

`customer` is matched as part of the name, so several customers can come back; check `matches`.
Cite the `evidence` ids: the CRM record and each employee record the answer rests on.
