---
id: MTG-0020
title: "Lumen Query product sync"
date: 2025-12-01
type: "product_sync"
product: "Lumen Query"
attendees:
  - "Leela Adeyemi (Product Manager, Lumen Query)"
  - "Oliver Costa (Engineering Manager, Lumen Query)"
  - "Nisha Okafor (Staff Engineer, Lumen Query)"
  - "Kabir Evans (Software Engineer, Lumen Query)"
  - "Mei Morgan (Senior Software Engineer, Lumen Query)"
  - "Lars Wang (Product Designer, Lumen Query)"
---
# Lumen Query product sync

1 December 2025

**Leela Adeyemi:** Morning all. Let's start with status. Nisha, where are we on the result cache?

**Nisha Okafor:** The result cache is in review now. Mei has the invalidation logic working for the common cases, but we still need to handle the case where the underlying table changes mid-query. That's the part I'm least happy with, so I'd like another pair of eyes on it this week.

**Mei Morgan:** I can take that. The rest of the cache tests pass locally, so I'm fairly confident about the happy path.

**Kabir Evans:** On the dialect layer, I've finished the mappings for the two warehouses we support most. The third is still rough. Date arithmetic differs quite a lot, so I've parked the edge cases in a list rather than guessing.

**Oliver Costa:** Good. Kabir, please keep that list in the team doc so Lars and Leela can see what the gaps look like from the user side.

**Lars Wang:** Will do. On the support side, is there anything open I should know about?

**Leela Adeyemi:** There are 0 support tickets open at the moment, which is the best it has been in a while. Let's move on to fiscal calendar support, since that's the main item today.

**Leela Adeyemi:** Customers keep asking for it. Several of the larger accounts have fiscal years that don't line up with the calendar year, and right now they rebuild their own period mappings every time they ask a question. That's a lot of friction for something that should be simple.

**Nisha Okafor:** I'm supportive of the feature, but I want to be honest about the cost. Adding fiscal calendars touches the query planner and the cache keys. If we get the cache wrong, people will see answers for the wrong period, and that's a much worse failure than a missing feature.

**Mei Morgan:** That's my worry too. The reliability work on the cache is already queued. If we pull fiscal calendars in now, that slips, and I'd rather not trade a stable cache for a feature with rough edges.

**Lars Wang:** From the design side, the risk is in the question phrasing. If someone asks for "last quarter" and their company's quarter starts in July, the answer has to say which calendar it used. Otherwise people will trust a number they shouldn't. I'd want the answer to show the period boundaries every time.

**Kabir Evans:** The dialect work overlaps here too. Two of the warehouses store fiscal metadata differently, so I'd expect some of the mapping to be hand-written at first.

**Oliver Costa:** So we have three things pulling against each other: customer demand, the cache reliability work, and the design risk around period labels. I don't think we should ship this to everyone at once. A closed beta lets us check the period labelling against real questions before it's in front of the whole base.

**Leela Adeyemi:** I agree with that. How many beta customers do we need to learn something useful without spreading ourselves too thin?

**Oliver Costa:** Around fifteen is enough to cover a spread of fiscal year starts and warehouses. We can choose them with the account team so we get a good mix.

**Leela Adeyemi:** Then I'll record that as the outcome.

Decision: fiscal calendar support goes to a closed beta with 15 customers before general availability.

**Leela Adeyemi:** Oliver, can you take the announcement? We need it out to the beta group before the holidays start to get in the way.

**Oliver Costa:** Yes. I'll draft the customer announcement and share it with you.

Action: Oliver Costa to draft the customer announcement for fiscal calendar support by 22 December 2025.

**Nisha Okafor:** I'll keep the cache review moving so the planner changes don't land on top of it.

**Leela Adeyemi:** Thanks, everyone. Same time next week.
