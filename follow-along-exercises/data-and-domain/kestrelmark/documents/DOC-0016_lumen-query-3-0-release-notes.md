---
id: DOC-0016
title: "Lumen Query 3.0 release notes"
date: 2025-06-09
type: "release_notes"
product: "Lumen Query"
version: "3.0"
author: "Leela Adeyemi"
---
# Lumen Query 3.0 release notes

Released on 9 June 2025.

## Introduction

Lumen Query 3.0 adds single sign-on for team access, a new MySQL connector, and a shorter default retention period for query history. It also fixes two issues affecting answers and generated SQL. This release is recommended for all customers, particularly those who use the new sign-on options or query MySQL sources.

Questions about these notes can go to Leela Adeyemi or Oliver Costa in the product team.

## New features

### single sign-on

Lumen Query 3.0 supports single sign-on with SAML 2.0 and OpenID Connect. Users can sign in through the identity provider their organisation already uses, so they no longer need a separate Lumen Query password. Administrators configure the connection in the workspace settings, and they can use either protocol depending on their identity provider.

### New connector: MySQL

Lumen Query now connects to MySQL. Users can ask questions of MySQL data in the same way as data in their existing warehouse, and each answer still shows the SQL that was run.

## Changes

### Query history retention

Query history retention has changed from 180 days to 90 days. Query history older than 90 days is no longer kept after this release. If your organisation needs a longer record of queries, export the history before upgrading or schedule regular exports from the workspace.

## Fixes

### Quote identifiers that contain spaces

Generated SQL now quotes table and column names that contain spaces. Previously, such names could produce queries that failed or returned the wrong result. This fix is tracked as lumen-query#6 and ticket TKT-0013.

### Carry the currency column into answers

Answers now include the currency column when it is part of the query result. Before this fix, the column could be dropped, which made monetary values hard to interpret. This fix is tracked as lumen-query#5 and ticket TKT-0009.

## Upgrading

No action is needed to receive the fixes. To use single sign-on, an administrator must configure it in the workspace settings. Review your query history retention expectations, because the shorter 90-day period applies from this release.
