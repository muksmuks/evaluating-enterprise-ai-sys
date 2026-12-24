---
id: DOC-0045
title: "Driftwood Catalogue 2.2 release notes"
date: 2026-08-17
type: "release_notes"
product: "Driftwood Catalogue"
version: "2.2"
author: "Lucas Sato"
---
# Driftwood Catalogue 2.2 release notes

Released on 17 August 2026.

## Introduction

Driftwood Catalogue 2.2 extends audit log retention, adds a way to see which datasets are used most, and fixes three issues in column search, personal-data tagging and access approvals. This release is recommended for all customers running 2.1. Questions about these notes can go to Emre Rahman or Lucas Sato in the product team.

## New features

### Dataset popularity ranking

Catalogue search and browse views now include a dataset popularity ranking. Datasets are ordered by how often they are viewed, searched for and used in Lumen Query answers, so users can find the tables that most of their colleagues rely on. Owners can see the ranking for their own datasets on the dataset overview page.

## Changes

### Audit log retention

Audit log retention has increased from 180 days to 365 days. Existing audit entries are kept for the new period, and entries that were already past 180 days old are retained under the new setting. Teams that export audit logs to their own storage should check that their export schedules still match their compliance requirements.

## Fixes

### Index underscores in column names

Column names containing underscores were not matching correctly in catalogue search, so users searching for `customer_id` could miss the column. Underscores are now indexed as word characters, and searches for column names with underscores return the expected results. Reference: driftwood-catalogue#47 (ticket TKT-0149).

### Key personal-data tags on column ids

Personal-data tags applied to column identifiers were not being shown as key tags in the column detail view, which made it harder for data stewards to review sensitive fields. Key personal-data tags on column ids now display correctly and appear in exported glossary reports. Reference: driftwood-catalogue#45 (ticket TKT-0144).

### Refresh approvers when ownership changes

When a dataset changed owner, access requests continued to route to the previous owner until the catalogue was restarted. Approvers are now refreshed as soon as ownership changes, so new access requests go to the current owner. Reference: driftwood-catalogue#42 (ticket TKT-0138).

## Upgrade notes

No manual steps are required for most installations. After upgrading, administrators should review their audit log storage capacity, since the longer retention period will increase the space used. If you have questions about any item in these notes, contact Emre Rahman or Lucas Sato.
