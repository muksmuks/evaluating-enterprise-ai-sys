---
id: DOC-0017
title: "Beacon Insights 5.3 administration guide"
date: 2025-06-16
type: "admin_guide"
product: "Beacon Insights"
version: "5.3"
author: "Meera Hughes"
status: "superseded"
---
# Beacon Insights 5.3 administration guide

Released: 16 June 2025

This guide is for administrators who install, configure and support Beacon Insights 5.3. Beacon Insights builds dashboards, scheduled reports and metric alerts on top of company data. If you have questions about this guide, contact Meera Hughes, who maintains it.

## Supported connectors

Beacon Insights 5.3 can read from the following sources:

- Parquet files
- DuckDB
- Apache Iceberg
- CSV files

Each connector needs a read-only service account on the source. Beacon Insights never writes to connected sources.

## Single sign-on

Beacon Insights supports single sign-on through **SAML 2.0** and **OpenID Connect**. Configure one provider per workspace. Users who sign in through single sign-on are provisioned on first login with the default Viewer role, and an administrator can change their role afterwards.

## Configuration defaults

The table below lists the settings that govern alerts, dashboards and report retention in Beacon Insights 5.3.

| Setting | Value |
| --- | --- |
| Minimum alert interval | 5 minutes |
| Maximum tiles per dashboard | 80 tiles |
| Report archive retention | 30 days |

Changes to these settings take effect for new alerts, dashboards and reports. Existing items are checked against the new limits the next time they are edited or run.

## Installation

1. Confirm that the host meets the requirements in the release notes for Beacon Insights 5.3.
2. Create the application service account and grant it read access to the connectors you plan to use.
3. Run the installer with the workspace name and database connection details. The installer creates the metadata schema and the initial administrator account.
4. Sign in as the initial administrator and set up single sign-on using SAML 2.0 or OpenID Connect, if your organisation uses it.
5. Connect your data sources and run a test query from each one.
6. Invite users and assign roles.

Keep the initial administrator account for emergencies only. Day-to-day administration should happen through a named account.

## Roles and permissions

Beacon Insights uses four roles:

- **Viewer** can open dashboards and reports shared with them.
- **Author** can create and edit dashboards, reports and alerts in spaces they belong to.
- **Space owner** can manage membership and sharing for a space.
- **Administrator** can change workspace settings, connectors and single sign-on, and manage all users.

Grant the lowest role that lets a person do their work. Space owners handle most access requests, so administrators rarely need to act on them directly.

## Troubleshooting

**Alerts are not firing.** Check that the alert interval is at least the minimum of 5 minutes. Shorter intervals are rejected when the alert is saved, so an older alert created before a change may need editing.

**A dashboard will not save.** Count the tiles on the dashboard. A dashboard can hold no more than 80 tiles. Split larger dashboards into linked pages.

**A scheduled report is missing.** Reports are kept for 30 days in the report archive. Older runs are removed automatically, so download any reports you need to keep.

**Single sign-on login fails.** For SAML 2.0, check that the assertion contains the email attribute Beacon Insights expects and that the clock on the identity provider is in sync with the Beacon Insights host. For OpenID Connect, check the redirect address registered with the provider.

**A connector returns no data.** Confirm that the service account can read the source and that the file path or table name has not changed. Run the test query from the connector settings page to see the exact error.

If a problem persists, collect the workspace log bundle from the administration console and send it, with a description of what you were doing, to the Beacon Insights support team.
