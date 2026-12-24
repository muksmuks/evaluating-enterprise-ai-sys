---
id: MTG-0001
title: "Lumen Query product sync"
date: 2025-01-20
type: "product_sync"
product: "Lumen Query"
attendees:
  - "Leela Adeyemi (Product Manager, Lumen Query)"
  - "Oliver Costa (Engineering Manager, Lumen Query)"
  - "Vikram Bose (Staff Engineer, Lumen Query)"
  - "Mei Morgan (Senior Software Engineer, Lumen Query)"
  - "Nisha Okafor (Staff Engineer, Lumen Query)"
  - "Lars Wang (Product Designer, Lumen Query)"
---
# Lumen Query product sync

Date: 2025-01-20

**Leela Adeyemi:** Morning all. Let's keep this to about half an hour. Oliver, would you start with engineering?

**Oliver Costa:** Sure. The SQL planner work is moving well. Vikram has the join ordering changes in review, and we expect them merged later this week. We're still seeing some edge cases with nested subqueries, but nothing that blocks the next milestone.

**Vikram Bose:** That's right. The main risk is the test coverage for window functions. I've asked Mei to pair with me on those tests tomorrow, so we should have a clearer picture by Wednesday.

**Mei Morgan:** Yes, I'll be there. On the answer composer side, I've finished the first pass at the sentence templates for aggregated results. The explanations read much better now, though the wording still needs a review from Lars.

**Lars Wang:** I'll look at those this afternoon. I'd like to check how the SQL preview appears alongside the answer, because users have told us they want to see the query before they trust the number.

**Nisha Okafor:** On support, there is one open support ticket. It's a question about why a filter on a date column returned no rows in one customer's workspace. I think it's a timezone setting issue, and I'm checking with the customer today.

**Leela Adeyemi:** Thanks, Nisha. Let's keep an eye on that one. Now, the main item for today is admin usage reports. We've had a few requests from customer administrators who want to see who is asking questions, how often, and which datasets they touch. I'd like us to weigh that against the reliability work and what customers are asking for right now.

**Oliver Costa:** My concern is capacity. The reliability work on query timeouts is already behind schedule. If we take on admin usage reports this quarter, that slips further. Vikram, how big is the reporting piece?

**Vikram Bose:** It's not huge in isolation, but it touches the query logging path, which is the same code we're hardening for timeouts. If we build reporting on top of the current logs, we'd probably need to rework it once the logging changes land. I'd rather sequence it after the reliability work.

**Nisha Okafor:** I agree on sequencing, but I'd push back a little on the demand side. Three of our larger accounts have raised this in the last month. If we keep saying not yet, they'll start looking at what other tools offer.

**Mei Morgan:** Could we give them a simple export first? A CSV of query counts per user would cover most of what they've asked for, and it wouldn't need the full reporting screens.

**Vikram Bose:** That's possible, but we'd still need to decide what counts as a query for the logs. Is it every run, or only successful ones? That needs an agreed definition before anyone builds it.

**Lars Wang:** From the design side, I haven't started on the screens, so there's no design debt yet. I can sketch a rough layout, but I don't think we should commit to a full design until we know what the data looks like.

**Leela Adeyemi:** Okay, I'm hearing that the reliability work has to come first, the demand is real, and the data definition is unresolved. I don't want to rush this. Lars, I'll ask you to confirm the design direction with me before we commit to anything.

**Oliver Costa:** That makes sense. I'd also like Vikram to write up the logging dependency so we can see exactly what has to land first.

**Leela Adeyemi:** Agreed. Let me state the outcome clearly for the notes.

Decision: admin usage reports is postponed; the team will revisit it at the next quarterly planning.

Action: Leela Adeyemi to confirm design sign-off for admin usage reports by 30 January 2025.

**Leela Adeyemi:** Lars, that means we need to confirm design sign-off for admin usage reports by 30 January 2025, even though the build is postponed. That lets us move quickly when planning comes round.

**Lars Wang:** Understood. I'll send over the rough layout and the open questions before then.

**Nisha Okafor:** I'll tell the three accounts that it's on the roadmap for review and share the export idea as something we're considering.

**Leela Adeyemi:** Good. Thanks, everyone. Let's pick up the logging definition in Thursday's engineering sync.
