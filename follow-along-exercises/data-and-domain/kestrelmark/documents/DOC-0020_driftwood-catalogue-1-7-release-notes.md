---
id: DOC-0020
title: "Driftwood Catalogue 1.7 release notes"
date: 2025-07-14
type: "release_notes"
product: "Driftwood Catalogue"
version: "1.7"
author: "Lucas Sato"
---
# Driftwood Catalogue 1.7 release notes

Driftwood Catalogue 1.7 is released on 14 July 2025. This release adds glossary approvals, lengthens audit log retention and fixes how dataset identifiers are assigned when a dataset comes in through a connector. Upgrading is straightforward, and the changes below are the only differences from 1.6.

## New features

### glossary approvals

Glossary terms can now go through an approval step before they are published. A term proposed by one user stays in a pending state until an approver reviews it, so the glossary holds only terms that the data owners have agreed to. Approvers see the proposed definition, the datasets the term is linked to and any earlier versions of the term. Terms that are already published are not affected by this change.

## Changes

### Audit log retention

Audit log retention has changed from 90 days to 180 days. Audit entries for access requests, ownership changes and glossary edits are now kept for twice as long before they are removed. Existing entries will be retained under the new period. Teams that export audit logs for their own records do not need to change their export process.

## Fixes

### Make dataset ids independent of connectors

Dataset identifiers used to include the name of the connector that first ingested the dataset. If a dataset was later ingested through a different connector, or the connector was renamed, the same dataset could appear under two identifiers, and lineage and access requests could point to the wrong record. Dataset ids are now assigned from the dataset's own location and name, so they stay the same whichever connector ingests the dataset.

This fix is tracked as driftwood-catalogue#12 and ticket TKT-0028. If you have scripts that build dataset ids from connector names, update them to read the id from the catalogue rather than constructing it.

## Upgrading

Follow the standard upgrade procedure for your deployment. No manual migration is needed for the audit log change. Datasets affected by the identifier fix are reconciled on first start, and the reconciliation writes a summary to the administration log so you can check the results.

## Questions

Send questions about this release to Emre Rahman or Lucas Sato.
