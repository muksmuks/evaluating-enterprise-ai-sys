---
id: DOC-0032
title: "Lumen Query 3.2 release notes"
date: 2026-03-06
type: "release_notes"
product: "Lumen Query"
version: "3.2"
author: "Leela Adeyemi"
---
# Lumen Query 3.2 release notes

## Introduction

Lumen Query 3.2 is now available and was released on 6 March 2026. This release changes one default limit and includes two fixes, one to the SQL planner and one to the language detector. It adds no new features.

Lumen Query lets business users ask questions of their data warehouse in plain language. Each answer comes back with the SQL that was run, so changes to how queries are planned or limited can affect what users see. The notes below set out what has changed, what it means for day-to-day use, and where to look if something behaves differently after the upgrade.

## New features

There are no new features in Lumen Query 3.2.

## Changes

- **Maximum result rows** has been reduced from 250,000 rows to 50,000 rows. Any query that returns more than 50,000 rows will now stop at that limit. Queries that previously returned between 50,000 and 250,000 rows will show a truncated result, so check any reports or scheduled exports that depend on complete row counts.

If you need a larger result set, the SQL shown with each answer can be copied and run directly against your warehouse. Alternatively, ask your administrator to review the limit for your workspace. Results that are truncated at the limit are not flagged as incomplete in every view, so it is worth checking row counts on anything you intend to share or act on.

## Fixes

- **Push filters below joins in the SQL planner** (lumen-query#27, ticket TKT-0105). The planner now applies filter conditions before joins where this is safe to do. Queries with selective filters on large tables should run with less intermediate data, and the SQL shown with each answer reflects the new ordering.
- **Accept Devanagari input in the language detector** (lumen-query#26, ticket TKT-0098). Questions written in Devanagari script are now recognised by the language detector and processed as normal, rather than being rejected.

## Contacts

Questions about this release can go to Leela Adeyemi or Oliver Costa.
