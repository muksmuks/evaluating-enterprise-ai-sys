---
id: MTG-0016
title: "Incident review: Notify owners when a dataset is deprecated"
date: 2025-10-29
type: "incident_review"
product: "Driftwood Catalogue"
attendees:
  - "Emre Rahman (Engineering Manager, Driftwood Catalogue)"
  - "Camila Kelly (Software Engineer, Driftwood Catalogue)"
  - "Sneha Liu (Support Engineer, Support)"
  - "Diego Deshpande (Head of Support, Support)"
---
# Incident review: Notify owners when a dataset is deprecated

Date: 2025-10-29

**Emre Rahman:** Thanks for joining, everyone. This is a blameless review of the S1 issue in Driftwood Catalogue 1.7, where dataset owners were not notified when a dataset was deprecated. Sneha reported it through TKT-0077, so I'll hand over to her first to walk through what support saw.

**Sneha Liu:** Thanks, Emre. The first report came in from a customer who had deprecated a reporting table and expected the listed owners to get an email. Nobody did. A second customer raised the same thing the following day, and by the time we'd triaged it, we'd confirmed 3 customers affected. Each of them had owners who were unaware the dataset was going away, so some downstream dashboards were still pointing at it.

**Diego Deshpande:** From the support side, the impact was mostly trust. Customers assumed the notification was working because the feature has existed for a while. Once we knew it was broken, the question became how long it had been silent, and that's still hard to answer cleanly.

**Camila Kelly:** I looked at the root cause with Emre. The deprecation action writes to the catalogue and updates the dataset status correctly. What it doesn't do is emit the event that the notification service listens for. So the deprecation event was never published to the notification service, and nothing downstream could know it had happened. The status change looked fine in the UI, which is why nobody caught it in testing.

**Emre Rahman:** That's the important point for the write-up. Our tests checked the status field and never checked that the event was emitted. So the gap was in what we verified, not in one engineer's change. I'd like the review to focus on that.

**Diego Deshpande:** Agreed. For support, the practical question is what we tell the three customers and when they can expect the fix.

**Camila Kelly:** The fix is driftwood-catalogue#21. It adds the publish step for deprecation and a test that asserts the event is emitted. It's ready for review and will ship in Driftwood Catalogue 2.0. I'd suggest we don't promise a date until it's merged and we've run it against a staging copy of a customer dataset.

**Emre Rahman:** Good. Let's agree the follow-ups now. First, Camila, can you add an event-emission check to the deprecation tests and any other lifecycle action that changes dataset state, so this class of gap is covered?

**Camila Kelly:** Yes, I'll own that. I'll include the list of lifecycle actions in the same pull request as driftwood-catalogue#21 or a follow-up to it.

**Emre Rahman:** Second, Sneha, support needs a way to find out quickly whether a customer was affected by a missed notification. Could you draft a short triage guide for TKT-0077-style reports?

**Sneha Liu:** Yes, I'll write that and share it with the support team before the 2.0 release notes go out.

**Diego Deshpande:** Third, I'd like a note to the three affected customers explaining what happened and what we're changing. Sneha and I can draft it together, and I'll sign off.

**Emre Rahman:** Sounds right. So the actions are: Camila on the tests and event checks, Sneha on the triage guide, and Diego with Sneha on the customer communication. Anything else before we close?

**Camila Kelly:** Only that we should check whether any other deprecations happened during 1.7 without an event. I can run that query against the event log.

**Emre Rahman:** Please do, and report back in the team channel. Thanks, everyone.
