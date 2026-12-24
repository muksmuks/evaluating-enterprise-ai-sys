---
id: DOC-0013
title: "On-call handbook"
date: 2025-04-07
type: "policy"
author: "Isla Larsen"
status: "current"
---
# On-call handbook

**Document owner:** Isla Larsen
**Date:** 2025-04-07
**Applies to:** All engineering staff on the Lumen Query, Driftwood Catalogue and Beacon Insights rotations
**Offices covered:** Bengaluru, Pune, London, Austin and Singapore

## 1. Purpose

This handbook sets out how Kestrelmark runs engineering on-call. It defines who responds to production pages, how quickly they must act, how escalation works, and what happens after a serious incident. Its aim is to make sure customer-facing problems are picked up quickly, that responsibility is clear at every hour, and that we learn from failures without looking for someone to blame.

## 2. Rotation structure

- Each on-call rotation lasts **one week**.
- Handovers take place on Mondays at **10:00 IST**. The outgoing engineer briefs the incoming engineer before the handover time has passed.
- Rotations are published in the shared on-call calendar at least two weeks ahead. Swaps must be agreed by both engineers and recorded in the calendar before the swap takes effect.
- The primary on-call engineer is the first responder for all pages across the three products. A secondary engineer is named on each rotation for cover when the primary is unavailable.

Handover notes should cover open incidents, any change freezes in force, known noisy alerts, and any follow-up work due during the coming week.

## 3. Responding to pages

When a page arrives, the on-call engineer must:

1. Acknowledge the page in the paging tool.
2. Assess whether customers are affected, using the service dashboards.
3. Open an incident channel for anything that is more than a single-user nuisance.
4. Post a short status update at least every 30 minutes until the incident is resolved or handed over.

Pages must be acknowledged within **15 minutes**. If a page is not acknowledged within that time, it escalates automatically to the engineering manager on duty, who will either respond directly or reassign the page to another engineer. Engineers who know they will be unreachable for any part of their rotation must arrange cover in advance. Being in a meeting, travelling or asleep is not an excuse for an unacknowledged page.

## 4. Severity levels

- **S1:** A full outage or data loss affecting customers, or a security exposure requiring immediate action.
- **S2:** A significant degradation affecting many customers, or a core feature unavailable for a subset of them.
- **S3:** A minor fault with a workaround, or an alert that needs attention during working hours.

If you are unsure of the severity, treat the incident as the higher level and downgrade it once you have more information. Changing severity is recorded in the incident channel with a reason.

## 5. Blameless reviews

Every S1 incident receives a blameless review. The review must be completed and circulated within **5 working days** of the incident being resolved. The review should:

- Set out a clear timeline of events, using facts rather than assumptions.
- Describe what was known at each point and why decisions were made.
- Identify contributing factors, including tooling, process and documentation gaps.
- Propose specific follow-up actions, each with a named owner.

Reviews are blameless by design. They must not name individuals as the cause of an incident. People involved may be asked to explain their reasoning, but the purpose is always to improve systems and processes, not to assign fault.

## 6. Support for on-call engineers

On-call work is demanding and we expect it to be recognised. Engineers who handle a significant out-of-hours incident may take time back in line with the policy for their office. Managers should check in with anyone who has been paged repeatedly during a rotation. Persistent alert noise is a defect; report it through the normal engineering backlog so that it can be fixed.

## 7. Review of this handbook

This handbook is reviewed each quarter by the engineering leadership team. Feedback from on-call engineers is welcome at any time and should be sent to Isla Larsen.
