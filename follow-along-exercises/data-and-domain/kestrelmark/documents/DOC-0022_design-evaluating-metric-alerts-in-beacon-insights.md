---
id: DOC-0022
title: "Design: Evaluating metric alerts in Beacon Insights"
date: 2025-09-29
type: "design_doc"
product: "Beacon Insights"
author: "Amelia Alvarez"
status: "approved"
---
# Design: Evaluating metric alerts in Beacon Insights

**Date:** 2025-09-29
**Author:** Amelia Alvarez
**Status:** Approved
**Approved by:** Meera Hughes

## Context

Beacon Insights lets customers build dashboards, scheduled reports and metric alerts on top of their company data. An alert watches a metric, such as daily active accounts or failed payment count, and notifies the owning team when the value crosses a threshold the owner has set.

Today, alert evaluation is not clearly separated from the rest of the product. Dashboard queries and alert checks share the same service and the same query capacity. When a popular dashboard is refreshed by many users at once, the service slows down, and alert checks queue behind those dashboard queries. Customers have reported alerts that fired late or not at all during busy periods on their reporting calendar, which is the time they most need them.

This document sets out how alert evaluation should be run, compares two options, and recommends one.

## Goals

- Alerts must be evaluated on schedule even when dashboards are under heavy load.
- A missed or late alert should be visible to the owner, not silently dropped.
- Dashboard performance must not get worse as a side effect of this change.
- The design should fit the existing Lumen Query and Driftwood Catalogue integrations, with no changes to how customers define metrics.

## Options

### Option A: Evaluate alerts inside the dashboard service

In this option, the dashboard service keeps responsibility for alerts. Each alert is evaluated during the same request cycle that refreshes its related dashboard tiles, or by a scheduler inside that service.

**Advantages**

- No new components to deploy or operate.
- Reuses existing query caching, so an alert on a metric already shown on a dashboard costs little extra.
- Simpler code path and fewer moving parts for the on-call team.

**Disadvantages**

- Alert evaluation competes directly with interactive dashboard traffic. Under heavy load, alert checks wait for dashboard work.
- A failure in dashboard rendering can stop alert evaluation as well.
- Scaling the dashboard service to protect alerts means paying for dashboard capacity we do not otherwise need.

### Option B: a separate alert worker queue

In this option, alert definitions remain in the product, but evaluation moves to a dedicated worker pool. When an alert is due, the scheduler places a job on a durable queue. Alert workers pick up jobs, run the metric query against the warehouse, compare the result with the threshold, and write the outcome to the alert history. Notifications are sent from that history.

**Advantages**

- Alert evaluation has its own capacity, so dashboard traffic cannot starve it.
- Failed jobs stay on the queue and can be retried, and an alert that cannot be evaluated produces a visible "not evaluated" state.
- Workers can be scaled independently of the dashboard service.

**Disadvantages**

- A new component to deploy, monitor and run.
- Some duplicate warehouse queries when a metric is both on a dashboard and in an alert. We accept this cost, and caching can reduce it later.
- Slightly more work to keep alert definitions and worker configuration in step.

## Trade-offs

The main trade-off is operational simplicity against isolation. Option A is quicker to build, but it ties alert reliability to dashboard load, which is the problem we are trying to solve. Option B adds a component, but the component has one job, and its failures are easier to see and recover from.

The duplicate query cost in Option B is real but bounded. Alert checks run on a schedule, not on every page view, so the extra load is predictable. We judge that a predictable cost is preferable to an unpredictable delay in alerts.

## Recommendation

We recommend a separate alert worker queue rather than evaluating alerts inside the dashboard service. The deciding factor is that alerts keep running when dashboards are under heavy load. Customers rely on alerts most during peak periods, and only an isolated evaluation path can guarantee that.

The implementation will:

1. Move scheduling of alert checks to a scheduler that writes jobs to a durable queue.
2. Run alert workers as an independent pool with its own capacity settings.
3. Record every evaluation outcome, including failures, in the alert history, and show "not evaluated" states to owners.
4. Keep the existing alert definition model unchanged for customers.

## Open questions

- Whether to cache warehouse results shared between dashboards and alerts. This can follow once the queue is in production and its load is measured.
- How owners should be told about repeated evaluation failures. Amelia will propose options to the product team after the first release.

## Approval

This design is **Approved** by Meera Hughes.
