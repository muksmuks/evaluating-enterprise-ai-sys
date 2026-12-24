---
id: DOC-0041
title: "Lumen Query 4.0 release notes"
date: 2026-07-27
type: "release_notes"
product: "Lumen Query"
version: "4.0"
author: "Leela Adeyemi"
---
# Lumen Query 4.0 release notes

Lumen Query 4.0 is released on 27 July 2026. This version adds a new connector, two new features for sharing and reusing questions, and one change to the default query timeout. It also fixes four issues in date filters, CSV downloads, result caching and table alias handling.

Prepared by Leela Adeyemi. Please send questions about these notes to Oliver Costa.

## New features

**New connector: DuckDB.** Lumen Query can now connect to DuckDB databases as a data source. Business users can ask questions of DuckDB data in the same way as their warehouse data, and answers still include the SQL that was run.

**Saved questions.** You can now save a question you have asked in Lumen Query and run it again later. Saved questions keep the original wording and the SQL that answers it, so you can check what was run each time. Use saved questions to keep recurring questions in one place without retyping them.

**Answers in team chat.** Answers can now be posted to team chat. Post an answer to a channel so colleagues can see the result and the SQL behind it without opening Lumen Query.

## Changes

**Default query timeout.** The Default query timeout has changed from 120 seconds to 60 seconds. Queries that run longer than 60 seconds will stop unless an administrator has set a different value for your workspace. If you regularly run long queries, check your workspace settings after upgrading and talk to your administrator about whether the timeout needs to change for your team.

## Fixes

**Use the fiscal calendar for relative date filters.** Relative date filters such as "last quarter" now follow the fiscal calendar set for your workspace, not the calendar year. This fix is tracked as lumen-query#39 and ticket TKT-0127.

**Stream full results for CSV downloads.** CSV downloads now stream the complete result set instead of stopping at the preview limit. Large downloads now include every row. This fix is tracked as lumen-query#44 and ticket TKT-0140.

**Include permissions in the result cache key.** Cached results are now stored separately for each permission set, so a user will no longer receive a cached result that they are not allowed to see. This fix is tracked as lumen-query#46 and ticket TKT-0145.

**Resolve table aliases per query.** Table aliases are now resolved within each query, so an alias used in one question no longer affects another. This fix is tracked as lumen-query#40 and ticket TKT-0130.

## Upgrade notes

No action is needed for most users. Review the Default query timeout setting in your workspace after upgrading, since the default has changed from 120 seconds to 60 seconds.
