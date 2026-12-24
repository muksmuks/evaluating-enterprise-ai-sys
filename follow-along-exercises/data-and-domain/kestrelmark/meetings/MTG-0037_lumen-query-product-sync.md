---
id: MTG-0037
title: "Lumen Query product sync"
date: 2026-10-05
type: "product_sync"
product: "Lumen Query"
attendees:
  - "Leela Adeyemi (Product Manager, Lumen Query)"
  - "Oliver Costa (Engineering Manager, Lumen Query)"
  - "Vikram Bose (Staff Engineer, Lumen Query)"
  - "Kabir Evans (Software Engineer, Lumen Query)"
  - "Aiko Yilmaz (Senior Software Engineer, Lumen Query)"
  - "Lars Wang (Product Designer, Lumen Query)"
---
# Lumen Query product sync

Date: 5 October 2026

**Leela Adeyemi:** Morning, everyone. Quick round of status first, then we'll get into semantic layer support. Oliver, do you want to start?

**Oliver Costa:** Sure. The answer composer work is moving well. Vikram and Aiko have the first pass of the composer returning the generated SQL alongside the plain-language answer, and it's now stable on the internal test warehouse. We still need to handle long result sets better, but that's scheduled for next sprint.

**Vikram Bose:** The dialect layer is the bigger piece. We've got the translation rules in place for the two warehouses we support most, and the edge cases are mostly around date arithmetic and window functions. I'd like another week on those before we call it done.

**Aiko Yilmaz:** On the composer side, one thing I want to flag is that the SQL it shows users sometimes includes redundant subqueries. It's correct, but it's harder to read than it should be. I've got a change in review that tidies that up.

**Kabir Evans:** I've been looking at the support queue this week. We have zero support tickets open for Lumen Query at the moment, which is the first time I can remember that happening. Mostly I've been helping with the test harness for the dialect layer, so nothing blocking there.

**Leela Adeyemi:** That's good news on the tickets. Right, semantic layer support. Lars, I know you've been sketching the admin experience for defining business terms once and having Lumen Query reuse them. Where are you with that?

**Lars Wang:** I've got a rough flow for mapping a business term to a table and column, and for letting admins mark which terms are approved. The open question is how people see when a term is out of date. I don't want it to be buried in a settings page.

**Leela Adeyemi:** Understood. Let's be clear about why we're discussing it now. Three customers have asked for it in the last quarter, and the sales team says it's coming up in most renewal conversations. At the same time, we've got reliability work on the backlog, including the timeouts we saw on large joins last month. I don't want to starve that to build a feature nobody has tried.

**Vikram Bose:** I'd push back a little on the framing that reliability and semantic layer are competing. A lot of the reliability fixes touch the same query planning code the semantic layer would need. If we do the planning work first, the semantic layer becomes much less risky to build.

**Oliver Costa:** I agree with Vikram on sequencing, but I'm less sure about the timing. If we wait until reliability is fully finished, we'll be talking about this again in six months. My view is that we can run both if we keep the semantic layer scope small and get real customer feedback early.

**Aiko Yilmaz:** From the engineering side, a small scope is the only version I'd want to commit to. Full general availability on day one would mean supporting every edge case we haven't seen yet, and I don't think we know enough about how customers will use it.

**Lars Wang:** That lines up with what I'm hearing. Customers who've asked for this want to try it on a few real term sets before they trust it broadly. A closed group would give us that without committing us to a public launch.

**Kabir Evans:** One risk: if the beta customers hit reliability problems, they'll blame the semantic layer even when the cause is in the planner. We'd want good logging on that path before we start.

**Leela Adeyemi:** Fair point, and noted. Let me summarise where I think we've landed, and tell me if I've got it wrong.

**Oliver Costa:** Go ahead.

**Leela Adeyemi:** We keep reliability work running alongside, we don't pause it. Semantic layer support moves forward with a narrow scope. We'll run a closed beta, not a general release, and we'll only go to general availability after the beta has given us solid feedback.

**Vikram Bose:** That works for me.

**Decision:** semantic layer support goes to a closed beta with 10 customers before general availability.

**Leela Adeyemi:** Good. Oliver, can you take the next step on the design side?

**Oliver Costa:** Yes. I'll pull the design and engineering leads together and get the scope written down properly.

**Action:** Oliver Costa to confirm design sign-off for semantic layer support by 26 October 2026.

**Leela Adeyemi:** Thanks, everyone. Lars, please share the term-mapping flow in the channel before Friday so Oliver has something concrete to review. We'll pick this up again next week.
