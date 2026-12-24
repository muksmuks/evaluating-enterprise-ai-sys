---
id: DOC-0026
title: "Beacon Insights 6.0 administration guide"
date: 2025-10-27
type: "admin_guide"
product: "Beacon Insights"
version: "6.0"
author: "Meera Hughes"
status: "superseded"
---
# Beacon Insights 6.0 administration guide

*Released 27 October 2025. Owner: Meera Hughes.*

This guide covers installing, configuring and administering Beacon Insights 6.0. Beacon Insights builds dashboards, scheduled reports and metric alerts on top of company data. It is intended for administrators who manage the platform, its connections to data sources and its user access.

## Installation

Before you install Beacon Insights 6.0, confirm that the host meets the requirements in the release notes and that you have administrative access to the server or cluster. Download the installer from the Kestrelmark customer portal and verify its checksum against the value published alongside it.

1. Run the installer with an account that has administrative rights on the host.
2. Enter the connection details for the Beacon Insights metadata database when prompted.
3. Choose the single sign-on option for your organisation (see below).
4. Complete the first-run setup, which creates the initial administrator account.
5. Sign in and check that the health page reports all services as running.

Installation does not connect any data sources. You add those afterwards from the Connections page.

## Configuration defaults

The table below lists the settings that most administrators need to check after installation. Change them only if your data governance policy requires it.

| Setting | Value |
|---|---|
| Minimum alert interval | 15 minutes |
| Maximum tiles per dashboard | 80 tiles |
| Report archive retention | 30 days |

Alerts that are set to run more often than the minimum alert interval are rejected when saved. Dashboards that exceed the maximum tile count cannot be published until tiles are removed. Archived reports are deleted automatically once they reach the report archive retention period.

## Supported connectors

Beacon Insights 6.0 reads data from the following sources:

- **Parquet files**, stored in a configured object storage location
- **DuckDB**, for local and embedded analytical databases
- **Apache Iceberg**, for tables managed through a supported catalogue
- **CSV files**, uploaded or read from a configured location

Each connector needs a service account with read access to the relevant data. Use a dedicated account for Beacon Insights rather than a personal login, so that access can be audited and revoked without affecting individuals.

## Single sign-on

Beacon Insights supports two single sign-on methods:

- **SAML 2.0**, configured with your identity provider's metadata file and the entity ID shown on the Authentication page
- **OpenID Connect**, configured with the client ID and secret issued by your identity provider

Enable only one method for production use. Test sign-in with a non-administrator account before you make the new method the default.

## Roles and permissions

Beacon Insights uses four roles:

- **Administrator** manages connections, configuration defaults, single sign-on and user roles.
- **Publisher** creates and publishes dashboards, scheduled reports and metric alerts.
- **Viewer** opens dashboards and reports shared with them and can subscribe to alerts.
- **Auditor** has read-only access to activity logs and archived reports.

Assign roles through groups supplied by your identity provider where possible. Review group membership each quarter and remove access that is no longer needed.

## Troubleshooting

**A user cannot sign in.** Check that the identity provider has issued the expected group claims. For SAML 2.0, confirm that the assertion's audience matches the entity ID on the Authentication page. For OpenID Connect, confirm that the redirect address is registered with the identity provider.

**A connector shows as unavailable.** Confirm that the service account still has read access to the source and that the source is reachable from the Beacon Insights host. Test the connection from the Connections page before changing any other setting.

**An alert did not fire.** Check that its schedule respects the minimum alert interval of 15 minutes. Then review the activity log for the alert's last run.

**A dashboard will not publish.** Count its tiles. If it has more than 80 tiles, remove or merge some before publishing.

**An archived report is missing.** Reports are kept for 30 days. Anything older has been removed under the report archive retention setting.

If a problem persists, collect the activity log and the health page output, and contact Kestrelmark support with a description of what you were doing when the problem occurred.
