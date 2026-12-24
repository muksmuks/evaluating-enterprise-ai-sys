---
id: DOC-0042
title: "Beacon Insights 6.2 administration guide"
date: 2026-08-05
type: "admin_guide"
product: "Beacon Insights"
version: "6.2"
author: "Meera Hughes"
status: "current"
---
# Beacon Insights 6.2 administration guide

*Released 5 August 2026*

This guide covers installing, configuring and administering Beacon Insights 6.2. Beacon Insights builds dashboards, scheduled reports and metric alerts on top of company data. It is written for administrators who manage the deployment, the connections to data sources and user access. Questions about this guide can go to Meera Hughes in the platform team.

## What's in this release

Beacon Insights 6.2 is the current release of the product. It includes the connector and single sign-on support described below, along with the configuration defaults in the table. Check the release notes for the full list of changes before you upgrade a production environment.

## Installation

Before you install Beacon Insights 6.2, confirm that:

- the host meets the minimum requirements in the installation checklist
- the service account can read the data sources you plan to connect
- outbound access to your identity provider is open, if you use single sign-on

To install:

1. Download the 6.2 package from the administration portal.
2. Run the installer as a user with local administrator rights. The installer creates the application database and service account.
3. Set the base URL, which users will use to reach the service.
4. Start the service and open the base URL in a browser. Sign in with the bootstrap administrator account created during installation.
5. Change the bootstrap password immediately and create named administrator accounts for your team.

Upgrading from an earlier release follows the same steps, with the upgrade script run before the service starts.

## Supported connectors

Beacon Insights 6.2 reads from the following sources:

- Parquet files
- DuckDB
- Apache Iceberg
- CSV files
- REST APIs

Each connector is configured under **Administration > Data sources**. Give the connection a name, choose the connector type, and supply the location or credentials. Test the connection before you publish any dashboard or report that depends on it.

## Single sign-on

Beacon Insights supports two single sign-on methods:

- SAML 2.0
- OpenID Connect

Configure single sign-on under **Administration > Identity**. Register Beacon Insights as a relying party with your identity provider, then enter the endpoint and certificate details the provider gives you. Test with a non-administrator account before you require single sign-on for all users.

## Configuration defaults

The following defaults apply in 6.2. Change them under **Administration > Settings**.

| Setting | Default value |
|---|---|
| Minimum alert interval | 5 minutes |
| Maximum tiles per dashboard | 80 tiles |
| Report archive retention | 30 days |

Alerts cannot run more often than the minimum alert interval. Dashboards cannot hold more than the maximum number of tiles. Archived reports are kept for the report archive retention period, after which they are removed.

## Roles and permissions

Beacon Insights uses three built-in roles:

- **Administrator** manages data sources, identity settings, configuration and all content.
- **Publisher** creates and edits dashboards, scheduled reports and metric alerts, and shares them with others.
- **Viewer** opens and filters content shared with them, but cannot change it.

Assign roles under **Administration > Users and roles**. Grant the narrowest role that lets a person do their work. Access to a data source is controlled separately, under the source's own permissions, so a Publisher can only build content on sources they have been given access to.

Review administrator accounts each quarter. Remove accounts that no longer need access.

## Troubleshooting

**A connector test fails.** Check the location or credentials for the data source, then confirm the service account can reach it. For REST APIs, check outbound network rules and the API key's expiry date.

**A scheduled report did not run.** Open the report's run history under **Administration > Jobs**. The log shows whether the job was skipped, failed or was blocked by the minimum alert interval.

**Single sign-on redirects fail.** Compare the SAML 2.0 or OpenID Connect settings with those registered in your identity provider. The redirect address and certificate are the most common causes.

**A dashboard will not accept a new tile.** The dashboard has reached the maximum of 80 tiles. Split the content across two dashboards.

**An archived report has disappeared.** Reports are kept for 30 days in the archive, then removed. Export any report you need to keep before that period ends.

If a problem persists, collect the job log and the relevant settings, then contact the platform team.
