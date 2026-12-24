---
id: DOC-0040
title: "Lumen Query 4.0 administration guide"
date: 2026-07-27
type: "admin_guide"
product: "Lumen Query"
version: "4.0"
author: "Oliver Costa"
status: "current"
---
# Lumen Query 4.0 administration guide

*Released 27 July 2026. Owner: Oliver Costa.*

## Overview

Lumen Query 4.0 lets business users ask questions of their data warehouse in plain language. Each answer comes back with the SQL that was run, so analysts can check the logic and reuse it. This guide covers installation, configuration, connectors, single sign-on, roles and permissions, and common problems. It is written for administrators who run Lumen Query for their organisation.

## Installation

1. Confirm that the host meets the prerequisites in the release notes for Lumen Query 4.0.
2. Download the installer package for your platform from the Kestrelmark customer portal and check its checksum against the value published on the download page.
3. Run the installer as a user with administrative rights on the host. It creates the service account, application directories and the initial configuration file.
4. Edit the configuration file to set the database connection for Lumen Query's own metadata store, the public base URL, and your chosen single sign-on provider.
5. Start the service and open the administration console in a browser. Sign in with the bootstrap administrator account, then create named administrator accounts and disable the bootstrap account.

Once the service is running, add at least one data connection before inviting business users, so that the first questions have data to query.

## Configuration defaults

The table below lists the defaults for the three settings most often reviewed by administrators. Change them in the administration console under **Settings > Query**.

| Setting | Default value |
|---|---|
| Default query timeout | 60 seconds |
| Maximum result rows | 50,000 rows |
| Query history retention | 90 days |

A query that exceeds the default query timeout is cancelled and the user sees a timeout message with the partial SQL that was run. Results above the maximum result rows are truncated, and the answer says so. Query history older than the retention period is deleted each night.

## Supported connectors

Lumen Query 4.0 can query the following sources:

- SQLite
- Apache Iceberg
- REST APIs
- MySQL
- Parquet files
- DuckDB

Each connector is configured under **Connections** in the administration console. Store credentials in the configured secrets store, not in plain text in the connection definition. Test each connection after saving it; the test runs a metadata read only and does not return any business data.

## Single sign-on

Lumen Query 4.0 supports two single sign-on methods:

- **SAML 2.0**, for identity providers that issue SAML assertions.
- **OpenID Connect**, for identity providers that use OpenID Connect.

Only one method can be active at a time. Register Lumen Query as a relying party or client in your identity provider, using the callback address shown on the **Settings > Sign-in** page. Map the group claim from your provider to the Lumen Query roles described below, so that new staff receive the right access without manual changes.

## Roles and permissions

Lumen Query uses three roles:

- **Administrator** can change settings, manage connections, manage users and view all query history.
- **Analyst** can ask questions against any connection they have been granted, view their own query history and save answers.
- **Viewer** can open saved answers that have been shared with them but cannot ask new questions.

Permissions to individual connections are granted per role or per user. A user who lacks access to a table in the underlying source will not receive its contents in an answer, even if they can see the connection. Review access quarterly by exporting the permissions report from the administration console.

## Troubleshooting

**Sign-in fails after single sign-on is enabled.** Check that the callback address registered with your identity provider matches the one on the sign-in settings page exactly, including the scheme and trailing path.

**A connection test fails.** Confirm that the service host can reach the source on the network, and that the service account credentials have not expired. The service log records the connector error code.

**Answers are slower than expected.** Look at the query's SQL in the answer, then check the source's own execution plan. Lumen Query runs the SQL it shows, so slow answers usually reflect the source rather than the service.

**An answer is truncated.** This happens when the result exceeds the maximum result rows. Ask the analyst to add a filter or aggregate the result.

**Query history is missing entries.** Entries older than the query history retention period are removed automatically. This is expected behaviour.

If a problem is not covered here, collect the service log and the answer's SQL, then contact Kestrelmark support through the customer portal.
