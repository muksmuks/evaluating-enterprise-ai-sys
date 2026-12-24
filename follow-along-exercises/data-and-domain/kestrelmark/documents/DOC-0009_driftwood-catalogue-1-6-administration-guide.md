---
id: DOC-0009
title: "Driftwood Catalogue 1.6 administration guide"
date: 2025-02-17
type: "admin_guide"
product: "Driftwood Catalogue"
version: "1.6"
author: "Emre Rahman"
status: "superseded"
---
# Driftwood Catalogue 1.6 administration guide

**Released:** 17 February 2025
**Prepared by:** Emre Rahman

This guide is for administrators who install, configure and maintain Driftwood Catalogue 1.6. Driftwood Catalogue tracks datasets, owners, lineage, glossary terms and access requests in one place, so that people can find data they are allowed to use and understand where it came from.

## Installation

Install Driftwood Catalogue on a server that meets the prerequisites listed in the release notes for this version. Run the installer as a user with administrative rights on that server, then follow the prompts to set the database connection and the administrator account.

Once the installer finishes, sign in with the administrator account and check that the service reports healthy on the status page. Then connect your first data source from the connectors page. Do not invite other users until the first metadata sync has completed successfully.

## Configuration defaults

The table below lists the default settings for this release. Change them only if your organisation has a clear reason to do so, and record any change in your own change log.

| Setting | Default value |
|---|---|
| Metadata sync interval | 6 hours |
| Maximum lineage depth | 8 levels |
| Audit log retention | 90 days |

Lineage depth controls how far the lineage view traces upstream and downstream from a selected dataset. Audit log retention controls how long access and change records are kept before they are removed.

## Supported connectors

Driftwood Catalogue 1.6 supports the following connectors:

- MySQL
- Parquet files
- Apache Iceberg

Single sign-on is not supported in this release. Users sign in with credentials managed within Driftwood Catalogue. Plan your access arrangements on that basis.

## Roles and permissions

Access is granted by role. Administrators manage connectors, configuration and user accounts. Dataset owners maintain the descriptions, glossary links and access rules for the datasets they own. All other users can search the catalogue and view lineage for datasets they can see, and can raise access requests.

Access requests go to the owner of the dataset. The owner approves or declines the request, and the decision is recorded in the audit log. Review ownership assignments regularly, particularly when people change teams, so that requests reach someone who can act on them.

## Troubleshooting

**A dataset does not appear in search.** Check that the connector for its source has run since the dataset was created. If the last sync is older than the metadata sync interval, the connector may have failed. Open the connector's run history to see the error.

**Lineage stops partway.** The lineage view only shows relationships up to the maximum lineage depth. If the chain is longer than the configured depth, the view will end early. Confirm the setting before assuming the lineage data is missing.

**Audit records are missing for an older period.** Audit records are kept for the audit log retention period only. Records older than that are removed automatically. If you need a longer history, export the records on a schedule that suits your policy before they expire.

**A user cannot sign in.** Confirm the account exists and has not been disabled. Remember that single sign-on is not supported, so the account must have credentials set within Driftwood Catalogue.

## Getting help

Send questions about this guide or about Driftwood Catalogue 1.6 to Emre Rahman, who prepared this release documentation. Include the version number, the connector involved and any error text from the connector run history.
