---
id: MTG-0024
title: "Lumen Query product sync"
date: 2026-03-09
type: "product_sync"
product: "Lumen Query"
attendees:
  - "Leela Adeyemi (Product Manager, Lumen Query)"
  - "Oliver Costa (Engineering Manager, Lumen Query)"
  - "Marek Reddy (Software Engineer, Lumen Query)"
  - "Aiko Yilmaz (Senior Software Engineer, Lumen Query)"
  - "Kabir Evans (Software Engineer, Lumen Query)"
  - "Lars Wang (Product Designer, Lumen Query)"
---
# Lumen Query product sync

Date: 9 March 2026

**Leela Adeyemi:** Morning, everyone. Let's do quick status first, then get into saved questions. Oliver, how's the web app going?

**Oliver Costa:** The web app is on track for the internal beta. Marek has the results pane working end to end, and Kabir is part way through the export controls. We still need to tidy the error states before anyone outside the team sees it.

**Marek Reddy:** The results pane handles large result sets now, but the SQL preview still re-renders more than it should. I'm chasing that today.

**Kabir Evans:** Export is fine for CSV. Excel is the awkward one, mainly because of how we format dates. I should have a first version by the end of the week.

**Aiko Yilmaz:** On the conversation store, the migration is done for new sessions. Older sessions are still read from the old table, and I'm writing a backfill job. Nothing is blocked.

**Lars Wang:** Good. From design, the new error states are ready for review. I'll share the file after this.

**Leela Adeyemi:** Support update: we have two tickets open. Both are about answers that look right but use the wrong filter on a date field. Aiko, can you take a look at whether that's the query generation or the schema mapping?

**Aiko Yilmaz:** Yes, I'll pick those up this afternoon.

**Leela Adeyemi:** Right, saved questions. We've had more requests for this than anything else in the last quarter. People ask the same question every Monday and want to pin it. I'd like to talk through whether we commit to it for the next release.

**Lars Wang:** From a design point of view it's straightforward to sketch, but I'm worried about where it sits. Users would expect a saved question to refresh, and then we're into scheduling and stale results, which is a bigger job than it looks.

**Oliver Costa:** That's my worry too. The reliability work is still open. The date filter problem and the conversation store backfill both touch the same query path. If we add saved questions on top of that now, we'll be debugging two things at once.

**Kabir Evans:** I'd push back a little. If we only save the question text and the generated SQL, and re-run on open, the refresh problem is much smaller. We don't need scheduling for a first version.

**Marek Reddy:** Re-running on open means the answer can change if the underlying data has changed, and that's exactly what the support tickets are about. Users will think the tool is wrong if the same saved question returns different filters.

**Aiko Yilmaz:** Marek's right. We'd need to store the exact SQL and show when it was last run. That's manageable, but it's not free.

**Leela Adeyemi:** So the trade-off is clear. Customer demand is high, reliability is still shaky, and the engineering cost is not yet known. I don't want to commit to a scope we haven't sized.

**Oliver Costa:** Agreed. I'd rather know the real effort before we promise it, and I'd like it estimated against the reliability work so we can see both together.

**Leela Adeyemi:** Let's record it. Decision and action below.

Decision: saved questions ships in Lumen Query 4.0.

Action: Oliver Costa to estimate the engineering effort for saved questions by 17 March 2026.

**Leela Adeyemi:** Thanks, all. Lars, please send the error state file. Aiko, let me know what you find on the tickets. Next sync same time next week.
