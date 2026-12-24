---
id: DOC-0025
title: "Lumen Query 3.1 release notes"
date: 2025-10-14
type: "release_notes"
product: "Lumen Query"
version: "3.1"
author: "Leela Adeyemi"
---
# Lumen Query 3.1 release notes

Released on 14 October 2025.

## Introduction

Lumen Query 3.1 is a maintenance release with one new connector, two changed defaults and two fixes. The defaults affect how long queries may run and how many rows a result can return, so check them if your team relies on the previous limits. Leela Adeyemi and Oliver Costa coordinated the release.

## New features

### Parquet files

Lumen Query can now connect to Parquet files as a data source. Business users can ask plain-language questions of Parquet data in the same way as warehouse tables, and each answer still shows the SQL that was run.

## Changes

### Default query timeout

The **Default query timeout** has changed from 60 seconds to 120 seconds. Queries that previously stopped at 60 seconds now have twice as long to finish before they time out. Administrators who want the earlier behaviour can set the timeout again in workspace settings.

### Maximum result rows

The **Maximum result rows** limit has changed from 50,000 rows to 250,000 rows. Larger answers can now be returned in a single result. Exports and dashboards that load very large results may take longer to render, so allow for this when planning scheduled reports.

## Fixes

### Keep filters across follow-up questions

Filters applied in one question were sometimes dropped when the user asked a follow-up question. Filters now carry over to follow-up questions in the same conversation, so the answer matches the scope the user set earlier.

- Reference: lumen-query#13
- Ticket: TKT-0047

### Render timestamps in the workspace time zone

Timestamps in answers were sometimes shown in UTC rather than the workspace time zone. They now render in the time zone configured for the workspace, which keeps results consistent with what users see elsewhere in their reports.

- Reference: lumen-query#15
- Ticket: TKT-0052

## Upgrading

No action is required to upgrade. Review the two changed defaults above before the release reaches your workspaces, and contact your Kestrelmark account team if you have questions about the new limits.
