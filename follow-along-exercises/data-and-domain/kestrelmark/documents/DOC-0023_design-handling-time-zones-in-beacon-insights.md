---
id: DOC-0023
title: "Design: Handling time zones in Beacon Insights"
date: 2025-10-01
type: "design_doc"
product: "Beacon Insights"
author: "Arjun Mensah"
status: "approved"
---
# Design: Handling time zones in Beacon Insights

**Author:** Arjun Mensah
**Date:** 2025-10-01
**Status:** Approved
**Approved by:** Meera Hughes

## Context

Beacon Insights lets customers build scheduled reports and metric alerts. A schedule such as "send the weekly revenue summary every Monday at 08:00" has to fire at the right moment for the person who set it up. Our customers are spread across Bengaluru, Pune, London, Austin and Singapore, and many of them work with colleagues in other regions, so a single account can contain schedules that belong to several time zones.

At present, schedules store a local wall-clock time and a time zone name, and the scheduler converts that into a run time each time it looks for due work. This has caused three kinds of problem. First, when clocks change for daylight saving, schedules set in regions that observe it can run an hour early or late for the first few days after the change, and support tickets have followed each transition. Second, the next-run preview shown in the interface sometimes disagrees with the time the scheduler actually uses, because the two code paths resolve ambiguous local times differently. Third, audit logs record run times in the viewer's local zone, which makes it hard to line up a run with an upstream data load.

This document compares two ways to fix this and recommends one.

## Goals

- A schedule fires at the intended local time, including across daylight-saving transitions.
- The interface preview and the scheduler use the same calculation.
- Stored times are unambiguous and easy to compare in logs and audit records.
- The change does not require customers to recreate existing schedules by hand.

## Option A: Storing local times

Under this option we keep the current model. Each schedule stores a local time, a time zone identifier from the IANA database, and a recurrence rule. The scheduler computes the next run on demand using the time zone rules at that moment.

This is the smaller change. The data model stays as it is, and existing schedules need no migration. The weakness is that the same stored value can map to zero or two real instants on transition days, so the scheduler needs explicit rules for skipped and repeated hours. Those rules must also agree with the preview code. Audit records would still need converting for anyone comparing them with systems that work in UTC.

## Option B: Storing UTC with an explicit offset

Under this option each schedule stores its next run as a UTC instant, together with the offset that applied when it was calculated and the time zone identifier it was derived from. The scheduler works on the UTC instant. After each run, it calculates the following occurrence from the recurrence rule and the time zone, and stores the new UTC instant.

This takes more work. A migration has to compute the next UTC instant for every active schedule, and the recurrence logic moves into a single shared function that both the scheduler and the preview call. The benefit is that the scheduler compares plain instants, audit logs are unambiguous, and the stored offset makes it obvious when a rule has shifted.

## Trade-offs

| Concern | Option A: local times | Option B: UTC with offset |
|---|---|---|
| Migration effort | None for the data model | One-off backfill of active schedules |
| Daylight-saving handling | Needs explicit rules for gaps and overlaps | Handled once, in the shared calculation |
| Preview and scheduler agreement | Two code paths must be kept in step | One code path |
| Audit and log clarity | Requires conversion | Stored in UTC, with the offset alongside |
| Risk during rollout | Low | Moderate, mitigated by a dual-run period |

Option A is cheaper now but leaves the root cause in place. Option B costs more up front and removes the class of bug we keep seeing.

## Recommendation

We recommend storing UTC with an explicit offset rather than storing local times. The key reason is that daylight-saving changes no longer shift schedules. A schedule's next run is a fixed instant, so a clock change in one region cannot move it, and the recurrence calculation runs once, in one place, when the previous run completes.

To limit risk, the migration will run in shadow mode for two weeks. During that period the scheduler will compute both the old and new run times for each schedule and log any mismatch, but it will only act on the old value. Any schedule whose two values disagree will be listed for review before cutover. Customers will see no change in how they define schedules.

## Open questions

- Should the offset be stored at each run or only when a schedule is created? Storing it at each run is more accurate for audit but adds a column to the run history table.
- How should schedules that were created during a daylight-saving gap be presented to the user? The proposal is to show the adjusted time with a short note.

Arjun Mensah will lead the implementation, with the shadow-mode comparison reported to Meera Hughes before the cutover is scheduled.
