---
id: DOC-0019
title: "Driftwood Catalogue 1.7 administration guide"
date: 2025-07-14
type: "admin_guide"
product: "Driftwood Catalogue"
version: "1.7"
author: "Emre Rahman"
status: "superseded"
---
# Driftwood Catalogue 1.7 administration guide

**Released:** 14 July 2025
**Audience:** Platform administrators and data governance leads
**Maintained by:** Emre Rahman

## Overview

Driftwood Catalogue tracks datasets, their owners, lineage, glossary terms and access requests in one place. This guide covers installation, configuration defaults, supported connectors, roles and permissions, and common troubleshooting steps for Driftwood Catalogue 1.7.

## Installation

Install Driftwood Catalogue 1.7 on a host that meets the requirements listed in your internal platform standards. Before you start, confirm that you have:

- A metadata database that the catalogue service can reach.
- Service credentials with read access to each source you plan to connect.
- An administrator account for the first login.

Run the installer as a user with rights to create the service account and write to the configuration directory. Once the service starts, sign in with the administrator account and complete the initial setup wizard. The wizard asks for your organisation name, default owners for new datasets, and the first set of connectors.

Driftwood Catalogue 1.7 is released on 14 July 2025. If you are upgrading from an earlier release, take a backup of the metadata database before you begin.

## Configuration defaults

The following settings ship with Driftwood Catalogue 1.7. Change them only if your governance policy requires it.

| Setting | Default value |
|---|---|
| Metadata sync interval | 6 hours |
| Maximum lineage depth | 8 levels |
| Audit log retention | 180 days |

Metadata sync interval controls how often the catalogue refreshes dataset metadata from connected sources. Maximum lineage depth limits how far upstream and downstream lineage is traversed when a user opens a dataset page. Audit log retention sets how long access and change records are kept before they are purged.

## Supported connectors

Driftwood Catalogue 1.7 supports the following connectors:

- **MySQL**
- **Parquet files**
- **Apache Iceberg**

Each connector requires its own credentials and a scoped read-only account. Register connectors from the Sources page in the administration console. Connector changes take effect at the next metadata sync.

**Single sign-on:** not supported. Local accounts and the built-in access request workflow are the only supported ways to manage user sign-in in this release.

## Roles and permissions

Driftwood Catalogue uses three roles:

- **Administrator:** manages connectors, configuration defaults and user accounts. Can view all audit records.
- **Data owner:** edits metadata, glossary terms and lineage for the datasets they own, and approves access requests for those datasets.
- **Viewer:** browses the catalogue and submits access requests. Cannot edit metadata.

Assign roles from the Users page. Review role assignments at least once a quarter, and remove access for anyone who has changed teams.

## Troubleshooting

**Metadata is out of date.** Check the time of the last successful sync on the Sources page. If the time is older than the metadata sync interval, confirm that the connector credentials are still valid and that the source is reachable from the catalogue host.

**Lineage stops partway through a dataset.** This usually means the chain of lineage exceeds the maximum lineage depth. Lineage beyond that point is not displayed. Speak to your administrator before changing this setting, as it affects page load time for every user.

**Audit records are missing for older dates.** Audit log retention is set to 180 days by default. Records older than that are purged automatically, so older entries will not appear.

**An access request is stuck.** Check that the dataset has an owner assigned. Requests for datasets without an owner wait in the queue until an administrator assigns one.

**A connector fails to register.** Confirm the connector type is one of MySQL, Parquet files or Apache Iceberg. Check that the service account has read access to the source and that the connection details match the source's current configuration.

If you need further help, contact Emre Rahman, who maintains this guide.
