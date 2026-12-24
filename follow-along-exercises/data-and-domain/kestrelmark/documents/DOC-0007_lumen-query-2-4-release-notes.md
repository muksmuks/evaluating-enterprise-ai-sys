---
id: DOC-0007
title: "Lumen Query 2.4 release notes"
date: 2025-02-03
type: "release_notes"
product: "Lumen Query"
version: "2.4"
author: "Leela Adeyemi"
---
# Lumen Query 2.4 release notes

Lumen Query 2.4 is available from 3 February 2025. This is mainly a maintenance release. It focuses on keeping the query service stable and tidying up behaviour that customers and internal teams have relied on, rather than adding new capabilities. Existing answers, saved questions and integrations are expected to work as they did in the previous release.

Questions about this release can go to Leela Adeyemi or Oliver Costa.

## New features

This release does not introduce any new features.

## Changes

- **Maintenance across the query service.** Internal code has been reorganised in several places to make future work easier to review and test. These changes are intended to be invisible to users.
- **Clearer handling of unsupported questions.** When a plain-language question cannot be turned into a query, the response is now worded more consistently. The underlying behaviour is unchanged.
- **Release metadata.** The release notes and version information shown in the product now follow the same format as the other Kestrelmark products, so that teams can find them more easily.

## Fixes

This release includes a set of maintenance fixes to the query service. Each fix is small and targeted, and none is expected to change the results returned for a question that already worked correctly.

Individual pull request references and ticket identifiers for each change will be listed alongside the release record. If you need a particular fix traced to its originating ticket, please contact Leela Adeyemi or Oliver Costa before you rely on it for an audit or customer communication.

## Upgrading

No special steps are needed to move to Lumen Query 2.4 from the previous release. Teams that maintain their own scripts around Lumen Query should check that their scheduled jobs complete successfully after the upgrade, and report anything unexpected to the contacts above.
