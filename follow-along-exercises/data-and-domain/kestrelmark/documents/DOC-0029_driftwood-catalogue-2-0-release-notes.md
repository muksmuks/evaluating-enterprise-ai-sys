---
id: DOC-0029
title: "Driftwood Catalogue 2.0 release notes"
date: 2025-11-19
type: "release_notes"
product: "Driftwood Catalogue"
version: "2.0"
author: "Lucas Sato"
---
# Driftwood Catalogue 2.0 release notes

Driftwood Catalogue 2.0 was released on 19 November 2025. This release adds a new connector and introduces data contracts, raises the lineage depth limit, and fixes six issues found since the previous release. Upgrading is recommended for all teams that use lineage views, glossary imports or Iceberg tables.

## New features

- **PostgreSQL connector.** Catalogue teams can now connect a PostgreSQL database as a source. Datasets, schemas and their owners are picked up during metadata sync, and lineage is recorded alongside them.
- **Data contracts.** Owners can now define data contracts for a dataset, setting out the columns and expectations that consumers can rely on. Contract details appear on the dataset page, so people requesting access can see what they are agreeing to.

## Changes

- **Maximum lineage depth.** The limit has increased from 8 levels to 10 levels. Lineage graphs that were previously truncated at eight levels now show the full chain up to the new limit. Very deep graphs may take longer to load the first time they are opened.

## Fixes

- Track history for replaced views (driftwood-catalogue#16, ticket TKT-0061). Replacing a view now keeps the earlier definition in its history, so previous versions can be compared.
- Notify owners when a dataset is deprecated (driftwood-catalogue#21, ticket TKT-0077). Owners now receive a notification when a dataset they own is marked as deprecated.
- Page through large schemas during metadata sync (driftwood-catalogue#20, ticket TKT-0076). Metadata sync now reads large schemas in pages, so syncs no longer fail on schemas with many tables.
- Strip byte-order marks in glossary imports (driftwood-catalogue#22, ticket TKT-0078). Glossary files saved with a byte-order mark now import correctly, and the first term is no longer corrupted.
- Read snapshot times for Iceberg tables (driftwood-catalogue#18, ticket TKT-0069). The catalogue now reads snapshot times for Apache Iceberg tables, so their freshness is shown correctly.
- Export column-level edges in lineage JSON (driftwood-catalogue#14, ticket TKT-0058). The lineage JSON export now includes column-level edges, not only table-level ones.

## Questions

For questions about this release, contact Emre Rahman or Lucas Sato.
