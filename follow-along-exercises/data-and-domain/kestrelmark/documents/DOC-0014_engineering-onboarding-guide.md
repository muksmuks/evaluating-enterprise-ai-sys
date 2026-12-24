---
id: DOC-0014
title: "Engineering onboarding guide"
date: 2025-05-05
type: "policy"
author: "Isla Larsen"
status: "current"
---
# Engineering onboarding guide

**Document owner:** Isla Larsen
**Date:** 2025-05-05
**Applies to:** All new engineering joiners at Kestrelmark, in Bengaluru, Pune, London, Austin and Singapore

## 1. Purpose

This policy sets out what new engineers at Kestrelmark can expect in their first weeks, who to contact for help, and when they take on production responsibilities. It covers engineers working on Lumen Query, Driftwood Catalogue and Beacon Insights. Managers should share it with new starters before their first day.

## 2. Scope

The guide applies to every engineer who joins the company, whatever their location or product team. Where a local office has additional requirements, the local requirements apply alongside this policy and do not replace it.

## 3. First week

In the first week, new engineers focus on getting access and a working environment in place. Two people are the named points of contact:

- **Kavya Demir** is the contact for development environments. Questions about local setup, container images, database seeds, or failing builds go to Kavya first.
- **Ingrid Adeyemi** is the contact for access and security keys. Requests for repository permissions, warehouse credentials, single sign-on enrolment and hardware security keys go to Ingrid.

New engineers should not wait for a scheduled session to raise a blocker. If a problem stops you working, message the relevant contact directly and say what you have already tried.

Each new engineer should also read the product overview for the team they are joining and attend the team's standing meetings during the week.

## 4. First two weeks: a small change

Within the first two weeks, every new engineer must ship one small change to production. The change should be low risk and easy to review. Typical examples include:

- correcting a documentation page or a misleading error message;
- adding a missing test case;
- fixing a small defect that the team has already triaged.

The engineer's buddy, assigned by their line manager, reviews the change. The purpose of this milestone is to learn the release process end to end, not to deliver a feature. Work that touches authentication, billing or data deletion must not be used as the first change.

## 5. Joining the on-call rotation

Engineers join the on-call rotation only after they have completed **three months** in the company. The waiting period lets engineers learn the systems, runbooks and escalation paths before they take pages.

Before joining the rotation, an engineer must:

1. complete the incident response training module;
2. shadow at least two on-call shifts with an experienced engineer;
3. confirm with their line manager that they are ready.

The line manager makes the final decision and records it in the team's rota file. An engineer who is not yet on the rotation may still be asked to help during a major incident, but they are not the primary responder.

## 6. Access and security

All access follows the principle of least privilege. Engineers request only the access their role needs. Ingrid Adeyemi reviews requests and approves them against the team's access matrix. Shared accounts are not permitted. Lost or compromised security keys must be reported to Ingrid immediately, so that they can be revoked.

## 7. Responsibilities

**New engineers** must complete the onboarding checklist, ask for help early, and keep their access requests current.

**Line managers** must assign a buddy, schedule the first-change review, and decide when an engineer joins the on-call rotation.

**Kavya Demir and Ingrid Adeyemi** must respond to first-week requests within one working day and keep the onboarding checklist up to date.

## 8. Review

Isla Larsen owns this policy and reviews it when onboarding processes change. Questions or suggested amendments should go to Isla Larsen, who will log them and update the document in the shared engineering handbook.
