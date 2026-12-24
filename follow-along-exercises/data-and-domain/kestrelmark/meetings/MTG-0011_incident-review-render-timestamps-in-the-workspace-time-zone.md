---
id: MTG-0011
title: "Incident review: Render timestamps in the workspace time zone"
date: 2025-08-04
type: "incident_review"
product: "Lumen Query"
attendees:
  - "Oliver Costa (Engineering Manager, Lumen Query)"
  - "Nisha Okafor (Staff Engineer, Lumen Query)"
  - "Diya Pillai (Support Engineer, Support)"
  - "Diego Deshpande (Head of Support, Support)"
---
# Incident review: Render timestamps in the workspace time zone

2025-08-04

**Oliver Costa:** Thanks for joining. This is a blameless review of the S1 in Lumen Query 3.0, where the SQL preview showed timestamps in the wrong time zone. It was first reported in TKT-0052. Nisha, can you take us through what happened?

**Nisha Okafor:** Yes. The SQL preview formats result timestamps for display. When we wrote that code, we assumed the workspace time zone would be applied, but in practice the formatting used the server's time zone. Because of that, anyone working outside the server's zone saw times that were offset from the values in their own warehouse. The root cause is that timestamps were formatted in the server's time zone, not the time zone set for each workspace.

**Diya Pillai:** From the support side, the first ticket looked like a single confused user. By the time the third one came in I had started to suspect a pattern. Once I checked the workspace settings, it was clear it affected everyone outside the server's zone.

**Diego Deshpande:** How many customers were affected in the end?

**Nisha Okafor:** 12 customers reported a problem, and we believe that is the full set, but I'd like Diya to confirm that against the ticket history before we say so externally.

**Diya Pillai:** I'll do that today. I've matched the 12 customers against the tickets and against the workspace time zones, and I'll post the list in the incident channel.

**Diego Deshpande:** Did anyone act on the wrong times? I'm more worried about reports and decisions made from them than about the display itself.

**Diya Pillai:** Two of the customers mentioned that they had copied times into a shared report. We've asked both to check their figures. We don't have evidence of any decision that was reversed, but we can't rule it out.

**Oliver Costa:** Agreed, we should be clear in the customer note about what was wrong and what they should check. Nisha, what is the fix?

**Nisha Okafor:** The fix is lumen-query#15. It formats every timestamp in the workspace time zone and falls back to UTC only when no workspace zone is set. It is in review now and will ship in Lumen Query 3.1. I'd like to hold the release until we have added a regression test covering a workspace outside the server's zone.

**Oliver Costa:** Good. Let's agree on the follow-up actions. I'd suggest three: a regression test suite for time zone handling, a check in the support triage guide for timestamp complaints, and a review of other places where we format times on the server. Nisha, would you own the tests?

**Nisha Okafor:** Yes, I'll own the regression tests and have them merged before 3.1 is cut.

**Diya Pillai:** I'll take the triage guide. I'll add a question about the workspace time zone to the first-response template, and I'll have it ready this week.

**Diego Deshpande:** And the audit of server-side formatting?

**Oliver Costa:** I'll own that. I'll list every place we format dates or times on the server and confirm each one reads the workspace setting. I'll share the list with the team by the end of next week.

**Diego Deshpande:** Good. Support will send the customer note once Diya has the confirmed list of 12 customers. Can we agree that the note will go out before the 3.1 release?

**Oliver Costa:** Yes, and we'll reference TKT-0052 in the note so customers can match it to their own reports.

**Nisha Okafor:** Agreed.

**Oliver Costa:** Thanks, everyone. I'll write up the review and circulate it. Let's close the incident once the customer note has gone out.
