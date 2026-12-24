---
id: DOC-0036
title: "Driftwood Catalogue 2.1 release notes"
date: 2026-04-15
type: "release_notes"
product: "Driftwood Catalogue"
version: "2.1"
author: "Lucas Sato"
---
# Driftwood Catalogue 2.1 release notes

Driftwood Catalogue 2.1 is now available. This release was published on 15 April 2026. It adds three capabilities, one connector and one behaviour change to how metadata is refreshed. Read the changes section before you upgrade, because the sync schedule will differ from what you may be used to.

## New features

### New connector: REST APIs

Driftwood Catalogue can now register datasets from REST APIs. Administrators configure an endpoint, and the catalogue reads its schema and records the owner, description and lineage where the API provides them. Datasets from REST APIs appear in search, glossary links and access requests in the same way as datasets from other connectors.

### Single sign-on

Organisations can now sign in to Driftwood Catalogue through their identity provider using single sign-on. Two protocols are supported: SAML 2.0 and OpenID Connect. Users who sign in this way no longer need a separate Driftwood Catalogue password. Existing local accounts continue to work as before.

### Apache Iceberg support

Driftwood Catalogue now supports Apache Iceberg support for table discovery and lineage. Iceberg tables are catalogued with their snapshot history and partition details, so data owners can see how a table has changed over time.

## Changes

### Metadata sync interval

The default **Metadata sync interval** has changed from **6 hours** to **12 hours**. Catalogues that previously refreshed every six hours will now refresh twice a day. This reduces load on source systems, particularly for large warehouses with many tables.

If your team needs fresher metadata for a specific source, you can set a shorter interval for that source in its connector settings. The new default applies only where no interval has been set explicitly.

## Fixes

No fixes are included in this release.

## Getting help

If you have questions about this release, contact Emre Rahman or Lucas Sato. Please include your deployment type and the connector involved, so that the right team can respond quickly.
