---
id: DOC-0034
title: "Beacon Insights 6.1 release notes"
date: 2026-03-19
type: "release_notes"
product: "Beacon Insights"
version: "6.1"
author: "Grace Tran"
---
# Beacon Insights 6.1 release notes

## Introduction

Beacon Insights 6.1 is now available. It was released on 19 March 2026. This release adds a new connector, two new dashboard and reporting options, and changes to two existing limits. It also fixes three issues affecting dashboards, tiles and shared links.

Questions about this release can go to Grace Tran or Meera Hughes.

## New features

- **REST APIs connector.** You can now connect Beacon Insights to data held behind REST APIs, alongside your existing warehouse and database sources. Set up the connection from the data sources page in the same way as any other connector.
- **Custom colour themes.** Dashboard owners can create custom colour themes and apply them across dashboards, so that reports match internal branding or a particular presentation style.
- **Scheduled PDF reports.** Reports can now be scheduled to run at a set time and delivered as PDF files. Recipients receive the same dashboard content that they would see on screen.

## Changes

- **Minimum alert interval.** The minimum alert interval has changed from 15 minutes to 30 minutes. Alerts that were set to run every 15 minutes will check at 30-minute intervals after you upgrade, so review any alert that depends on a shorter cycle.
- **Maximum tiles per dashboard.** The maximum number of tiles per dashboard has changed from 80 tiles to 60 tiles. Dashboards already holding more than 60 tiles keep their existing content, but you will not be able to add tiles beyond the new limit. Consider splitting large dashboards into two or more linked views.

## Fixes

- **Respect the viewer's locale in embedded dashboards.** Embedded dashboards now display dates, numbers and currency in the viewer's locale, not the locale of the dashboard owner. (beacon-insights#44, TKT-0109)
- **Share connections between tiles.** Tiles on the same dashboard can now share a data connection, which reduces the number of connections opened when a dashboard loads. (beacon-insights#39, TKT-0099)
- **Set shared-link expiry in days.** The expiry setting for shared links is now entered in days, which matches how most users think about link lifetimes. (beacon-insights#38, TKT-0095)

## Upgrading

No action is needed to receive this release. Check any alerts and dashboards that are close to the new limits before you rely on them.
