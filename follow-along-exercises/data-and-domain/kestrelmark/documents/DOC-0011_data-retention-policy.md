---
id: DOC-0011
title: "Data retention policy"
date: 2025-03-03
type: "policy"
author: "Kwame Demir"
status: "current"
---
# Data retention policy

**Document owner:** Kwame Demir
**Date:** 2025-03-03
**Applies to:** All Kestrelmark staff, contractors and systems that store company or customer data, across Bengaluru, Pune, London, Austin and Singapore

## 1. Purpose

This policy sets out how long Kestrelmark keeps the main types of business records and when they must be deleted or purged. It helps us meet our contractual commitments to customers, respect applicable privacy law, and avoid holding information we no longer need. Where this policy and a signed customer contract differ, the contract prevails for that customer, and the owner of this policy should be told so the difference can be recorded.

## 2. Scope

The policy covers:

- Customer support tickets raised through our helpdesk.
- Chat messages sent in company messaging channels, including direct messages.
- Meeting recordings and their automatically generated transcripts.
- Customer data held in our products and supporting environments, including data loaded into Lumen Query, Driftwood Catalogue and Beacon Insights for the purpose of providing the service.

It does not cover finance records, payroll or HR files, which are governed by their own schedules.

## 3. Retention periods

### 3.1 Support tickets

Support tickets are kept for 3 years from the date the ticket is closed. This allows us to answer follow-up questions from customers, investigate recurring faults and support audits.

### 3.2 Chat messages

Chat messages are kept for 2 years from the date they were sent. Individual staff should not use chat as a long-term store for decisions or documents. Anything that needs to be kept longer should be moved into the relevant ticket, document or product record.

### 3.3 Meeting recordings and transcripts

These two items have different periods:

- Meeting recordings are deleted after 90 days.
- Transcripts are kept for 2 years.

Recordings are deleted on schedule without exception, so anyone who needs a recording beyond 90 days must take their own notes or ask for a written summary to be filed before that point. Transcripts are treated as ordinary business records and follow the 2-year period.

### 3.4 Customer data

When a customer contract ends, all customer data must be purged within 30 days of the end of the contract. This applies to data in production systems, staging copies, and any extracts held for support or analysis. Where a customer has asked for an earlier deletion in writing, that request takes priority and must be actioned by the owning team.

## 4. Responsibilities

**Policy owner (Kwame Demir)** maintains this document, reviews it at least once a year, and approves any exceptions.

**Engineering and platform teams** configure automated deletion and purge jobs for each system and confirm to the policy owner that they are running.

**Account managers and contract administrators** notify the platform team when a contract ends, so the purge clock can be started.

**All staff** must not copy regulated or customer data into personal storage, and must raise any retention question with the policy owner before deleting or keeping records in doubt.

## 5. Legal holds

If Kestrelmark is notified of a legal claim, regulatory inquiry or internal investigation, the relevant records must be preserved regardless of this policy. The policy owner will issue a written hold notice listing the affected records. Deletion of held records is suspended until the hold is released in writing.

## 6. Exceptions

Exceptions to this policy need written approval from the policy owner. Each exception must state the records affected, the reason, and the date on which it will be reviewed. Exceptions are reviewed at each annual review.

## 7. Monitoring and review

Each team reports on retention jobs at the monthly operations review. Failed or skipped deletions are logged and fixed as a priority. This policy will be reviewed by the policy owner by 2026-03-03, or sooner if the law, a major customer contract or our systems change in a way that affects these periods.
