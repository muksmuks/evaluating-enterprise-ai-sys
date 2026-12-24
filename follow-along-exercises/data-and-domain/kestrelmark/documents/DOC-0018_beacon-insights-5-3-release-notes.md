---
id: DOC-0018
title: "Beacon Insights 5.3 release notes"
date: 2025-06-16
type: "release_notes"
product: "Beacon Insights"
version: "5.3"
author: "Grace Tran"
---
# Beacon Insights 5.3 release notes

Beacon Insights 5.3 is released on 16 June 2025. This release adds support for CSV files as a data source, introduces single sign-on, and lets you place embedded dashboards in other applications. It also changes the report archive retention period and fixes three issues in scheduling, percentage change calculations and heatmap colours.

Please read the changes section before upgrading, as the archive retention change affects how long existing reports remain available.

## New features

**New connector for CSV files.** You can now connect Beacon Insights to CSV files and build dashboards, scheduled reports and metric alerts on the data they contain. Column types are inferred when the file is loaded, and you can correct them in the connector settings before the first refresh.

**Single sign-on.** Organisations can now sign users in through single sign-on, using either SAML 2.0 or OpenID Connect. Existing username and password sign-in remains available. Administrators configure the identity provider in the workspace settings.

**Embedded dashboards.** You can now embed dashboards in internal portals and other web applications. Embedded dashboards respect the viewer's permissions in Beacon Insights, so a viewer sees only the data they are allowed to see wherever the dashboard appears.

## Changes

**Report archive retention.** Report archive retention changed from 90 days to 30 days. Reports older than 30 days move out of the archive from this release onwards. If you need a longer history, export the reports you want to keep before they reach that age.

## Fixes

- Store schedules in UTC with an offset (beacon-insights#11, ticket TKT-0022). Scheduled reports now keep their time zone offset when they are saved, so a schedule no longer shifts by an hour after a clock change.
- Guard percentage change against empty periods (beacon-insights#4, ticket TKT-0007). Percentage change figures now show a blank value instead of an error when the comparison period contains no data.
- Keep the heatmap colour scale fixed (beacon-insights#10, ticket TKT-0017). The heatmap colour scale no longer rescales each time the filters change, so the same value keeps the same colour across views.

Questions about this release can go to Grace Tran or Meera Hughes.
