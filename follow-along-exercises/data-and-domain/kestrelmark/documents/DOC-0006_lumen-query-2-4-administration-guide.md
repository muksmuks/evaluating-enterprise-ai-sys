---
id: DOC-0006
title: "Lumen Query 2.4 administration guide"
date: 2025-02-03
type: "admin_guide"
product: "Lumen Query"
version: "2.4"
author: "Oliver Costa"
status: "superseded"
---
# Lumen Query 2.4 administration guide

This guide is for administrators who install, configure and support Lumen Query 2.4, released on 3 February 2025. Lumen Query lets business users ask questions of the data warehouse in plain language. Each answer includes the SQL that was run, so users and reviewers can check how a result was produced.

Oliver Costa maintains this guide. Send corrections to him through the usual product documentation channel.

## Installation

Lumen Query runs as a service alongside your data warehouse access layer. Before you install, confirm that:

- you have administrator rights on the host that will run the service;
- the warehouse credentials you plan to use are read-only for query purposes;
- the connector you need is on the supported list below.

Install the package for your platform, then open the administration console and sign in with the initial administrator account created during setup. Change the initial password before you add any users. Next, add your warehouse connection, run the connection test, and confirm that a simple test question returns a result with its SQL.

## Supported connectors

Lumen Query 2.4 supports the following connectors:

- SQLite
- Apache Iceberg
- REST APIs

Single sign-on: not supported. Users sign in with local accounts in this release. Plan user provisioning accordingly.

## Configuration defaults

The table below lists the default settings for new installations. Change them in the administration console under **Settings > Query**.

| Setting | Default value |
| --- | --- |
| Default query timeout | 60 seconds |
| Maximum result rows | 50,000 rows |
| Query history retention | 180 days |

A query that runs longer than the timeout is cancelled, and the user sees a message explaining why. Results above the row limit are truncated, and the answer states that truncation has occurred. Query history older than the retention period is deleted each night.

Raise these values only after checking the load they will place on your warehouse.

## Roles and permissions

Lumen Query uses three roles:

- **Viewer** can ask questions and read answers, including the SQL shown with each answer. Viewers cannot change connections or settings.
- **Analyst** has all Viewer permissions and can save questions for reuse and review query history for their own workspace.
- **Administrator** can manage users, connections, connectors and the settings listed above, and can review query history across all workspaces.

Assign the least privileged role that meets each user's needs. Review role assignments at least once a quarter. Administrators should also use a separate, non-administrative account for everyday questions.

## Troubleshooting

**The connection test fails.** Check the host name, the credentials and whether the warehouse accepts connections from the Lumen Query host. Confirm that the connector you selected matches the warehouse type.

**A query times out.** Ask the user to narrow the question, for example by adding a date range. If long queries are routine for your team, review the default query timeout, bearing in mind the load on the warehouse.

**An answer is incomplete.** Check whether the result was truncated at the maximum result rows. The answer states this when it happens. Ask the user to filter the question, or review the limit with the warehouse team.

**Query history is missing older entries.** History is kept for the query history retention period and then deleted. Entries older than that cannot be recovered.

**A user cannot sign in.** Confirm the account exists and is active. Because single sign-on is not supported, passwords are managed locally, so reset the password from the administration console.

If a problem persists, collect the time of the event, the user's workspace name and the SQL shown in the answer, and send them to your Lumen Query support contact. Oliver Costa reviews escalations from this guide's readers.
