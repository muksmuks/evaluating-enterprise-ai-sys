---
id: MTG-0028
title: "Harbourline Insurance quarterly business review"
date: 2026-05-11
type: "customer_qbr"
customer: "Harbourline Insurance"
attendees:
  - "Aarav Evans (Customer Success Manager, Customer Success)"
  - "Siddharth Brennan (Account Executive, Sales)"
  - "Zofia Kowalski (Head of Data, Harbourline Insurance)"
---
# Harbourline Insurance quarterly business review

2026-05-11

**Aarav Evans:** Thanks everyone for making time. Zofia, I'd like to start with adoption, then go through the two issues you raised before the call, and finish with the roadmap. Siddharth is here to talk about commercial terms at the end. Does that work for you?

**Zofia Kowalski:** Yes, that works. Let's start with adoption, because that's where I think the story is good.

**Aarav Evans:** It is. Over the quarter, the number of people in your team who ran at least one question in Lumen Query each week went up steadily. The people who use it most are the analysts in claims operations. They've started using it for the questions they used to send to the data team, things like open claims by region and average settlement time by product line.

**Zofia Kowalski:** Right, and that's exactly the reason we bought it. The data team was spending a lot of its week answering ad hoc questions. Some of that has moved to the business, which is what we wanted. What I'd like to understand better is how much people trust the answers.

**Aarav Evans:** That's a fair question, and it leads into the first pain point. Every answer comes back with the SQL it ran, so people can check the logic. Several of your analysts have told us they do check it, which is good, but it also means they spot differences between Lumen Query and the figures in your existing reports. Usually the cause is that more than one table holds what looks like the same policy count.

**Zofia Kowalski:** Yes. We have three policy tables that overlap, and only one of them is the official source for regulatory reporting. People don't know which one to pick, and Lumen Query has no way of knowing either. That's the real problem.

**Siddharth Brennan:** Can I ask what would fix that for you? Is it a question of labelling the tables, or does it need something more?

**Zofia Kowalski:** Labelling would help, but it isn't enough on its own. We need a way to define what "active policy" means once, centrally, and have every answer use that definition. Otherwise we're relying on each analyst to write the right filter.

**Aarav Evans:** That's useful, and it's the second pain point as well. Sometimes an analyst asks a question that needs a join across three or four tables, and they can't write the join themselves. Then they go back to the data team, which is the exact thing you were trying to avoid.

**Zofia Kowalski:** Exactly. Which brings me to what I really want to talk about. I'd like to ask for semantic layer support in Lumen Query. If we could define business terms such as active policy, written premium and loss ratio once, and have the tool use those definitions, I think most of our pain would go away.

**Aarav Evans:** Thank you for being specific. I'll take that to the product team and be clear about why it matters to you: consistent definitions, and fewer questions routed back to your data team. I can't promise a delivery date today, but I can tell you I'll come back to you with what the team says.

**Zofia Kowalski:** I'd appreciate that. I'd also like to know whether it will work with the catalogue. Our glossary already has these terms defined, and it would be wasteful to define them twice.

**Aarav Evans:** I'll include that in the note to product. You're right that the glossary in Driftwood Catalogue should be the place those definitions come from, so the same terms appear in both places.

**Siddharth Brennan:** Let me turn to commercial terms. Based on the adoption you've described, we'd like to propose expanding Lumen Query to 25 seats from 10 June 2026. Would that match how you expect the rollout to go?

**Zofia Kowalski:** Yes, I think so. The analysts who've been waiting for access are in the next cohort, and 25 seats covers them. I'd want to confirm that the new seats come with the same support arrangements we have now.

**Siddharth Brennan:** They do. Nothing changes on the support side. I'll send the order form this week so your procurement team has time to review it before 10 June.

**Zofia Kowalski:** Good. Then I think we're aligned.

**Aarav Evans:** Agreed. To summarise: adoption is growing, we've logged the two pain points, semantic layer support is on the list for the product team, and the seat expansion starts on 10 June. I'll send the notes and the follow-up on semantic layer support by the end of next week.

**Zofia Kowalski:** Thank you, Aarav. Siddharth, thanks as well.

**Siddharth Brennan:** Thanks, Zofia. Speak again in August.
