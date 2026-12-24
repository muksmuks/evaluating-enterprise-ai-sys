---
id: DOC-0012
title: "Design: Tagging personal data in Driftwood Catalogue"
date: 2025-03-04
type: "design_doc"
product: "Driftwood Catalogue"
author: "Yusuf Hughes"
status: "approved"
---
# Design: Tagging personal data in Driftwood Catalogue

**Date:** 2025-03-04
**Author:** Yusuf Hughes
**Status:** Approved
**Approved by:** Emre Rahman

## 1. Context

Driftwood Catalogue tracks datasets, owners, lineage, glossary terms and access requests. Customers use it to find out what data they hold, where it came from and who is responsible for it. Until now, nothing in the catalogue has said which columns contain personal data. Teams answer that question by asking around, or by reading column names and guessing, and the answers are not recorded anywhere.

This gap matters in two places. Access requests are reviewed without a clear view of whether the requested columns hold personal data, so reviewers often ask for extra context before deciding. Lumen Query users can also query columns that a data protection officer would expect to be flagged, and nothing in the product warns them. Customers have asked for a reliable, visible way to mark personal data at column level, so that the flag can be used in access reviews, in search and in downstream reporting from Beacon Insights.

This document covers how personal data should be tagged in the catalogue. It does not cover automatic classification of documents or free text.

## 2. Goals

- Every column that holds personal data can carry a personal data tag, recorded against a named dataset owner.
- Tags can be used as filters in search and as a required check in access request review.
- The effort of tagging large warehouses is reduced compared with purely manual work.
- The record of who decided each tag is preserved, so an audit can show who was responsible.

Non-goals: tagging at row level, redaction, and any change to how Lumen Query generates SQL.

## 3. Options

### Option A: Manual tagging only

Dataset owners open each dataset in Driftwood Catalogue and tag the columns they judge to hold personal data. The catalogue provides the tag vocabulary, a bulk edit view and a history of changes.

This option is simple to build and easy to explain. Its weakness is effort. Owners of wide tables with hundreds of columns are unlikely to tag them carefully, and the result is likely to be patchy. Tags that are missing are invisible, so the catalogue would look more complete than it is.

### Option B: Pattern-based suggestions confirmed by dataset owners

The catalogue scans column names, sample values and profile statistics for patterns that usually indicate personal data, such as email formats, postal codes, national identifier shapes and date-of-birth ranges. It then proposes a tag for each likely column with a short reason. The dataset owner accepts, changes or rejects each suggestion. Nothing is tagged until an owner confirms it.

The scan runs on the profile data Driftwood Catalogue already collects, so it does not read raw rows outside the existing profiling permissions. Rejected suggestions are recorded so that the same column is not proposed again without a change in its profile.

This option has more moving parts. It needs a pattern library, a review queue and a way to show the reason for each suggestion. Suggestions will sometimes be wrong, and the design has to make it easy to reject them without fuss.

## 4. Trade-offs

| Concern | Option A: manual only | Option B: suggestions confirmed by owners |
|---|---|---|
| Effort for owners | High on wide tables | Lower, because owners review rather than search |
| Coverage | Depends on owner diligence | Higher, because columns are surfaced for review |
| Accuracy | Owner judgement only | Owner judgement, aided by patterns that can produce false positives |
| Build cost | Low | Moderate; pattern library and review queue |
| Accountability | Clear | Clear, provided confirmation is recorded against the owner |
| Risk of false confidence | Gaps are invisible | Suggestions are visible, so gaps are easier to spot |

A risk shared by both options is that owners treat confirmation as a formality. The review queue has to show the reason for each suggestion and the sample values behind it, so that confirming requires a look at the column rather than a reflex click.

## 5. Recommendation

We recommend Option B: pattern-based suggestions confirmed by dataset owners, rather than manual tagging only. Owners stay accountable while tagging effort drops. No tag is applied without an owner's confirmation, so the decision remains theirs and the audit trail names them. The patterns do the searching, which is the part that takes the most time on wide tables.

To manage the risk of false positives, the pattern library will start with a small set of well-understood patterns and will record how often owners reject each one. Patterns with high rejection rates will be reviewed before they are widened.

## 6. Next steps

- Agree the tag vocabulary with the data governance group.
- Build the pattern library and the suggestion review queue.
- Add personal data as a filter in search and as a required check in access request review.
- Run a pilot with a small set of datasets before enabling suggestions more widely.

Yusuf Hughes will lead the implementation. Emre Rahman approved this design.
