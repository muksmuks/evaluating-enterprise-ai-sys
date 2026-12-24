---
id: DOC-0033
title: "Beacon Insights 6.1 administration guide"
date: 2026-03-19
type: "admin_guide"
product: "Beacon Insights"
version: "6.1"
author: "Meera Hughes"
status: "superseded"
---
# Beacon Insights 6.1 administration guide

**Release date:** 19 March 2026
**Document owner:** Meera Hughes

This guide covers installation, configuration, connectors, single sign-on, roles and permissions, and troubleshooting for Beacon Insights 6.1. Beacon Insights builds dashboards, scheduled reports and metric alerts on top of company data. Read the sections on configuration defaults and connectors before you set up a new environment.

## Installation

Beacon Insights 6.1 runs as a service in your own environment. Before you start, confirm that the host has network access to your data sources and to your identity provider, and that you have an administrator account for the workspace.

1. Obtain the Beacon Insights 6.1 package from the Kestrelmark customer portal.
2. Create the service account that Beacon Insights will use to read data sources. Grant it read-only access to the schemas you plan to report on.
3. Start the service and open the administration console in a browser.
4. Create the first workspace and sign in with the administrator account you set up.
5. Connect at least one data source and run a test query before you invite users.

Check the installation by opening a sample dashboard. If it loads and shows data, the core services are working.

## Configuration defaults

The table below lists the configuration defaults for this release. Change them in the administration console under **Settings > Alerts and reports**.

| Setting | Value |
|---|---|
| Minimum alert interval | 30 minutes |
| Maximum tiles per dashboard | 60 tiles |
| Report archive retention | 30 days |

Alerts cannot run more often than the minimum alert interval. Dashboards cannot contain more than the maximum number of tiles. Scheduled report archives are kept for the report archive retention period and then removed.

## Supported connectors

Beacon Insights 6.1 reads from the following sources:

- Parquet files
- DuckDB
- Apache Iceberg
- CSV files
- REST APIs

Each connector needs its own credentials and access settings, which you enter when you add the data source. Use the read-only service account wherever the source supports it.

## Single sign-on

Beacon Insights supports single sign-on through **SAML 2.0** and OpenID Connect. Choose the protocol your identity provider supports, then enter the provider details in **Settings > Single sign-on**. Test the connection with a non-administrator account before you require single sign-on for all users.

## Roles and permissions

Beacon Insights uses three roles:

- **Viewer** can open dashboards, read reports and view alerts.
- **Editor** can build and change dashboards, schedule reports and create alerts.
- **Administrator** can manage data sources, users, single sign-on and configuration defaults.

Assign roles at workspace level. Give users the lowest role that meets their needs. Review the list of administrators each quarter and remove access for anyone who no longer needs it.

## Troubleshooting

**A dashboard will not load.** Check that the data source is reachable from the Beacon Insights host. Then open the source's test query in the administration console. If the test query fails, the problem is usually a credential or network rule.

**An alert did not fire.** Confirm that the alert's schedule respects the minimum alert interval. Check that the alert's query returns rows when you run it manually.

**A user cannot sign in with single sign-on.** Check that the SAML 2.0 or OpenID Connect settings match the identity provider's details, including the redirect address. Check that the user is assigned to the application in the identity provider.

**A report archive is missing.** Archives older than the report archive retention period are removed automatically. Check the archive date before raising a support request.

**A dashboard cannot be saved.** Count the tiles on the dashboard. If it has more than the maximum tiles per dashboard, split it into two dashboards.

If a problem persists, contact Kestrelmark support with the workspace name, the time of the issue and any error message shown in the administration console.
