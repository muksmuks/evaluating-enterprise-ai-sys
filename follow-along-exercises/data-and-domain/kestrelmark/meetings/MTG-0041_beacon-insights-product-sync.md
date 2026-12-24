---
id: MTG-0041
title: "Beacon Insights product sync"
date: 2026-12-07
type: "product_sync"
product: "Beacon Insights"
attendees:
  - "Grace Tran (Product Manager, Beacon Insights)"
  - "Meera Hughes (Engineering Manager, Beacon Insights)"
  - "Hiroshi Adeyemi (Senior Software Engineer, Beacon Insights)"
  - "Pierre Alvarez (Staff Engineer, Beacon Insights)"
  - "Amelia Alvarez (Software Engineer, Beacon Insights)"
  - "Zainab Thompson (Product Designer, Beacon Insights)"
---
# Beacon Insights product sync

Date: 2026-12-07

**Grace Tran:** Morning, everyone. Let's start with status. Meera, how is the report renderer going?

**Meera Hughes:** Good progress. The new renderer now handles scheduled reports end to end in staging. Pierre and Hiroshi are finishing the export path, and we expect it in internal testing next week.

**Pierre Alvarez:** The main risk is the PDF export with large tables. We have a fix in review, and I'd like a few more runs before we call it stable.

**Hiroshi Adeyemi:** Sharing work is also nearly there. Dashboard links respect the viewer's access rules now, which was the gap support kept raising.

**Grace Tran:** Good. Support, anything I need to know? Amelia, you were covering the queue.

**Amelia Alvarez:** Nothing urgent. We have zero support tickets open for Beacon Insights, so the queue is clear.

**Grace Tran:** Excellent. Right, the main item today is dashboard version history. Zainab, where are the designs?

**Zainab Thompson:** The core flow is ready. Users can see a list of saved versions, compare two of them side by side, and restore an earlier one. I've kept the restore action behind a confirmation step, because people have been caught out by accidental overwrites before.

**Meera Hughes:** Engineering can build it, but I want to be clear about the cost. Version storage touches the same metadata tables that the reliability work is changing. If we do both at once, we risk a long stabilisation period.

**Pierre Alvarez:** I agree with Meera. The reliability work fixes the scheduler lock contention that caused the failed refreshes last month. Adding version writes on top of that path before it's proven would make it harder to tell which change caused any new problem.

**Hiroshi Adeyemi:** I'd push back a little. Version history can be built behind a flag, so the write path stays off until the scheduler work lands. We don't need to wait for it entirely.

**Meera Hughes:** A flag helps, but it doesn't remove the shared tables. I'd still sequence it after the scheduler fix.

**Grace Tran:** Customer demand is the other side of this. Several accounts have asked for version history in renewal conversations, and the sales team keeps hearing it. I don't want us to ship something broadly before we know it holds up under real use.

**Zainab Thompson:** That's the argument for a smaller first release. If we limit access, we can watch how people use compare and restore, and fix the rough edges before everyone sees them.

**Amelia Alvarez:** From the testing side, a closed group would also make it much easier to collect feedback. I can set up the logging so we see which versions people restore and how often they use compare.

**Meera Hughes:** Fine with that, as long as the beta doesn't pull engineers off the scheduler work. Pierre and Hiroshi should keep that as the priority.

**Pierre Alvarez:** Agreed, provided the beta uses the flag and nothing in the shared tables changes until the scheduler fix is merged.

**Grace Tran:** Let's settle it. Here is the outcome.

Decision: dashboard version history goes to a closed beta with 8 customers before general availability.

**Grace Tran:** Zainab, Hiroshi, the flag design needs to be agreed before we pick customers. Meera, please confirm which scheduler milestones gate the beta.

**Meera Hughes:** I'll send the milestone list today.

**Grace Tran:** And the customer side. I'll own the announcement, and I'll write it up for the beta customers.

Action: Grace Tran to draft the customer announcement for dashboard version history by 28 December 2026.

**Grace Tran:** Thanks, everyone. That's everything from me. See you next week.
