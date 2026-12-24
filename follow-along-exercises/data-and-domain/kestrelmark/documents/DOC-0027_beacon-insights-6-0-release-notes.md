---
id: DOC-0027
title: "Beacon Insights 6.0 release notes"
date: 2025-10-27
type: "release_notes"
product: "Beacon Insights"
version: "6.0"
author: "Grace Tran"
---
# Beacon Insights 6.0 release notes

Released on 27 October 2025.

## Introduction

Beacon Insights 6.0 is now available. This release adds natural-language summaries to dashboards and reports, changes the minimum alert interval, and fixes a layout problem on the Measure page. Grace Tran and Meera Hughes compiled these notes with the engineering team. If you run scheduled reports or metric alerts, read the changes section before you update, as one change may affect existing alert configurations.

## New features

### Natural-language summaries

Beacon Insights 6.0 introduces natural-language summaries. Each dashboard and scheduled report can now include a short written summary of the figures it shows, describing the main movements and notable values in plain English. Summaries are generated from the data already on the page, so they update when the underlying figures refresh.

Summaries are shown at the top of the page or report. Viewers who prefer the charts alone can collapse the summary section.

## Changes

### Minimum alert interval

The **Minimum alert interval** has changed from 5 minutes to 15 minutes. Metric alerts can no longer be set to evaluate more often than once every 15 minutes.

Existing alerts configured with an interval shorter than 15 minutes will be evaluated at the new minimum after you upgrade. Review any alerts that relied on a shorter interval and adjust them if you need faster detection. This change reduces the load that frequent evaluations place on your data warehouse.

## Fixes

### Measure page layout

- **Measure page width after fonts load.** Previously, the Measure page could calculate its width before the web fonts had finished loading, leaving some columns clipped or misaligned. The page now measures its width once the fonts have loaded, so layouts render correctly on first view.

Reference: beacon-insights#25, ticket TKT-0064.

## Upgrade notes

Upgrading to Beacon Insights 6.0 requires no manual data migration. Before you upgrade, check your metric alerts against the new 15-minute minimum interval.

If you have questions about this release, contact Grace Tran or Meera Hughes through the usual support channel.
