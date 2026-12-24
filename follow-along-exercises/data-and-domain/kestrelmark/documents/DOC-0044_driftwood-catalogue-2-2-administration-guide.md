---
id: DOC-0044
title: "Driftwood Catalogue 2.2 administration guide"
date: 2026-08-17
type: "admin_guide"
product: "Driftwood Catalogue"
version: "2.2"
author: "Emre Rahman"
status: "current"
---
# Driftwood Catalogue 2.2 administration guide

This guide covers installation, configuration, roles and permissions, supported connectors, single sign-on and troubleshooting for Driftwood Catalogue 2.2, released on 17 August 2026. Driftwood Catalogue tracks datasets, owners, lineage, glossary terms and access requests in one place. Read this guide before you change any settings in a production environment.

## Installation

Install Driftwood Catalogue 2.2 on a host that meets the requirements in the release notes. Run the installer as a service account with rights to create the application database and its schema. The installer prompts you for:

- the database connection string
- the public base URL for the web interface
- the address of your identity provider, if you use single sign-on

After the installer finishes, open the web interface and complete the first-run checklist. The checklist creates the initial administrator account, confirms the database migrations have run and starts the metadata sync scheduler. If a step fails, the checklist shows the log entry to check. Emre Rahman from the platform team has written a short runbook for the first-run checklist, which is kept with the internal operations documentation.

## Configuration defaults

The table below lists the defaults shipped with Driftwood Catalogue 2.2. Change them in the administration console under **Settings > Platform**.

| Setting | Default value |
|---|---|
| Metadata sync interval | 12 hours |
| Maximum lineage depth | 10 levels |
| Audit log retention | 365 days |

The metadata sync interval controls how often connected sources are re-read for schema, owner and lineage changes. The maximum lineage depth limits how far upstream and downstream relationships are traversed when a user opens the lineage view. The audit log retention sets how long access and change records are kept before they are purged.

## Supported connectors

Driftwood Catalogue 2.2 reads metadata from the following sources:

- MySQL
- Parquet files
- Apache Iceberg
- PostgreSQL
- REST APIs

Each connector needs a read-only credential for the source. Create the credential in the source system and store it in the connector settings. Do not use a credential that has write access.

## Single sign-on

Driftwood Catalogue 2.2 supports two single sign-on protocols:

- SAML 2.0
- OpenID Connect

Configure one protocol per deployment. Set the identity provider metadata URL, the client identifier and the attribute that maps to a user's email address. Test sign-in with a non-administrator account before you enable single sign-on for everyone. Keep at least one local administrator account available in case the identity provider is unreachable.

## Roles and permissions

Driftwood Catalogue uses four roles:

- **Viewer** can search datasets, read glossary terms and view lineage.
- **Steward** can edit dataset descriptions, glossary terms and owner assignments for datasets they own.
- **Approver** can approve or reject access requests.
- **Administrator** can change platform settings, manage connectors and view the audit log.

Assign roles at the workspace level. Avoid giving the administrator role to anyone who only needs to approve access requests. Review role assignments each quarter and remove access for anyone who has changed teams.

## Troubleshooting

**Metadata is out of date.** Check the time of the last successful sync under **Connectors**. If it is older than the metadata sync interval, open the connector's log and look for authentication errors. Most stale metadata comes from an expired source credential.

**Lineage stops partway through a chain.** This usually means the chain is longer than the maximum lineage depth. The view shows a truncation marker at the cut-off point. Raise the setting only after checking that the extra depth will not slow the lineage view for other users.

**Single sign-on fails with a SAML 2.0 error.** Confirm the clock on the server is within a few minutes of the identity provider. Then compare the assertion consumer URL in the identity provider with the public base URL set during installation.

**Audit records are missing for older dates.** Check the audit log retention setting. Records older than the retention period are removed automatically and cannot be recovered from Driftwood Catalogue.

If a problem persists, collect the relevant log entries and the version string shown under **Help > About**, then raise a request with the platform team.
