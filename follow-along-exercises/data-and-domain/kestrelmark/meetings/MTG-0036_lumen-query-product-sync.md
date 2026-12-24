---
id: MTG-0036
title: "Lumen Query product sync"
date: 2026-09-11
type: "product_sync"
product: "Lumen Query"
attendees:
  - "Leela Adeyemi (Product Manager, Lumen Query)"
  - "Oliver Costa (Engineering Manager, Lumen Query)"
  - "Vikram Bose (Staff Engineer, Lumen Query)"
  - "Mei Morgan (Senior Software Engineer, Lumen Query)"
  - "Kabir Evans (Software Engineer, Lumen Query)"
  - "Lars Wang (Product Designer, Lumen Query)"
---
# Lumen Query product sync

2026-09-11

**Leela Adeyemi:** Morning, everyone. Let's start with status. Oliver, how is the web app coming along?

**Oliver Costa:** Good progress this week. The new query history panel is working end to end in staging, and the team has moved on to the saved questions flow. We're still on track for the next internal demo. Nothing is blocking us at the moment.

**Vikram Bose:** On the result cache work, the invalidation logic is in place for the main warehouse connectors. I'm still testing the edge cases where a source table is rebuilt mid-query, but the core behaviour is solid. I'll have a clearer picture once that testing is finished.

**Mei Morgan:** I've been picking up the support side. We have 0 support tickets open right now, which is the first time in a while. The last few that came in were about export formats, and those are already fixed.

**Kabir Evans:** Nice. I've been looking at the error messages users see when a generated query fails. A few of them are vague, so I'm rewriting them to say what went wrong and what to try next.

**Leela Adeyemi:** Thanks, that's useful. Let's move on to the main item, query cost estimates. The idea is that before a user runs a question, Lumen Query shows roughly how much warehouse compute the generated SQL will use. Lars, you've been looking at how users would see that. What did you find?

**Lars Wang:** I tested a few prototypes with internal users. The main thing people want is a simple signal, something like low, medium or high, rather than a precise figure. Showing exact numbers made people anxious about every question they asked. A short explanation of why a query is expensive helps a lot, too.

**Vikram Bose:** From the engineering side, the estimates depend on the warehouse's own planner output, and that differs between connectors. We can get decent estimates for the common cases, but I wouldn't promise them for every warehouse on day one. We'd need to be honest in the UI about where the estimate comes from.

**Oliver Costa:** I'm wary of the timing. The reliability work on the query planner is still open, and if we add cost estimates on top of an unstable planner, we'll get support tickets that are really reliability problems in disguise. I'd like to finish the reliability items first.

**Mei Morgan:** I don't fully agree. Customer demand for this is strong. Three of the accounts we spoke to last month asked about it directly, and two of them said cost surprises are the main reason their finance teams limit access. Waiting another quarter has a cost too.

**Kabir Evans:** Could we do a limited release? Not everyone at once, just a group who know they're testing it.

**Leela Adeyemi:** That's where I'd like us to land. Here's my proposal. We ship query cost estimates to a small group of customers first, with clear labelling that it's a preview, and we use that to check the estimates against real warehouse bills. Oliver, would the reliability work be finished before that group starts?

**Oliver Costa:** If we keep the scope to the three most common connectors, yes. I can live with that.

**Vikram Bose:** Agreed, as long as we limit the connectors and make the estimate labels clear.

**Lars Wang:** I'm happy with that. I'll keep the low, medium and high design and add the explanation text.

**Leela Adeyemi:** Good. Let me record the outcome.

Decision: query cost estimates goes to a closed beta with 10 customers before general availability.

**Leela Adeyemi:** Next, the follow-up. I'll own the rollout plan, and I'll get it written with input from each of you.

Action: Leela Adeyemi to write the rollout plan for query cost estimates by 1 October 2026.

**Oliver Costa:** Please include the reliability dependencies in that plan so we can see what has to land first.

**Leela Adeyemi:** Will do. Anything else before we close?

**Kabir Evans:** Only that the error message rewrite will be ready for review next week.

**Leela Adeyemi:** Thanks, everyone. See you at the next sync.
