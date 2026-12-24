---
id: MTG-0031
title: "Incident review: Stream full results for CSV downloads"
date: 2026-06-02
type: "incident_review"
product: "Lumen Query"
attendees:
  - "Oliver Costa (Engineering Manager, Lumen Query)"
  - "Marek Reddy (Software Engineer, Lumen Query)"
  - "Harry Kim (Support Engineer, Support)"
  - "Diego Deshpande (Head of Support, Support)"
---
# Incident review: Stream full results for CSV downloads

2026-06-02

**Oliver Costa:** Thanks everyone for joining. This is a blameless review of the S1 issue in Lumen Query 3.2, where CSV downloads stopped at 10,000 rows. It was reported in TKT-0140. Marek, can you take us through what happened?

**Marek Reddy:** Yes. When a user downloaded a result as CSV, the export read from the preview buffer. That buffer holds the first 10,000 rows so the results table renders quickly. So the download used the preview buffer instead of the full result, and anything beyond row 10,000 was silently dropped. The file looked complete, which is why it was not caught straight away.

**Harry Kim:** From the support side, that made it hard to spot. Customers opened the file, saw valid data and assumed it was the whole result set. The first sign was usually someone reconciling totals against the warehouse and finding a gap.

**Diego Deshpande:** How many customers were affected?

**Harry Kim:** 6 customers reported it through the ticket queue. We think others may have exported large results without noticing, so we have asked the team to check the export logs for the affected period.

**Oliver Costa:** Marek, what was the timeline on the engineering side?

**Marek Reddy:** The change that introduced the problem went in with 3.2. The export path was refactored to share code with the preview, and the test suite only checked small result sets, so it passed. Once Harry sent the reproduction, I confirmed it within the hour. The fix is lumen-query#44, which changes the export to stream from the full result in batches. It is going into Lumen Query 4.0.

**Diego Deshpande:** Does that mean customers on 3.2 have no workaround until 4.0?

**Harry Kim:** There is a workaround. Users can export from the query history panel, which goes through a different path. We have written that up, but it is clumsy, so I would rather we were clear with customers that the proper fix is coming in 4.0.

**Oliver Costa:** Agreed. Let's agree the follow-ups. First, we need a test that exports a result set well above 10,000 rows and checks the row count. Marek, can you add that to the export suite before lumen-query#44 merges?

**Marek Reddy:** Yes, I can have it in place this week.

**Oliver Costa:** Second, Harry, can you write a short note for the support team on how to identify and contact the affected customers, and confirm with each of them once 4.0 is out?

**Harry Kim:** I can do that. I will also check whether we can flag large exports in the support tooling so we see them earlier.

**Diego Deshpande:** Good. Third, I would like us to review whether preview and export should ever share a data path again. That is a design question, so I will own it and bring a proposal to the next engineering sync.

**Oliver Costa:** That works. Let's record those three: Marek on the regression test, Harry on the customer note and the support flag, and Diego on the design review. Anything else before we close?

**Marek Reddy:** Only that the export logs check should happen before we tell the six customers the fix is coming, so we are not guessing about the scope.

**Oliver Costa:** Fair point. Harry, please fold that into your note. Thanks, all. We will circulate the actions in writing after this.
