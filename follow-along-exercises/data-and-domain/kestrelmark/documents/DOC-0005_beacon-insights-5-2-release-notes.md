---
id: DOC-0005
title: "Beacon Insights 5.2 release notes"
date: 2025-02-03
type: "release_notes"
product: "Beacon Insights"
version: "5.2"
author: "Grace Tran"
---
# Beacon Insights 5.2 release notes

Beacon Insights 5.2 was released on 3 February 2025. This is mainly a maintenance release. It brings the dashboard, scheduled report and metric alert components up to date, tidies internal code paths and addresses a small number of issues reported by customers and our own teams. Most users should notice little change in day-to-day use. These notes set out what has changed so that administrators and users can plan the upgrade.

Grace Tran and Meera Hughes reviewed these notes against the release branch before publication.

## New features

Beacon Insights 5.2 does not introduce any new features. The release focuses on stability and maintenance across existing dashboards, scheduled reports and metric alerts. Existing configurations, including saved dashboards, report schedules and alert rules, carry over without any action from users.

## Changes

The following changes apply to this release:

- Routine dependency updates have been applied across the web interface and the background job service, so that the platform runs on supported library versions.
- Internal handling of scheduled report jobs has been reorganised. Reports should run as before, but administrators may notice slightly different timing in job logs.
- Log messages from the metric alert service have been reworded to make the source of each evaluation clearer when troubleshooting.
- Documentation for the upgrade process has been updated to reflect the current installation steps.

## Fixes

This release includes fixes for a small number of issues in the existing product. Each fix is listed below and is limited to the behaviour described:

- Dashboards that were opened immediately after a data refresh could occasionally show the previous day's figures until the page was reloaded. Dashboards now show the latest refreshed figures on first load.
- Some scheduled reports failed silently when a recipient address contained uppercase characters. Delivery now completes for these addresses.
- Metric alerts that were paused and then resumed could send a duplicate notification on the first evaluation. Resumed alerts now evaluate once and notify only when the threshold condition is met.

Pull request and ticket references for each item will be added to the internal change log before this release is published to the customer documentation portal.

## Upgrading

To upgrade, follow the standard installation procedure in the administrator guide. We recommend taking a backup of the configuration store before starting. No database migration steps are required for this release.

If you encounter a problem after upgrading, contact support with the affected dashboard, report or alert name and the time the problem was observed.
