---
id: MTG-0014
title: "Beacon Insights product sync"
date: 2025-10-20
type: "product_sync"
product: "Beacon Insights"
attendees:
  - "Grace Tran (Product Manager, Beacon Insights)"
  - "Meera Hughes (Engineering Manager, Beacon Insights)"
  - "Luca Clarke (Senior Software Engineer, Beacon Insights)"
  - "Amelia Alvarez (Software Engineer, Beacon Insights)"
  - "Giulia Santos (Software Engineer, Beacon Insights)"
  - "Zainab Thompson (Product Designer, Beacon Insights)"
---
# Beacon Insights product sync

Date: 2025-10-20

**Grace Tran:** Morning, everyone. Let's start with status. Meera, how is the scheduler work going?

**Meera Hughes:** Good progress. The retry logic for failed scheduled reports is merged, and we're now testing timezone handling against the London and Singapore customer configurations. I expect it to be ready for internal dogfooding by the end of the week.

**Luca Clarke:** On the tile engine, I've finished the refactor that separates data fetching from rendering. Tiles now load independently, so one slow query no longer blocks the whole dashboard. There's a memory issue with very large pivot tiles that I'm still chasing, but it's contained.

**Amelia Alvarez:** Support-wise, we have two tickets open. One is a customer whose metric alert fired twice for the same threshold breach. The other is someone asking how to export a dashboard as a PDF with the filters preserved. I've replied to both and I'm waiting on logs for the alert one.

**Giulia Santos:** I can take a look at the duplicate alert logs once Amelia forwards them. I suspect the deduplication window is resetting when the scheduler restarts, but I'd rather confirm that than guess.

**Grace Tran:** Thanks. Right, the main item today is custom colour themes. We've had a steady stream of requests for this, mostly from larger customers who want dashboards to match their internal brand guidelines. Zainab, where are you with the designs?

**Zainab Thompson:** I've got a draft set of theme controls: primary, accent, background and text colours, with a contrast checker so people don't accidentally produce unreadable dashboards. I've tested it against the existing tile types and most of them work without changes. The pivot tiles need a small adjustment to their header shading.

**Luca Clarke:** From an engineering point of view, it's manageable. The theme values would live in the dashboard configuration, and the renderer already reads style tokens, so the change is mostly plumbing. My concern is the time it takes away from reliability work.

**Meera Hughes:** That's the trade-off I want to be explicit about. We still have the duplicate alert issue and the pivot memory problem. If we take on themes now, those either slip or get less attention. I'd want a clear commitment that the reliability items stay on the plan.

**Giulia Santos:** The alert duplication is affecting real customers, so I'd be uneasy about deprioritising it. But I also don't think it needs a whole sprint. If Amelia gets me the logs this week, I can probably scope the fix quickly.

**Amelia Alvarez:** Customers have asked about themes in almost every renewal conversation I've been part of this quarter. It's one of the more common reasons people mention when they say the product doesn't feel like theirs. So I think the demand is real.

**Grace Tran:** Agreed that demand is strong. My view is that themes are a bounded piece of work with a clear user benefit, and Zainab's design is nearly ready. If we keep the reliability items on the sprint alongside it, I'm comfortable going ahead.

**Meera Hughes:** Fine, as long as the duplicate alert fix and the pivot memory work are sequenced first in the sprint. Themes go in after them.

**Grace Tran:** Agreed. Let me record it properly.

Decision: custom colour themes ships in Beacon Insights 6.1.

Action: Grace Tran to confirm design sign-off for custom colour themes by 29 October 2025.

**Zainab Thompson:** I'll have the final contrast rules and the pivot header adjustment written up so you can review them, Grace.

**Grace Tran:** Perfect. Thanks, all. Same time next week.
