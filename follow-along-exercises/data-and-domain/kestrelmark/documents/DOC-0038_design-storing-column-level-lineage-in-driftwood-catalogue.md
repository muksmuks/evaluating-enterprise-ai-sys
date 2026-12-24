---
id: DOC-0038
title: "Design: Storing column-level lineage in Driftwood Catalogue"
date: 2026-07-02
type: "design_doc"
product: "Driftwood Catalogue"
author: "Freya Costa"
status: "approved"
---
# Design: Storing column-level lineage in Driftwood Catalogue

**Author:** Freya Costa
**Date:** 2026-07-02
**Status:** Approved
**Approved by:** Emre Rahman

## 1. Context

Driftwood Catalogue tracks datasets, owners, glossary terms and access requests. It already records table-level lineage, which shows that one dataset was built from another. Users now want to see which source columns feed a given output column, for example when they need to know where a metric's inputs come from or what would be affected by renaming a field.

Column-level lineage is more granular than the table-level graph we store today. A single transformation can map many source columns to many target columns, and the number of edges grows quickly across a warehouse. We need a storage design that handles this volume and supports the queries users run in the catalogue UI and in Lumen Query's explanations of answers.

## 2. Goals

- Store column-level lineage edges produced by the ingestion pipeline and by manual annotation.
- Answer upstream and downstream questions for a column quickly enough for interactive use in the catalogue.
- Keep lineage consistent with dataset ownership and access rules, so a user can only see lineage for datasets they are permitted to view.
- Avoid adding a new operational dependency that the team must learn, deploy and monitor.

## 3. Options

### Option A: a dedicated graph database

A graph database would store columns as nodes and lineage as edges, and it would make multi-hop traversal a native operation. Queries such as "all columns upstream of this one, at any depth" would be expressed directly in the database's query language.

The cost is operational. We do not run a graph database today. We would need to choose a product, provision it in each environment, set up backups and access control, write a sync process to keep it aligned with the catalogue's metadata store, and train the team on its query language. Access rules would also need to be enforced in two places, which increases the risk that the two stores disagree.

### Option B: edge tables in PostgreSQL

We would store column nodes in a `catalogue_columns` table and lineage edges in a `column_lineage_edges` table, with foreign keys to the columns and to the transformation that produced each edge. Upstream and downstream queries would use recursive common table expressions. Indexes on the source and target column identifiers would keep single-hop lookups fast.

The cost is that deep traversals are more verbose and, beyond a certain depth, slower than a native graph store would be. Recursive queries also need a depth limit to guard against cycles, and we would need to handle that explicitly.

## 4. Trade-offs

| Concern | Graph database | Edge tables in PostgreSQL |
|---|---|---|
| New infrastructure | Yes | No |
| Operational knowledge needed | New | Existing |
| Access control | Enforced in two stores | Enforced in one store |
| Multi-hop query expression | Native | Recursive CTEs |
| Consistency with catalogue metadata | Requires sync | Transactional |
| Performance at typical depth | Strong | Adequate with indexes |

The main question is depth. Graph databases are most valuable when traversals go many levels deep. Our usage data from table-level lineage shows that people almost never follow chains longer than a few steps, and the column-level questions we have heard from users are of the same kind: where does this field come from, and what depends on it. If that pattern holds, the advantage of a native graph store is small compared with the cost of running a new system.

## 5. Recommendation

We recommend edge tables in PostgreSQL rather than a dedicated graph database. The reasons are:

- the team already runs PostgreSQL and lineage queries rarely go beyond three hops;
- lineage and catalogue metadata can be written in the same transaction, which removes a sync process;
- access rules stay in one place;
- we avoid operating and learning a second data store.

To keep recursive queries bounded, each lineage query will take a maximum depth parameter, defaulting to the three-hop case that covers most requests. We will add an index on each edge table's source and target column identifiers, and we will test the query plans against a copy of production-scale lineage before release.

If later requirements show regular traversals beyond the depth we have planned for, we can revisit the decision. The edge table schema is simple enough to export to a graph store without changing the catalogue's public interface.

## 6. Open questions

None outstanding at approval. Implementation details for the ingestion pipeline's column mapping will be covered in a separate design note.
