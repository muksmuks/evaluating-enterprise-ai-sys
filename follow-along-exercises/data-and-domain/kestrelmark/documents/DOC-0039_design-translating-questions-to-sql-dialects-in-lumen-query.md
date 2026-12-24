---
id: DOC-0039
title: "Design: Translating questions to SQL dialects in Lumen Query"
date: 2026-07-20
type: "design_doc"
product: "Lumen Query"
author: "Marek Reddy"
status: "draft"
---
# Design: Translating questions to SQL dialects in Lumen Query

**Author:** Marek Reddy
**Date:** 2026-07-20
**Status:** Draft. Not yet approved; open questions remain.
**Reviewer:** Oliver Costa

## 1. Context

Lumen Query lets business users ask questions of their data warehouse in plain language. It returns an answer along with the SQL it ran, so users can check the logic and analysts can reuse it. Today the translation step is a single prompt pipeline that assumes one target dialect. Each supported warehouse has its own quirks: quoting rules, date arithmetic, window function syntax, and the handling of nulls in ordering. The pipeline has been tuned against one warehouse, and results on the others have been inconsistent.

As we add warehouse support, the question of how to produce correct SQL for each dialect is becoming the main constraint on quality. This document looks at how we structure that translation step. It covers the design choice and how we evaluate changes to it. It is not a proposal to change the user-facing interface.

## 2. Goals

- Produce syntactically valid and semantically correct SQL for every supported warehouse.
- Keep the cost of adding a new warehouse low, both in engineering time and in evaluation effort.
- Make regressions visible before they reach users, with one measurable quality bar across all dialects.
- Keep the generated SQL readable, so the "show your SQL" feature remains useful.

## 3. Options

### Option A: one prompt per warehouse dialect

Each warehouse gets its own prompt template, examples and post-processing rules. The model writes SQL directly in the target dialect.

This is the simplest path to start with. Each prompt can carry dialect-specific examples and rules, and a fix for one warehouse cannot break another. The downside is that every prompt needs its own evaluation set, and the sets drift apart over time. A question that works well on one warehouse can quietly degrade on another, and we would have no single number that tells us whether the product is improving overall.

### Option B: a single intermediate query form, translated per dialect

The model produces a small, warehouse-neutral intermediate representation of the query: the tables, joins, filters, aggregations, ordering and limits. A deterministic compiler then renders that form into each warehouse's dialect. Dialect differences live in the compiler, where they can be unit tested, rather than in prompts.

This adds an extra layer and a new schema to maintain. The intermediate form must be expressive enough for the questions users actually ask, and it will need a clear fallback for anything it cannot represent. The compiler for each dialect is new code with its own bugs. In return, the model's task is the same regardless of the warehouse, and the quality of its reasoning is judged once.

## 4. Trade-offs

| Concern | Option A | Option B |
|---|---|---|
| Time to first working warehouse | Short | Longer; the schema and compiler come first |
| Cost of adding a warehouse | Write and tune a new prompt set | Write a compiler backend and its tests |
| Evaluation effort | Separate sets, drifting over time | Shared questions, checked per dialect |
| Dialect bugs | Hidden inside prompts, hard to isolate | Isolated in compiler tests |
| Expressiveness limit | Whatever the model can write | Limited by the intermediate schema |
| Explainability of SQL | Model's own style | Consistent style set by the compiler |

Option B is more work up front. Its main risk is that the intermediate form becomes a bottleneck for questions that need unusual constructs. We can mitigate this by keeping a narrow direct-SQL escape path, flagged in the response so users know it was used.

## 5. Recommendation

We recommend Option B: a single intermediate query form translated per dialect, rather than one prompt per warehouse dialect. The main reason is evaluation. With one intermediate form, one evaluation set can then cover every supported warehouse, so a change that helps one dialect and harms another shows up immediately. Dialect correctness becomes a property we test in the compiler, not something we estimate from sampled model output.

We will begin with the query fragments that cover most real questions: single-table selects, joins on declared keys, grouped aggregates, and date ranges. Anything outside that scope will use the escape path until the schema is extended. We will keep the existing prompt pipeline running in parallel for one warehouse, so we can compare results against a known baseline before switching.

## 6. Evaluation plan

The shared evaluation set will hold a fixed collection of natural-language questions, each with an expected result against reference data. For each supported warehouse, the set is run through the full pipeline and the returned rows are compared with the expected result, not the SQL text. This avoids penalising valid but differently written queries. We will also record how often the escape path is used, since a rising rate signals a gap in the intermediate form.

## 7. Open questions

- How much of the intermediate schema should be exposed to users, if any, for debugging?
- What is the right behaviour when a question needs a construct the schema cannot express: refuse, fall back, or ask a clarifying question?
- Should dialect compilers be owned by one team or distributed across the warehouse integrations?
- What threshold of escape-path use would make us reconsider the design?

These questions are unresolved and need input from Oliver Costa and the warehouse integration owners before this design moves beyond draft.
