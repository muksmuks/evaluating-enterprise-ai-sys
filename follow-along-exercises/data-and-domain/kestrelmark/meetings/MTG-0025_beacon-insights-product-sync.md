---
id: MTG-0025
title: "Beacon Insights product sync"
date: 2026-04-08
type: "product_sync"
product: "Beacon Insights"
attendees:
  - "Grace Tran (Product Manager, Beacon Insights)"
  - "Meera Hughes (Engineering Manager, Beacon Insights)"
  - "Pierre Alvarez (Staff Engineer, Beacon Insights)"
  - "Luca Clarke (Senior Software Engineer, Beacon Insights)"
  - "Amelia Alvarez (Software Engineer, Beacon Insights)"
  - "Zainab Thompson (Product Designer, Beacon Insights)"
---
# Beacon Insights product sync

2026-04-08

**Grace Tran:** Morning all. Quick round of status first, then we'll get into anomaly alerts. Meera, engineering first?

**Meera Hughes:** Sure. The web app work is moving. Pierre has the new dashboard layout behind a flag, and Luca is finishing the sharing work so people can share a dashboard link with a named group. There are still some permissions edge cases to close.

**Pierre Alvarez:** The sharing model is mostly done. I'd like another day on cache invalidation before I call it ready for review. Nothing blocking.

**Luca Clarke:** Sharing is in review on my side. I've got test coverage for group links. The remaining gap is expired links, and I'm writing those tests now.

**Amelia Alvarez:** I'm on the scheduled report email fixes. Two support tickets are open against that area, both about timezone offsets on the weekly send. I've reproduced one and I'm checking the other today.

**Zainab Thompson:** The sharing dialogue design is signed off. I'll pick up the empty states for the alerts screens next, so nobody is waiting on design.

**Grace Tran:** Good. So that's two open support tickets, both on scheduled reports, and nothing else urgent from support. Now, anomaly alerts. We have a lot of requests for it, mostly from finance teams who want to know when a metric moves outside its normal range without building a threshold by hand.

**Meera Hughes:** Demand is real, but I want to be honest about the cost. Our reliability backlog is long. The alert evaluation job still misses runs when the warehouse is slow, and that's the thing that makes customers distrust alerts generally. If we add anomaly detection on top of a flaky evaluator, we'll get more noise, not more value.

**Pierre Alvarez:** I agree. The detection itself isn't the hard part. Getting a baseline that doesn't drift is, and the job has to run reliably first. I'd fix the missed-run problem in the same release, otherwise anomaly alerts will look broken on day one.

**Luca Clarke:** Can we do both? The reliability fix is mostly retry logic and a lock on the scheduler. That's a few days, not weeks.

**Meera Hughes:** A few days is what I'd want to hear. If that holds, I'm comfortable.

**Zainab Thompson:** From the design side, the risk is the explanation. If an alert fires and the user can't see why the value looked unusual, they'll switch it off. I need time to design that view, but it's a contained piece of work.

**Amelia Alvarez:** I can take the baseline calculation tests if that helps, so Pierre isn't carrying all of it.

**Grace Tran:** Thanks, that's useful. Weighing it up: customer demand is strong, the reliability fix is small and needed anyway, and the design work is contained. I think we commit.

Decision: anomaly alerts ships in Beacon Insights 6.2.

**Meera Hughes:** Agreed. The reliability fix goes first in the sprint.

**Grace Tran:** Then the next step is mine.

Action: Grace Tran to write the rollout plan for anomaly alerts by 24 April 2026.

**Grace Tran:** That covers it. Thanks, everyone.
