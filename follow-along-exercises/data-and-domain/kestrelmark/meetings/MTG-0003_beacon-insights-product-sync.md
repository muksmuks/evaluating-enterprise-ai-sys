---
id: MTG-0003
title: "Beacon Insights product sync"
date: 2025-02-14
type: "product_sync"
product: "Beacon Insights"
attendees:
  - "Grace Tran (Product Manager, Beacon Insights)"
  - "Meera Hughes (Engineering Manager, Beacon Insights)"
  - "Pierre Alvarez (Staff Engineer, Beacon Insights)"
  - "Luca Clarke (Senior Software Engineer, Beacon Insights)"
  - "Giulia Santos (Software Engineer, Beacon Insights)"
  - "Zainab Thompson (Product Designer, Beacon Insights)"
---
# Beacon Insights product sync

Date: 2025-02-14

**Grace Tran:** Morning, everyone. Let's start with status and then get into embedded dashboards, since that's the main item. Meera, engineering first?

**Meera Hughes:** Sure. The scheduler work is moving well. Pierre has the core job queue running in staging, and the retry logic behaves the way we wanted when a source is slow to respond. We still need to finish the cleanup of the old cron paths before we can switch anything over.

**Pierre Alvarez:** Right, and the alert worker is close. Luca fixed the threshold evaluation issue last week, so alerts now fire once per breach instead of repeating every polling cycle. I'd like another full day of testing before we call it done.

**Luca Clarke:** Yes, I've been running the alert scenarios against the sample datasets. Everything passes except one edge case around empty result sets, which I'm looking at today.

**Grace Tran:** Good. Giulia, anything from support?

**Giulia Santos:** There is one support ticket open. It's about a scheduled report that didn't send on Monday. I've checked the logs and it looks like a timezone setting on the recipient's account, not a scheduler fault. I'll confirm with the customer today.

**Grace Tran:** Thanks. Now embedded dashboards. We've had a lot of requests from customers who want to put Beacon dashboards inside their own internal portals. The question is whether we take that on now, or keep the next release for reliability work on the scheduler and alerts.

**Zainab Thompson:** From the design side, I've prototyped the embed flow. The main open question is how the access controls look to the person viewing the embedded dashboard. Right now it's clear for admins, but I'm not yet happy with the experience for a viewer who has no Beacon login.

**Pierre Alvarez:** My concern is the reliability work. If we add embedding on top of a scheduler that still has the cron issues, we're adding load to a part of the system that's already fragile. I'd prefer we finish the scheduler first.

**Luca Clarke:** I agree with Pierre on the scheduler, but I don't think the two conflict much. The embed work is mostly in the rendering and the sharing layer. The scheduler only matters for scheduled embeds, which we could leave out of the first version.

**Meera Hughes:** That's a useful split. If we limit the first version to live embedded dashboards, the backend risk is smaller. Scheduled embeds can come later once the scheduler is stable. I'd still want the viewer access model settled before we commit to a date.

**Giulia Santos:** From the support side, embedding is the request we hear most often. Several customers have said it's the reason they're evaluating us against other tools. Holding it back a full cycle would cost us goodwill with those accounts.

**Grace Tran:** That matters. So we have strong customer demand, a design question still open, and a reliability concern that doesn't block the live version. Zainab, can the viewer access model be settled within the next week?

**Zainab Thompson:** Yes, if I can get a half-day with Meera on the permissions model. I'll send a proposal by the end of the week.

**Meera Hughes:** Agreed. Let's keep the reliability work on the scheduler running in parallel, and keep scheduled embeds out of scope for now.

**Grace Tran:** Okay, I think we have enough to decide. Let me state it clearly so it's on the record.

Decision: embedded dashboards ships in Beacon Insights 5.3.

**Grace Tran:** Scheduled embeds are out of the first version. Pierre and Luca, please keep the scheduler and alert work on track alongside it.

**Meera Hughes:** Understood. I'll make sure the engineering plan reflects that split.

**Grace Tran:** Last item. Who owns the customer communication?

**Meera Hughes:** I'll take that. I'll draft the announcement with Grace's input on positioning.

Action: Meera Hughes to draft the customer announcement for embedded dashboards by 3 March 2025.

**Grace Tran:** Perfect. Thanks, everyone. Same time next week.
