---
id: DOC-0024
title: "Lumen Query 3.1 administration guide"
date: 2025-10-14
type: "admin_guide"
product: "Lumen Query"
version: "3.1"
author: "Oliver Costa"
status: "superseded"
---
# Lumen Query 3.1 administration guide

*Released 14 October 2025. Maintained by Oliver Costa.*

This guide covers installation, configuration, roles and permissions, and troubleshooting for Lumen Query 3.1. Lumen Query lets business users ask questions of their data warehouse in plain language. Each answer comes back with the SQL that was run, so users and data teams can check how a figure was produced.

## Installation

Lumen Query 3.1 runs as a single service with a separate metadata store. Before you start, confirm that:

- the host meets the requirements in the Kestrelmark deployment checklist;
- the metadata store is reachable from the service host;
- you have administrator credentials for at least one warehouse connection.

To install:

1. Download the 3.1 package from the Kestrelmark customer portal.
2. Extract the package to the installation directory and copy the example environment file to `.env`.
3. Set the database connection string and the public base URL of the service.
4. Start the service and open the administration console in a browser.
5. Create the first administrator account when prompted. This account cannot be recovered later, so record its credentials in your password manager.

Once the console loads, add your first connection from **Connections** and run the connection test before inviting users.

### Supported connectors

Lumen Query 3.1 supports the following connectors:

- SQLite
- Apache Iceberg
- REST APIs
- MySQL
- Parquet files

### Single sign-on

Lumen Query 3.1 supports two single sign-on protocols:

- SAML 2.0
- OpenID Connect

Configure single sign-on from **Settings > Identity**. Upload the identity provider metadata or enter the issuer details manually, then test a sign-in with a non-administrator account before you enforce single sign-on for all users.

## Configuration defaults

The table below lists the defaults that govern query execution and history. Change them only if your data team has agreed a different limit.

| Setting | Value |
|---|---|
| Default query timeout | 120 seconds |
| Maximum result rows | 250,000 rows |
| Query history retention | 90 days |

Queries that exceed the timeout are stopped and the user sees a timeout message with the SQL that was attempted. Result sets above the row limit are truncated, and the answer states how many rows were returned.

## Roles and permissions

Lumen Query uses three roles.

- **Administrator** manages connections, identity settings, and the configuration defaults above. Administrators can also see all query history.
- **Analyst** asks questions against any connection they have been granted, reviews the SQL behind each answer, and can view their own query history.
- **Viewer** sees answers that analysts have shared with them but cannot run new queries.

Grant connection access per user group, not per individual, wherever possible. Review group membership each quarter, and remove access for anyone who has changed teams.

## Troubleshooting

**A user cannot sign in with single sign-on.** Check that the identity provider's assertion or token contains the email attribute that Lumen Query expects. Confirm that the callback URL in the identity provider matches the public base URL exactly, including the scheme.

**A connection test fails.** Confirm network access from the service host to the warehouse, and check that the service account has read permission on the schemas you want to query. For Parquet files and SQLite, confirm that the file path is readable by the service user.

**An answer is missing rows.** Check whether the result reached the maximum result rows limit. If it did, the answer will say so. Ask the analyst to add a filter, or ask an administrator to review whether the limit suits the use case.

**A query keeps timing out.** Open the SQL shown with the answer and run it directly against the warehouse to see whether the slowness is in the query or in Lumen Query. Simplify the question or add a filter before raising the timeout with your administrator.

**Query history is missing older entries.** History is kept for 90 days. Entries older than that are removed automatically, so they will not appear in the console.

For anything not covered here, contact the Kestrelmark support team with the service version (Lumen Query 3.1), the time of the problem, and the SQL involved if one was produced.
