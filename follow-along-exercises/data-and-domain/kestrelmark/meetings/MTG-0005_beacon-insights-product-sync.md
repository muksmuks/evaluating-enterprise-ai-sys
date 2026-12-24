---
id: MTG-0005
title: "Beacon Insights product sync"
date: 2025-04-21
type: "product_sync"
product: "Beacon Insights"
attendees:
  - "Grace Tran (Product Manager, Beacon Insights)"
  - "Meera Hughes (Engineering Manager, Beacon Insights)"
  - "Giulia Santos (Software Engineer, Beacon Insights)"
  - "Amelia Alvarez (Software Engineer, Beacon Insights)"
  - "Arjun Mensah (Senior Software Engineer, Beacon Insights)"
  - "Zainab Thompson (Product Designer, Beacon Insights)"
---
# Beacon Insights product sync

2025-04-21

**Grace Tran:** Morning, everyone. Let's start with status. Meera, how is the embed SDK going?

**Meera Hughes:** Good progress this week. Giulia has the authentication flow working in staging, and what remains is the theme configuration and the documentation pages. We are on track for the internal beta.

**Giulia Santos:** That's right. The token refresh issue from last sprint is fixed, and I've added tests around it. I still need to tidy the error messages so customers can tell expired sessions apart from permission problems.

**Arjun Mensah:** On the tile engine, I've moved the aggregation logic onto the shared query layer. Rendering is faster on large dashboards, though I want another pass on memory use before we call it done.

**Amelia Alvarez:** I picked up the scheduled report retries. The first version is in review, and nothing is blocking there.

**Grace Tran:** Thanks. On support, we currently have 0 support tickets open for Beacon Insights, which is the best position we've been in for a while, so we can spend this meeting on product decisions.

**Grace Tran:** The main item today is alert snoozing. Several customers have asked for a way to pause a metric alert for a set period, for example during a planned maintenance window, rather than deleting it or editing the threshold. Zainab, where are we on the design?

**Zainab Thompson:** I have a draft flow. A user selects an alert, chooses a snooze duration, and a banner shows on the alert card while it's paused. The open question is whether snoozes should expire automatically or stay until someone resumes them. I'd like to test both with a handful of customers before we commit.

**Arjun Mensah:** My concern is reliability. Alerts already have gaps on the evaluation side when the warehouse is slow. Adding snooze state means another thing that can go wrong, especially if a snooze is set and nobody remembers it. I'd rather we fix the evaluation backlog first.

**Giulia Santos:** I agree on the risk, but the demand is real. A couple of accounts have raised it in the last month, and the workaround of editing thresholds means they lose history. It's not a small thing for them.

**Amelia Alvarez:** From the engineering side, snooze itself isn't large. The hard part is the audit trail, so someone can see who snoozed what and when. That touches the same tables as the reliability work.

**Meera Hughes:** So we have two pulls on the same people. Reliability fixes protect every customer today. Snoozing helps a smaller group but still has a real design question open, and it shares the data model with the evaluation work. I don't think we should start building it this sprint.

**Grace Tran:** Agreed that the design isn't settled. Zainab, can you finish the customer testing without engineering time?

**Zainab Thompson:** Yes, I can run the interviews myself next week. I'd still need engineering sign-off on the expiry behaviour before I hand anything over.

**Grace Tran:** Let's record where we've landed.

Decision: alert snoozing is postponed; the team will revisit it at the next quarterly planning.

Action: Meera Hughes to confirm design sign-off for alert snoozing by 8 May 2025.

**Grace Tran:** Meera, that covers the engineering side of the sign-off. Anything else before we close?

**Meera Hughes:** Only that the reliability backlog goes into our next planning session. Nothing else from me.

**Grace Tran:** Thanks, everyone. See you next week.
