---
id: DOC-0010
title: "Driftwood Catalogue 1.6 release notes"
date: 2025-02-17
type: "release_notes"
product: "Driftwood Catalogue"
version: "1.6"
author: "Lucas Sato"
---
# Driftwood Catalogue 1.6 release notes

## Introduction

Driftwood Catalogue 1.6 is available from 17 February 2025. This is mainly a maintenance release. It tidies up internal code, updates how several parts of the catalogue are handled behind the scenes, and corrects a small number of issues found since the previous release. Most users should see no change to how they search for datasets, review owners, follow lineage, manage glossary terms or handle access requests.

Emre Rahman and Lucas Sato led the maintenance work in this release. Their changes are summarised below.

## New features

This release does not add any new user-facing features. Its focus is on stability and upkeep of the existing catalogue.

## Changes

- **Internal maintenance:** Several internal modules have been reorganised to make them easier to maintain and test. These changes do not alter how the catalogue is used day to day.
- **Dependency updates:** Some of the libraries that Driftwood Catalogue relies on have been brought up to date to keep the product secure and supportable.
- **Code clean-up:** Redundant code paths have been removed, which should make future changes less risky.

## Fixes

- **Stability:** A number of small defects that could cause unexpected behaviour during routine catalogue operations have been corrected.
- **Consistency:** Some internal checks that keep catalogue records consistent have been tightened, so that problems are caught earlier.

No individual pull request references or ticket identifiers are listed in this summary. Anyone needing the full list of changes for audit or tracking purposes should refer to the internal release record for Driftwood Catalogue 1.6.

## Upgrading

No manual steps are expected for most installations. Administrators should check their usual pre-upgrade routine, take a backup of the catalogue database in line with their own procedures, and then apply the update in a test environment before moving to production.

## Feedback

If you notice anything unexpected after upgrading, please raise it with the Kestrelmark support team with a description of what you were doing and what you saw. This helps us spot regressions quickly in future maintenance releases.
