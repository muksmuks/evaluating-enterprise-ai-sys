---
id: DOC-0028
title: "Driftwood Catalogue 2.0 administration guide"
date: 2025-11-19
type: "admin_guide"
product: "Driftwood Catalogue"
version: "2.0"
author: "Emre Rahman"
status: "superseded"
---
# Driftwood Catalogue 2.0 administration guide

This guide covers installing, configuring and administering Driftwood Catalogue 2.0, released on 19 November 2025. Driftwood Catalogue tracks datasets, owners, lineage, glossary terms and access requests in one place. It is intended for platform administrators and data stewards who maintain the catalogue for their organisation.

Emre Rahman owns this guide. Send corrections or questions to him before raising a wider change.

## Before you begin

Check the following before you start the installation:

- You have an administrator account on the host that will run the catalogue service.
- The database that will hold catalogue metadata is reachable from that host.
- You have credentials for each source system you plan to connect.
- You have agreed with your security team who will hold the administrator role.

## Installation

1. Download the Driftwood Catalogue 2.0 package from your Kestrelmark customer portal and verify its checksum against the value published alongside it.
2. Create a service account that will run the catalogue. Give it read access to the metadata database and write access to its own schema only.
3. Extract the package to the installation directory and copy the example configuration file to `driftwood.conf`.
4. Set the database connection string, the service account credentials and the public base URL for your users.
5. Start the service and confirm that the health endpoint reports the service as running.
6. Sign in with the bootstrap administrator account and change its password immediately.

Once the service is running, schedule the first metadata sync from the administration console and check that datasets appear in the catalogue.

## Configuration defaults

The table below lists the settings that most administrators need to review. Values shown are the defaults shipped with Driftwood Catalogue 2.0.

| Setting | Default value |
|---|---|
| Metadata sync interval | 6 hours |
| Maximum lineage depth | 10 levels |
| Audit log retention | 180 days |

Change these values in the administration console under **Settings > Catalogue**. A change takes effect at the next scheduled job, not immediately.

## Supported connectors

Driftwood Catalogue 2.0 can read metadata from the following sources:

- MySQL
- Parquet files
- Apache Iceberg
- PostgreSQL

Each connector needs its own credentials, configured under **Settings > Connectors**. Create a read-only account in the source system wherever possible. The catalogue never writes to connected sources.

Single sign-on: not supported. Users sign in with catalogue accounts, and administrators manage those accounts in the administration console.

## Roles and permissions

Driftwood Catalogue uses four roles:

- **Administrator** manages settings, connectors, users and the audit log.
- **Steward** edits dataset owners, lineage, glossary terms and access request decisions for the datasets they are assigned to.
- **Contributor** adds descriptions and glossary terms but cannot change ownership or approve access.
- **Viewer** searches and reads the catalogue, including lineage, but cannot change anything.

Assign roles at the workspace level. Keep the number of administrators small, and review the list each quarter.

## Troubleshooting

**The catalogue shows no new datasets after a sync.** Check the connector status under **Settings > Connectors**. A failed connection usually means the credentials have expired or the source has changed its host name. Correct the connection and run the sync manually.

**Lineage stops partway through a chain.** The lineage view stops at the maximum lineage depth. If the chain is longer than the configured limit, the view truncates it and shows a notice. Confirm the current setting in the configuration table above before you change it.

**An access request is stuck.** Requests wait for a steward decision. Check that the dataset has an owner and that the owner holds the steward role. Unassigned datasets route requests to administrators.

**Audit entries are missing for older activity.** Audit entries are kept for 180 days. Entries older than that are removed by the retention job. Export anything you need to keep before it reaches that age.

**Users cannot sign in.** Confirm that the account is active and has not been locked after repeated failed attempts. Remember that single sign-on is not supported in this release, so passwords must be reset within the catalogue itself.

For issues not covered here, collect the service log and the connector status output, then contact Kestrelmark support with a description of what you expected to happen.
