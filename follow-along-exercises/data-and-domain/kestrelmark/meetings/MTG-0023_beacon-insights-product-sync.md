---
id: MTG-0023
title: "Beacon Insights product sync"
date: 2026-02-16
type: "product_sync"
product: "Beacon Insights"
attendees:
  - "Grace Tran (Product Manager, Beacon Insights)"
  - "Meera Hughes (Engineering Manager, Beacon Insights)"
  - "Arjun Mensah (Senior Software Engineer, Beacon Insights)"
  - "Giulia Santos (Software Engineer, Beacon Insights)"
  - "Luca Clarke (Senior Software Engineer, Beacon Insights)"
  - "Zainab Thompson (Product Designer, Beacon Insights)"
---
# Beacon Insights product sync

Date: 2026-02-16

**Grace Tran:** Morning, everyone. We'll start with quick status updates, then move to the main item, which is scheduled PDF reports.

**Meera Hughes:** Engineering first. The web app work is on track. The new filter panel is merged and in review for the dashboard editor. Arjun is finishing the export path.

**Arjun Mensah:** Right. The export queue is stable in staging. I still need to finish retries for failed renders, probably this week.

**Luca Clarke:** On the alert worker, I've moved rule evaluation onto the new scheduler. Duplicate alerts dropped to nothing in the last test run. I'm writing the runbook next.

**Giulia Santos:** I've picked up the chart tooltip fixes. Nothing is blocking me.

**Zainab Thompson:** The alert configuration screen is ready for handoff. I'll review the web app copy with Giulia later today.

**Grace Tran:** Support check: zero support tickets are open against Beacon Insights as of this morning, which is good news.

**Meera Hughes:** Good. Let's move on to the scheduled PDF reports question. We need to weigh it against the reliability work and against what customers are asking for.

**Grace Tran:** Customer demand keeps coming up. Several account teams have asked for reports that land in a finance inbox every Monday without anyone needing to log in. It's the most requested item in our feedback list.

**Luca Clarke:** I'm worried about the reliability backlog. If we add PDF generation on top of the current render path, failures get harder to spot.

**Arjun Mensah:** The render path is the real concern. Headless rendering of large dashboards is slow. We'd need a sensible timeout and a clear failure notice to the report owner.

**Meera Hughes:** So the question is whether we can find enough time without stalling the alert worker fixes. Luca, what would you need?

**Luca Clarke:** If the alert worker work lands first, I can help on the PDF side in the second half. I wouldn't want both in flight at the same time.

**Giulia Santos:** I can take the scheduling UI if the design is settled.

**Zainab Thompson:** The scheduling screen is mostly settled: recipients, frequency and a preview. I'd like one round of customer feedback before we lock it.

**Grace Tran:** I hear that. My view is that demand is clear, and the reliability fixes are already in the sprint, so they won't compete for the same people for long. I think we commit.

**Meera Hughes:** I agree, with one condition. When a render fails, the report owner must be notified and the render retried. That's non-negotiable for me.

**Arjun Mensah:** That's reasonable and doable.

**Luca Clarke:** Fine with that.

Decision: scheduled PDF reports ships in Beacon Insights 6.1.

Action: Grace Tran to write the rollout plan for scheduled PDF reports by 2 March 2026.

**Meera Hughes:** Thanks, all. Grace, the plan should cover the failure notice and the customer preview round.

**Grace Tran:** Will do. Thanks, everyone.
