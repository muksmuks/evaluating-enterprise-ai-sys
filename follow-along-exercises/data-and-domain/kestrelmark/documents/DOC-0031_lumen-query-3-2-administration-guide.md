---
id: DOC-0031
title: "Lumen Query 3.2 administration guide"
date: 2026-03-06
type: "admin_guide"
product: "Lumen Query"
version: "3.2"
author: "Oliver Costa"
status: "superseded"
---
# Lumen Query 3.2 administration guide

**Release date:** 6 March 2026
**Document owner:** Oliver Costa

## Overview

Lumen Query 3.2 lets business users ask questions of the data warehouse in plain language. Each answer comes with the SQL that Lumen Query ran, so analysts can check the logic and reuse it. This guide covers installation, configuration, connectors, single sign-on, roles and permissions, and common troubleshooting steps for administrators.

## Installation

Install Lumen Query 3.2 on a host that can reach your data warehouse and your identity provider. Before you start, confirm that:

- the host meets the hardware and operating system requirements listed in the release notes for this version;
- a service account exists in the warehouse with read-only access to the schemas users need;
- you have administrator rights on the host and on the identity provider.

Run the installer as a user with administrator rights, then open the administration console in a browser on the host. Complete the first-run wizard, which asks for the warehouse connection, the identity provider details and the default settings. You can change any of these later from the console.

## Configuration defaults

Lumen Query 3.2 ships with the defaults below. Change them in the administration console under **Settings > Query engine** and **Settings > History**.

| Setting | Default value |
|---|---|
| Default query timeout | 120 seconds |
| Maximum result rows | 50,000 rows |
| Query history retention | 90 days |

A query that runs longer than the timeout is stopped and the user sees a timeout message. A result that exceeds the row limit is truncated, and the console shows a notice on the answer.

## Supported connectors

Lumen Query 3.2 connects to the following sources:

- SQLite
- Apache Iceberg
- REST APIs
- MySQL
- Parquet files

Each connector is configured separately in **Settings > Connectors**. Test the connection after you save it. The test checks authentication and reads the schema list, but it does not run a user query.

## Single sign-on

Lumen Query 3.2 supports single sign-on through:

- SAML 2.0
- OpenID Connect

Choose one protocol per environment. Register Lumen Query as an application with your identity provider, then enter the metadata or discovery URL in **Settings > Sign-in**. Map the identity provider's group claim to a Lumen Query role so that access follows group membership. Test sign-in with a non-administrator account before you release the environment to users.

## Roles and permissions

Lumen Query uses three roles:

- **Administrator** can change settings, manage connectors, assign roles and view all query history.
- **Analyst** can ask questions, save answers and view the SQL behind them. Analysts see only the schemas granted to their group.
- **Viewer** can open shared answers but cannot ask new questions.

Assign roles by group where possible. Review group membership each quarter, and remove access for people who change teams. Query history is visible to the user who ran the query and to administrators.

## Troubleshooting

**Sign-in fails after the identity provider redirect.** Check that the redirect URL registered with the identity provider matches the console address exactly, including the scheme and any trailing path. For SAML 2.0, confirm that the certificate in the metadata has not expired.

**Queries time out.** Look at the query in the history view and check the SQL. Adding filters on partition columns usually helps. If the query is valid and needs more time, raise the default query timeout, but note that longer timeouts keep warehouse connections open for longer.

**Answers are truncated.** The result has passed the maximum result rows setting. Ask the user to add a filter or an aggregation. Raise the limit only if the business need is clear and the warehouse can support it.

**A connector test fails.** Confirm that the host can reach the source, that the service account password has not changed, and that the source type matches the connector you selected. Check the console logs for the exact error.

**History is missing older queries.** Query history is kept for 90 days. Anything older has been removed according to the retention setting.

For problems not covered here, collect the query text, the time of the failure and the console log excerpt, then contact your Kestrelmark support team.
