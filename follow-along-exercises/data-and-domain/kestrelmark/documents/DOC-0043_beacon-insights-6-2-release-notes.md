---
id: DOC-0043
title: "Beacon Insights 6.2 release notes"
date: 2026-08-05
type: "release_notes"
product: "Beacon Insights"
version: "6.2"
author: "Grace Tran"
---
# Beacon Insights 6.2 release notes

Released on 5 August 2026, Beacon Insights 6.2 adds anomaly alerts and a mobile layout for dashboards. It also changes two limits on alerts and dashboards, and fixes three issues with alerts and image exports. This document covers what has changed and what you may need to check after upgrading.

## New features

- **Anomaly alerts.** You can now set up anomaly alerts on a metric. Instead of firing at a fixed threshold, an anomaly alert fires when a metric moves outside its usual range, so you can catch unexpected changes without tuning a threshold for every series.
- **A mobile layout.** Dashboards now have a mobile layout that rearranges tiles into a single column on smaller screens. Dashboard owners do not need to make any changes to use it. The desktop layout is unchanged.

## Changes

- **Minimum alert interval.** The Minimum alert interval has been reduced from 30 minutes to 5 minutes. Alerts can now be evaluated as often as every 5 minutes. Check any alert that depends on a 30-minute minimum, because it may now fire more often.
- **Maximum tiles per dashboard.** The Maximum tiles per dashboard has increased from 60 tiles to 80 tiles. Dashboards that were close to the old limit can now add more tiles without splitting into separate dashboards.

## Fixes

- **Deduplicate alerts by field.** Alerts that repeated for the same field are now combined, so each field produces one notification per evaluation rather than several. (beacon-insights#48, ticket TKT-0121)
- **Remove deactivated users from alert lists.** Users whose accounts have been deactivated no longer appear in alert recipient lists. Alerts will no longer be addressed to them. (beacon-insights#54, ticket TKT-0148)
- **Use the light theme for image exports.** Image exports now use the light theme regardless of the theme set in the viewer's session, so exported images look the same for every user. (beacon-insights#49, ticket TKT-0123)

## Upgrade notes

No action is required to upgrade. Review any alert schedules that relied on the old 30-minute minimum, and check dashboards that were built close to the previous 60-tile limit.

If you have questions about this release, contact Grace Tran or Meera Hughes.
