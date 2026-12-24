---
id: DOC-0035
title: "Driftwood Catalogue 2.1 administration guide"
date: 2026-04-15
type: "admin_guide"
product: "Driftwood Catalogue"
version: "2.1"
author: "Emre Rahman"
status: "superseded"
---
# Driftwood Catalogue 2.1 administration guide

This guide covers installing, configuring and maintaining Driftwood Catalogue 2.1, released on 15 April 2026. Driftwood Catalogue tracks datasets, owners, lineage, glossary terms and access requests in one place, so that people can find data, see where it came from and request access to it.

This guide is for administrators who manage the catalogue service and its connections to company data. Questions about the guide itself should go to Emre Rahman in platform engineering.

## Configuration defaults

Driftwood Catalogue 2.1 ships with the following defaults. Change them only through the administration console or the configuration file, and record any change in your change log.

| Setting | Default value |
|---|---|
| Metadata sync interval | 12 hours |
| Maximum lineage depth | 10 levels |
| Audit log retention | 180 days |

The metadata sync interval controls how often the catalogue refreshes dataset metadata from connected sources. The maximum lineage depth limits how many upstream and downstream steps the lineage view traverses from a selected dataset. Audit log retention sets how long access and change events are kept before they are removed.

## Supported connectors

Driftwood Catalogue 2.1 can read metadata from the following sources:

- MySQL
- Parquet files
- Apache Iceberg
- PostgreSQL
- REST APIs

Each connector needs a service account with read access to the metadata it will collect. Connectors do not need write access to the source systems, and the catalogue does not alter source data.

## Single sign-on

The catalogue supports single sign-on through two protocols:

- SAML 2.0
- OpenID Connect

Configure one protocol for each identity provider. Users who sign in through single sign-on are provisioned on first login, and their roles are taken from group membership in the identity provider.

## Installation

1. Confirm that the host meets the prerequisites in the release notes for Driftwood Catalogue 2.1.
2. Create a database for catalogue metadata and a dedicated service account for the application.
3. Deploy the application package and copy the example configuration file to the working directory.
4. Set the database connection, the sign-on settings and the connector credentials in the configuration file. Keep credentials in your secrets store, not in the file itself.
5. Start the service and open the administration console. Check that the health page reports all components as running.
6. Add your first connector, run a manual sync, and confirm that datasets appear in the catalogue.

Once the first sync has completed, leave the metadata sync interval at its default unless your sources need a different schedule.

## Roles and permissions

Driftwood Catalogue uses four roles:

- **Administrators** manage connectors, sign-on settings, retention settings and other users' roles.
- **Dataset owners** edit descriptions, glossary links and access rules for the datasets they own.
- **Stewards** maintain glossary terms and review access requests across a domain.
- **Viewers** search the catalogue, read dataset details and view lineage, and can raise access requests.

Assign roles through groups in your identity provider where possible. Review administrator membership each quarter, and remove access for anyone who has changed teams.

## Troubleshooting

**A dataset is missing after a sync.** Check that the connector's service account can read the source object. Then open the connector's run history, which lists any objects that were skipped and why.

**Lineage stops partway through a chain.** The chain may be longer than the maximum lineage depth. Lineage beyond that limit is not drawn, so the view appears to end early. Check the lineage settings before concluding that a link is missing.

**Single sign-on fails for some users.** Compare the attributes the identity provider sends with the attributes the catalogue expects. For SAML 2.0, check that the certificate in the configuration matches the one published by the provider. For OpenID Connect, check the redirect address and the client secret.

**Audit events are older than expected.** Audit log retention removes events once they pass the retention period. Events removed this way cannot be recovered, so export any records you need for compliance before they reach that age.

**Changes made in a source system are not visible.** Wait for the next scheduled metadata sync, or run a manual sync from the connector page. If the change still does not appear, check the connector's run history for errors.
