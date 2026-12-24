---
id: DOC-0015
title: "Lumen Query 3.0 administration guide"
date: 2025-06-09
type: "admin_guide"
product: "Lumen Query"
version: "3.0"
author: "Oliver Costa"
status: "superseded"
---
# Lumen Query 3.0 administration guide

**Released:** 9 June 2025
**Document owner:** Oliver Costa

## About this guide

Lumen Query 3.0 lets business users ask questions of your data warehouse in plain language. Each answer comes with the SQL that was run, so analysts can check the logic and reuse it. This guide covers installation, configuration defaults, supported connectors, single sign-on, roles and permissions, and common troubleshooting steps for administrators.

## Installation

Lumen Query 3.0 runs as a service inside your existing environment. Before you start, confirm that:

- you have administrator rights on the host or cluster where the service will run;
- the database used for application metadata is reachable from that host;
- you have credentials for at least one data source you intend to connect.

Install the package from the Kestrelmark release portal, then open the administration console and complete the first-run wizard. The wizard asks you to set the organisation name, create the first administrator account, and choose an identity provider. You can change any of these later in the console.

After installation, run a test query against a non-sensitive dataset to confirm that the connection, the language model and the SQL output all behave as expected.

## Configuration defaults

The table below lists the defaults shipped with Lumen Query 3.0. Change them in **Settings > Query engine** if your organisation needs different limits.

| Setting | Default value |
|---|---|
| Default query timeout | 60 seconds |
| Maximum result rows | 50,000 rows |
| Query history retention | 90 days |

Query timeout applies to each generated query. If a query runs longer, the service stops it and returns a message to the user. Maximum result rows caps the size of any answer table. Query history retention controls how long saved questions and their SQL are kept before automatic deletion.

## Supported connectors

Lumen Query 3.0 connects to the following sources:

- SQLite
- Apache Iceberg
- REST APIs
- MySQL

Each connector is configured under **Settings > Data sources**. Supply the connection string, credentials and the schemas you want to expose. Restrict access to schemas that contain personal or regulated data, and review the list each quarter.

## Single sign-on

Lumen Query 3.0 supports single sign-on through:

- **SAML 2.0**, for identity providers that issue SAML assertions;
- **OpenID Connect**, for identity providers that use OAuth 2.0-based authentication.

Register Lumen Query as a relying party with your identity provider, then enter the metadata URL or client details under **Settings > Authentication**. Test sign-in with a non-administrator account before you enforce single sign-on for all users.

## Roles and permissions

Lumen Query uses three roles:

- **Administrator** can change configuration, manage connectors and view all query history.
- **Analyst** can ask questions, view generated SQL and save answers to shared folders.
- **Viewer** can open saved answers but cannot run new queries.

Assign roles from **Settings > Users**. Where your identity provider supplies group membership, map groups to roles so that access follows your existing structure. Review administrator accounts at least once a quarter and remove any that are no longer needed.

## Troubleshooting

**Queries time out.** Check whether the question is too broad. If the query is valid and the data is large, review indexing on the source table before raising the query timeout.

**An answer is missing rows.** Check whether the result reached the maximum result rows limit. The console shows a notice when a result has been truncated.

**Sign-in fails through single sign-on.** Confirm that the redirect or assertion URL matches the registration with your identity provider, and that the clock on the Lumen Query host is accurate. Failed attempts are recorded in the audit log.

**A connector shows as unavailable.** Test connectivity from the host, then check credentials and any network rules. Restarting the connector from the console does not clear stored credentials.

**Query history is shorter than expected.** Query history retention is set to 90 days by default. Records older than the retention period are deleted automatically.

If an issue persists, collect the audit log entry, the generated SQL and the time of the failure, then contact Kestrelmark support with those details.
