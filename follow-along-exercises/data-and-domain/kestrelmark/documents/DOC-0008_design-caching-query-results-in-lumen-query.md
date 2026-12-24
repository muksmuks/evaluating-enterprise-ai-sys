---
id: DOC-0008
title: "Design: Caching query results in Lumen Query"
date: 2025-02-10
type: "design_doc"
product: "Lumen Query"
author: "Vikram Bose"
status: "approved"
---
# Design: Caching query results in Lumen Query

**Author:** Vikram Bose
**Date:** 2025-02-10
**Status:** Approved
**Approved by:** Oliver Costa

## 1. Context

Lumen Query turns plain-language questions into SQL, runs that SQL against the customer's data warehouse, and returns the answer together with the query it ran. Many questions are repeated. Teams open the same dashboard-style questions each morning, and several analysts often ask variations of one question within minutes of each other. Each repeat currently sends the full query to the warehouse, which adds cost and latency and, on shared warehouses, competes with scheduled loads.

Beacon Insights already caches rendered dashboard tiles for a short period, but that cache sits outside Lumen Query and does not cover ad hoc questions. This document proposes a cache for query results inside Lumen Query itself.

The main constraint is access control. Driftwood Catalogue records which users can see which datasets, and the warehouse enforces row-level policies for some tables. A cached result is only safe to return to a user who would have been allowed to run the query themselves.

## 2. Goals

- Reduce repeated warehouse executions for identical or near-identical questions.
- Keep response times low for repeat questions without changing the answers users see.
- Never return a row to a user who would not have been permitted to read it from the warehouse.
- Keep the design simple enough to operate without a new stateful service.
- Make cache behaviour visible in the answer, so users can tell whether a result came from the cache and when it was computed.

Non-goals: caching partial results, caching across customers, and changing how generated SQL is produced.

## 3. Option A: Per-user result cache

Each cache entry is keyed on the authenticated user's identity, the normalised SQL text, the warehouse target, and the dataset versions the query reads. Results are stored only for that user and expire after a configurable time-to-live. A dataset version change invalidates the affected entries.

Strengths:

- A cached row can only be returned to the person who already received it from the warehouse, so no permission check is needed at read time beyond the existing identity check.
- Failure modes are easy to reason about. A bug in key construction can at worst return a user's own earlier result.
- Invalidation on dataset version change is straightforward, because the key already includes the versions.

Weaknesses:

- Two analysts running the same question each pay the warehouse cost once. Hit rates are lower than a shared cache would achieve.
- Storage grows with the number of active users rather than the number of distinct questions.

## 4. Option B: Shared cache keyed on permission set

Entries are shared across users. The key combines the normalised SQL, the warehouse target, the dataset versions, and a hash of the user's permission set, which Driftwood Catalogue and the warehouse policy definitions can compute. Users with identical permissions share entries.

Strengths:

- Hit rates would be much higher, especially for common dashboard-style questions asked by teams with the same access.
- Storage scales with distinct questions and permission combinations.

Weaknesses:

- Correctness depends entirely on the permission hash being complete and current. Any gap in how row-level policies, masking rules or group membership changes are reflected in the hash could return rows to someone who should not see them.
- Permission changes would need to invalidate entries promptly. Revoking access would not immediately take effect for entries already cached under the old set.
- Debugging a leak would be hard, because the cache entry does not record which individual user first ran the query.

## 5. Trade-offs

The shared cache offers better efficiency, but its safety depends on a permission fingerprint that must be exact across every policy the warehouse applies. The per-user cache gives up some efficiency but keeps the safety argument local and simple: the cache never widens who can see a row.

For a product whose customers hand it sensitive data, a cache that could leak rows across permission boundaries would be a serious incident regardless of how often it hit. We judge the efficiency gain of Option B not worth that risk at this stage.

## 6. Recommendation

We recommend a per-user result cache rather than a shared cache keyed on the user's permission set. It keeps cache hit rates high without leaking rows across permission boundaries, because every entry is only ever read by the user who was already entitled to it. Shared caching can be reconsidered later if permission fingerprinting is proven complete and if the warehouse offers a policy-version signal we can rely on.

## 7. Implementation outline

1. Add a result store with per-user keys, the normalised SQL hash, warehouse target and dataset versions.
2. Include the cache status and computed-at time in every answer returned to the user.
3. Hook dataset version changes from Driftwood Catalogue into invalidation.
4. Add metrics for hit rate, invalidations and warehouse executions avoided, reviewed in the first month after release.

## 8. Approval

This design is **Approved** by Oliver Costa. Questions about the design should go to Vikram Bose.
