---
id: MTG-0013
title: "Lumen Query product sync"
date: 2025-09-17
type: "product_sync"
product: "Lumen Query"
attendees:
  - "Leela Adeyemi (Product Manager, Lumen Query)"
  - "Oliver Costa (Engineering Manager, Lumen Query)"
  - "Marek Reddy (Software Engineer, Lumen Query)"
  - "Vikram Bose (Staff Engineer, Lumen Query)"
  - "Mei Morgan (Senior Software Engineer, Lumen Query)"
  - "Lars Wang (Product Designer, Lumen Query)"
---
# Lumen Query product sync

*17 September 2025*

**Leela Adeyemi:** Morning, everyone. Thanks for joining. Let's start with quick status updates, then move on to the SQL explanation panel. Oliver, would you like to go first?

**Oliver Costa:** Sure. The answer composer work is progressing well. Vikram has the streaming output working for simple aggregations, and we're now handling joins across two tables. Joins with more than two tables are next, and that's where I expect most of the remaining effort to go.

**Vikram Bose:** That's right. The main risk is latency on wide warehouses. I've been profiling a few of the larger test schemas, and the composer is spending more time planning queries than generating them. I'll post the numbers in the channel once I've tidied them up.

**Marek Reddy:** On the web app side, the new results table is in review. Keyboard navigation works, and the column resizing is done. I still need to fix the sticky header on Safari, but that's a small job. Otherwise I'm on track to finish the review this week.

**Mei Morgan:** I'll add that the reliability backlog is down to a manageable size. We've closed most of the intermittent timeout bugs from last month. Support is quiet too: we have 0 support tickets open at the moment, which is the first time that's happened since the summer.

**Leela Adeyemi:** That's good to hear. Right, the main item today is the SQL explanation panel. The idea is that after Lumen Query returns an answer, users can open a panel that shows the SQL it ran, with each clause explained in plain language. Lars, you've done the early mock-ups. Can you talk us through them?

**Lars Wang:** Yes. The panel sits beside the answer and highlights which part of the SQL produced which part of the result. In testing, people who aren't analysts said it helped them trust the numbers. Analysts were less enthusiastic. They already read the SQL, and they felt the explanations were too basic for them.

**Leela Adeyemi:** So there's a split in who it serves. Do we have demand from customers for it?

**Leela Adeyemi:** I'll be honest, the requests are mixed. Several accounts have asked for something like this, but mostly as a general wish for transparency, not as a blocker. Nobody has said they'd leave without it.

**Oliver Costa:** From an engineering point of view, it isn't small. The explanations need to be generated reliably for every query shape we support, and the highlighting depends on the composer exposing its internal mapping, which it doesn't do today. That's a change to the composer, and Vikram is already stretched on latency.

**Vikram Bose:** I'd rather not add that to the composer right now. If we start mapping clauses to output columns, we're going to be debugging that mapping for a long time. The reliability work comes first, in my view.

**Mei Morgan:** I agree. The timeout bugs were costly for us last month, and I'd hate to add a new surface area while we're still stabilising the current one.

**Marek Reddy:** Could we do a smaller version? Just a plain-English summary under the SQL, without the highlighting?

**Lars Wang:** We could, but I'd want to test that version too. A summary that's wrong is worse than no summary at all.

**Oliver Costa:** Agreed. We don't have the capacity to test it properly this quarter.

**Leela Adeyemi:** Okay. Weighing it up, the reliability work is more important right now, and the customer demand isn't urgent enough to push it ahead. I'm going to record this as a decision.

Decision: an SQL explanation panel is postponed; the team will revisit it at the next quarterly planning.

**Leela Adeyemi:** I still want us to understand the cost properly before planning resumes. Leela will own that.

Action: Leela Adeyemi to estimate the engineering effort for an SQL explanation panel by 6 October 2025.

**Leela Adeyemi:** Thanks, everyone. Oliver, please share the composer latency numbers with the group when Vikram posts them. We'll pick this up again in the next sync.
