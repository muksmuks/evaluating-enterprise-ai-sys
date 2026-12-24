---
id: MTG-0004
title: "Incident review: Guard percentage change against empty periods"
date: 2025-03-10
type: "incident_review"
product: "Beacon Insights"
attendees:
  - "Meera Hughes (Engineering Manager, Beacon Insights)"
  - "Luca Clarke (Senior Software Engineer, Beacon Insights)"
  - "Omar Larsen (Support Engineer, Support)"
  - "Diego Deshpande (Head of Support, Support)"
---
# Incident review: Guard percentage change against empty periods

2025-03-10

**Meera Hughes:** Thanks all for joining. This is a blameless review of the S1 issue in Beacon Insights 5.2, where the percentage-change tile showed an error whenever the previous period had no data. It came in through TKT-0007. Omar, could you start with how it was reported?

**Omar Larsen:** Yes. The first report came from a customer who was looking at a weekly metric for a newly launched region. The tile showed an error rather than a value, and they assumed the whole dashboard was broken. Over the following days we saw more tickets with the same symptom, and in total 14 customers were affected before we had a workaround in place.

**Diego Deshpande:** From the support side, the difficulty was that the error text didn't point anywhere useful. Customers couldn't tell whether they had a configuration problem or a product bug, so many of them waited a long time before raising it. I'd like us to look at that too, but I don't want it to crowd out the technical cause.

**Luca Clarke:** Agreed. On the technical side, the percentage-change calculation divides the current period by the previous period. When the previous period has no rows, the denominator is null or zero, and the tile fails when it tries to render the result. Put simply, there was no guard for an empty comparison period. The calculation assumed there would always be something to compare against.

**Meera Hughes:** So the root cause is the missing check, not anything in the data pipeline itself?

**Luca Clarke:** That's right. The data was correct. The metric definitions were correct. We just never handled the case where the comparison window was empty. It passed our tests because the test fixtures always had a prior period.

**Meera Hughes:** Good. What's the fix, and when does it ship?

**Luca Clarke:** The fix is beacon-insights#4. It adds an explicit guard: if the previous period is empty, the tile shows a clear message saying there is no comparison data for that period, rather than an error. It also adds test cases with empty prior windows. It's going into Beacon Insights 5.3.

**Omar Larsen:** For the affected customers, is there anything they can do before 5.3 lands?

**Luca Clarke:** They can widen the date range so the comparison window contains data, or remove the percentage-change tile from the affected dashboard temporarily. I'd rather we send that guidance proactively than wait for people to ask.

**Diego Deshpande:** I agree. Omar, can you draft that message and send it to the 14 customers, with the workaround and the expected fix version?

**Omar Larsen:** Yes, I'll have a draft to Diego today, and I'll send it once he's happy with it.

**Meera Hughes:** Let's agree the follow-up actions. I'd suggest three. First, Luca, add empty-period test cases to the shared fixtures so every comparison calculation gets exercised with an empty prior window.

**Luca Clarke:** I can do that as part of beacon-insights#4, so it's covered before 5.3.

**Meera Hughes:** Second, Diego, review the error messages across the tile types and identify any others that give customers no indication of what went wrong.

**Diego Deshpande:** Yes, I'll own that and bring the list to the next support review.

**Meera Hughes:** Third, Omar, tighten the triage notes for TKT-0007-style reports so that anyone picking up a similar ticket checks for empty comparison periods first.

**Omar Larsen:** I'll do that this week and share the updated notes with the team.

**Meera Hughes:** Thanks, everyone. I'll write up the summary and link it to TKT-0007 so the record is complete.
