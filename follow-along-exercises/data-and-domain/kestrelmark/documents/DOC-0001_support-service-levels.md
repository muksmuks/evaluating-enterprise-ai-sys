---
id: DOC-0001
title: "Support service levels"
date: 2025-01-10
type: "policy"
author: "Diego Deshpande"
status: "current"
---
# Support service levels

**Document owner:** Diego Deshpande
**Date:** 2025-01-10
**Applies to:** Support, Customer Success and Engineering on-call staff

## 1. Purpose

This policy sets out the first-response targets Kestrelmark support teams work to for Lumen Query, Driftwood Catalogue and Beacon Insights. It defines each severity level so that tickets are classified the same way across our offices in Bengaluru, Pune, London, Austin and Singapore.

A first-response target is the maximum time between a customer raising a ticket and a named support engineer posting a substantive reply. An automated acknowledgement does not count as a first response.

## 2. Severity levels

Every ticket is assigned one severity level when it is opened. The support engineer may change it after reading the report, and the change must be recorded on the ticket with a reason.

**S1 (critical):** The product is unavailable to all users of an account, or data shown to users is materially wrong in a way that could lead to a wrong business decision. No workaround exists.

**S2 (high):** A core function is failing for a significant group of users, such as scheduled reports not running, metric alerts not firing, or Lumen Query returning errors for a whole team. A workaround may exist but is slow or risky.

**S3 (medium):** A function is degraded or a defect has a workaround that users can accept for now. Examples include a dashboard filter that behaves incorrectly for some users or a catalogue lineage view that omits one source.

**S4 (low):** A question, a feature request, a cosmetic fault or a documentation gap. Nothing is blocked.

When a ticket could sit between two levels, assign the higher one and review it after the first reply.

## 3. First-response targets

Targets depend on the customer's plan. Each target runs from the time the ticket is received.

| Severity | Enterprise | Growth | Starter |
|----------|-----------|--------|---------|
| S1 | 30 minutes | 1 hour | 4 hours |
| S2 | 2 hours | 4 hours | 1 working day |
| S3 | 8 hours | 1 working day | 2 working days |
| S4 | 2 working days | 3 working days | 5 working days |

"Working day" has the meaning given in the customer's order form. Where the order form does not define it, the support team uses Monday to Friday, excluding public holidays in the country of the customer's contracting entity.

## 4. Measuring and reporting

The support operations lead reports first-response performance each month, broken down by plan, severity and office. A ticket that misses its target is flagged in the report with the reason recorded by the engineer who owned it. Repeated misses for the same reason go to the team lead for review.

Targets are measured on business hours only where the plan and severity table says "working day". For S1 and S2 tickets on Enterprise and Growth, targets run continuously, including weekends and public holidays, and are covered by the on-call rota.

## 5. Handover between offices

Tickets follow the sun. When a ticket is not resolved by the end of the office's working day, the owning engineer writes a handover note with the current status, the customer's latest message and the next step. The receiving office takes over the first-response clock only if the ticket has not yet received a substantive reply; otherwise the clock continues from the original time.

## 6. Exceptions and changes

Any exception to these targets for an individual customer must be agreed in writing and recorded in the customer's account record. Exceptions do not change the severity definitions in this document.

Changes to targets or severity definitions require approval from Diego Deshpande and a note to the support teams before they take effect. Each change is recorded in the change log at the end of this policy.

## 7. Change log

| Date | Change | Approved by |
|------|--------|-------------|
| 2025-01-10 | First issue of this policy | Diego Deshpande |
