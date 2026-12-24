---
id: MTG-0027
title: "Incident review: Use the light theme for image exports"
date: 2026-04-13
type: "incident_review"
product: "Beacon Insights"
attendees:
  - "Meera Hughes (Engineering Manager, Beacon Insights)"
  - "Luca Clarke (Senior Software Engineer, Beacon Insights)"
  - "Sneha Liu (Support Engineer, Support)"
  - "Diego Deshpande (Head of Support, Support)"
---
# Incident review: Use the light theme for image exports

2026-04-13

**Meera Hughes:** Thanks everyone for joining. This is a blameless review of the S1 issue in Beacon Insights 6.1, where dark mode made axis labels unreadable in exported images. It was reported in TKT-0123. Sneha, could you start with how it came in?

**Sneha Liu:** Yes. The first report came through a customer who was sending charts to an external board pack. They said the axis labels were blank in the PNG, although the dashboard looked fine on screen. Over the next two days we had further reports, and in total 5 customers were affected. Most of them had dark mode switched on at account level, so the problem hit anyone who exported while using it.

**Diego Deshpande:** From the support side, the difficulty was that the symptoms looked like a rendering bug in the customer's own viewer. Sneha's team ruled that out by checking the same file in three different applications. Once we had that, we escalated quickly. I want to acknowledge that the customers were patient but they were under real pressure, because some of them had deadlines.

**Luca Clarke:** On the engineering side, the root cause is simple to state. Exports reused the on-screen theme, so when dark mode was active the export pipeline drew light-coloured axis labels onto a white background. The label colour came from the dashboard theme, and the export path never checked it. Nobody had written a test that covered exports with a non-default theme, so the gap went unnoticed.

**Meera Hughes:** Why did it get past review and testing?

**Luca Clarke:** Honestly, the export code was written before dark mode existed, and the dark mode change touched the theme layer without anyone tracing every consumer of that layer. Our tests used the default theme for exports. That is the process gap we need to close, and it is one of the follow-up actions.

**Meera Hughes:** Agreed. Luca, can you walk us through the fix?

**Luca Clarke:** The fix is beacon-insights#49. It forces exports to use the light theme regardless of the user's on-screen setting, and it adds tests that render exports under every supported theme. It ships in Beacon Insights 6.2. I have verified it against the five affected accounts' dashboards in a staging copy, and the labels are legible in each case.

**Diego Deshpande:** Good. Sneha, what do we tell the five customers before 6.2 is out?

**Sneha Liu:** I'd suggest a direct message to each account owner today. It should say what happened, that exports now use the light theme as a workaround, and when the fix arrives. I'll draft the wording and share it with Diego before it goes out.

**Meera Hughes:** Let's agree the follow-up actions now. First, Luca, add export rendering to the test matrix for every theme before the next release branch is cut.

**Luca Clarke:** Yes, I'll own that and have it in place before 6.2 is tagged.

**Meera Hughes:** Second, Sneha, the support macro for exports should mention the light theme workaround so that agents can give it straight away.

**Sneha Liu:** I'll own that and update the macro this week.

**Meera Hughes:** Third, Diego, can you review how S1 reports get triaged when the first symptom looks like a customer-side problem? We want a clear check before dismissing a report.

**Diego Deshpande:** I'll take that. I'd like to bring a short proposal to the next support leads meeting.

**Meera Hughes:** Thanks. To summarise, TKT-0123 is closed once 6.2 ships and the five customers have been told. The fix is beacon-insights#49. The three actions are the test matrix, the macro update and the triage review. Anything else before we finish?

**Luca Clarke:** Only that the root cause is in code we own, not in the customers' tools. I'd like the write-up to say that clearly.

**Meera Hughes:** Agreed. Thanks, everyone.
