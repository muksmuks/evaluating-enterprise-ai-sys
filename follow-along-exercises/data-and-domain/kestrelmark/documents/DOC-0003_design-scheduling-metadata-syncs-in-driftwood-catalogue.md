---
id: DOC-0003
title: "Design: Scheduling metadata syncs in Driftwood Catalogue"
date: 2025-01-27
type: "design_doc"
product: "Driftwood Catalogue"
author: "Jack Chen"
status: "draft"
---
# Design: Scheduling metadata syncs in Driftwood Catalogue

**Author:** Jack Chen
**Date:** 2025-01-27
**Status:** Draft. Not yet approved; open questions remain.
**Reviewers:** Emre Rahman

## 1. Context

Driftwood Catalogue tracks datasets, owners, lineage, glossary terms and access requests for customers' data warehouses. To keep that metadata current, it runs a sync job that reads table definitions, column types, row-level statistics and lineage edges from each connected warehouse and writes the differences into the catalogue.

Today the sync runs once a night for every connected source. This works for small and medium warehouses. For large schemas, a full read of every object takes long enough that a schema change made during the working day may not appear in the catalogue until the following morning. Lumen Query answers can then cite columns that the catalogue does not yet show, and Beacon Insights alerts can refer to datasets whose owners have changed since the last run.

Customers have raised this in several support conversations. The problem is not that the data is wrong at the end of the night. It is that people working during the day see a stale picture of schemas they are actively changing.

## 2. Goals

- Reduce the time between a schema change in a warehouse and its appearance in the catalogue, particularly for large schemas.
- Keep the cost of syncing proportional to what has changed, not to the total size of each schema.
- Preserve the existing nightly reconciliation as a safety net, so that missed events are eventually corrected.
- Avoid placing load on customer warehouses that could affect their own workloads.
- Keep the design simple enough that the on-call engineer can explain what a sync did from its logs.

Non-goals for this design: changing how lineage is inferred, and changing the access request workflow.

## 3. Options

### Option A: Fixed nightly sync (current behaviour, with tuning)

Keep the single nightly run per source and improve it. Work would include parallelising reads per schema, caching unchanged table definitions by checksum, and moving the start time earlier so the run finishes before business hours in each region.

**Advantages**

- No change to how sources are connected or authenticated.
- Easy to reason about. A run either succeeds or fails, and the window is fixed.
- Minimal new infrastructure.

**Disadvantages**

- Changes still wait up to a full day. Tuning reduces the run time but does not change when the run happens. A change made at 09:00 on a large schema may still wait until the next night.
- Checksumming still requires reading every object's metadata each night, so cost grows with schema size.
- Regional start times interact badly with the London, Austin and Singapore offices, which all have different working days.

### Option B: Incremental syncs triggered by change events

Where a warehouse supports change notifications or a change log, subscribe to them and sync only the affected objects shortly after each change. Each event carries an object identifier, so the sync job reads that table, its columns and its direct lineage edges, and writes the result. The nightly full run stays in place as a reconciliation pass that catches anything the event stream missed, such as dropped events or changes made while a source was disconnected.

**Advantages**

- Changes appear in the catalogue within minutes of being made, for sources that emit events.
- Work scales with the number of changes, not the size of the schema.
- The nightly pass becomes a verification step rather than the only source of truth.

**Disadvantages**

- Not every warehouse exposes change events in a usable form. Sources without them would stay on Option A.
- Two code paths must agree. Bugs where an event sync and a nightly sync disagree would be hard to diagnose.
- Event ordering and duplicates need careful handling. A table altered twice in quick succession must end in the correct state.
- It requires a small queue and a retry policy, which adds operational surface.

## 4. Recommendation

I recommend **incremental syncs triggered by change events** for sources that support them, with the existing nightly run kept as a reconciliation pass for all sources.

The main reason is latency. With incremental syncs triggered by change events, large schemas no longer wait a full day for updates. Users who are working on a schema see their changes reflected while they are still working on it. That is the behaviour customers have asked for, and Option A cannot deliver it by tuning alone.

The cost is complexity, and I think it is worth taking on. The nightly reconciliation keeps the design honest: if the event path drifts, the next night corrects it and the difference is logged, so we can measure how often that happens before deciding whether the event path is reliable enough to reduce the reconciliation frequency later. That decision is not part of this proposal.

Sources without change events remain on the nightly schedule. We should say this clearly in the product documentation so that customers know which of their sources are near-real-time.

## 5. Rollout

1. Build the event consumer and sync-one-object path behind a per-source setting, off by default.
2. Enable it for one internal test source with a large schema and compare its catalogue state against the nightly run for two weeks.
3. Record every disagreement between the event path and the nightly reconciliation, with the object and the cause.
4. Enable it for customer sources that opt in, starting with those that support change events.

## 6. Open questions

- **Which warehouses expose usable change events?** We have confirmed this for one platform. The others need checking before we commit to a support list.
- **How should ordering be handled when a table is altered and then dropped within the same few seconds?** Emre Rahman has suggested treating the nightly pass as authoritative for deletions, but this needs agreement.
- **What is the acceptable disagreement rate between the two paths** before we consider the event path reliable? We have no baseline yet.
- **Who owns the retry policy** for events that fail repeatedly against a source that is temporarily unavailable?
- **Do Beacon Insights alerts need to be re-evaluated** when an event sync changes a column they depend on, or is the next scheduled evaluation sufficient?

This document is a draft. It has not been approved, and the open questions above need answers before the rollout plan can be scheduled.
