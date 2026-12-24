---
id: DOC-0004
title: "Beacon Insights 5.2 administration guide"
date: 2025-02-03
type: "admin_guide"
product: "Beacon Insights"
version: "5.2"
author: "Meera Hughes"
status: "superseded"
---
# Beacon Insights 5.2 administration guide

**Release date:** 3 February 2025
**Document owner:** Meera Hughes

## About this guide

Beacon Insights 5.2 builds dashboards, scheduled reports and metric alerts on top of company data. This guide covers installation, the configuration defaults administrators should know about, supported connectors, roles and permissions, and common troubleshooting steps. It is written for administrators who manage Beacon Insights on behalf of their business units.

Before you begin, confirm that you are installing or upgrading to Beacon Insights 5.2, which was released on 3 February 2025.

## Configuration defaults

The table below lists the settings that govern alerts, dashboards and report retention in this release.

| Setting | Value |
|---|---|
| Minimum alert interval | 5 minutes |
| Maximum tiles per dashboard | 80 tiles |
| Report archive retention | 90 days |

Alerts cannot be scheduled to evaluate more often than every 5 minutes. Dashboards cannot exceed 80 tiles. Archived scheduled reports are kept for 90 days and are then removed automatically.

## Supported connectors

Beacon Insights 5.2 reads from the following sources:

- **Parquet files**, stored in the storage locations that your team has already made available to the platform
- **DuckDB**
- **Apache Iceberg**

If your data sits in a source not listed here, raise it with your Kestrelmark account team before planning a rollout.

## Authentication

Single sign-on: not supported. Users sign in with the Beacon Insights account credentials that administrators create for them. Plan user provisioning accordingly, and review accounts whenever someone changes team or leaves the business.

## Installation

1. Check that the host meets the requirements in the Kestrelmark release notes for 5.2.
2. Obtain the 5.2 installation package from your licence contact and verify it against the checksum supplied with it.
3. Stop any running Beacon Insights services on the host.
4. Run the installer with an account that has permission to write to the application directory.
5. Start the services and open the administration console.
6. Enter your connector details, then run the connection test for each source.
7. Confirm the configuration defaults in the table above are in place before inviting users.

If you are upgrading from an earlier release, take a backup of the configuration and the report archive first. Keep the backup until you have confirmed that existing dashboards and scheduled reports run correctly on 5.2.

## Roles and permissions

Beacon Insights separates what people can see from what they can change. There are three broad roles:

- **Administrators** manage users, connectors and configuration defaults. They can see every dashboard and report.
- **Editors** create and change dashboards, scheduled reports and metric alerts within the spaces they have been given.
- **Viewers** open dashboards and reports shared with them, and cannot change them.

Grant permissions at the space level wherever possible. Granting access to individual dashboards quickly becomes hard to audit. Review space membership each quarter.

## Troubleshooting

**A scheduled alert does not fire as expected.** Check that its interval is at least 5 minutes, because shorter intervals are not accepted. Then check the connector test for the source the alert reads from.

**A dashboard will not save.** The most likely cause is that it has more than 80 tiles. Move some tiles to a second dashboard and try again.

**A report is missing from the archive.** Reports are kept for 90 days. Anything older than that has been removed under the retention setting. Ask the report owner whether a fresh run is needed.

**A connector fails its connection test.** Confirm that the source is reachable from the host, that the credentials are current, and that the source is one of the supported connectors listed above. For Parquet files, check that the storage location is readable by the service account.

**A user cannot sign in.** Confirm the account exists and is active. Remember that single sign-on is not supported, so the user must sign in with a Beacon Insights account.

If a problem persists, collect the relevant error messages and the steps that led to them, and contact Kestrelmark support.
