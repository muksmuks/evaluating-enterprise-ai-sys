---
id: MTG-0032
title: "Lumen Query product sync"
date: 2026-06-08
type: "product_sync"
product: "Lumen Query"
attendees:
  - "Leela Adeyemi (Product Manager, Lumen Query)"
  - "Oliver Costa (Engineering Manager, Lumen Query)"
  - "Mei Morgan (Senior Software Engineer, Lumen Query)"
  - "Vikram Bose (Staff Engineer, Lumen Query)"
  - "Marek Reddy (Software Engineer, Lumen Query)"
  - "Lars Wang (Product Designer, Lumen Query)"
---
# Lumen Query product sync

8 June 2026

**Leela Adeyemi:** Morning, all. Let's keep this to half an hour. Oliver, do you want to start with engineering?

**Oliver Costa:** Sure. The connector work is on track. The Snowflake-style warehouse connector is in review, and Marek has the retry handling merged. We're still waiting on test credentials for the staging environment, so that's the main blocker. Otherwise nothing is on fire.

**Marek Reddy:** Retry handling is merged and passing. I've added a timeout setting for long-running queries, but I haven't tested it against the slowest warehouse yet. That's next on my list.

**Mei Morgan:** On the answer composer, I've got the first pass of SQL explanations working. Users can see each step the query took. The formatting for multi-table joins is still rough, and I want Vikram to look at the join logic before we call it done.

**Vikram Bose:** I'll review it this week. My main concern is that the composer doesn't silently drop a filter when the question is ambiguous. We should have a test for that before anything goes wider.

**Leela Adeyemi:** Good. Support, quickly. We have 1 support tickets open, and both are about permission errors on shared datasets. Nothing about answers. Lars, you wanted to raise the chat idea.

**Lars Wang:** Yes. Customers keep asking whether they can get answers in team chat rather than opening Lumen Query. I've put together a rough mock-up of a chat message that shows the answer, the SQL that ran, and a button to open the full result. It's simple, and it reuses the composer output, so the extra build work is mostly the integration itself.

**Oliver Costa:** My worry is reliability. If we add chat delivery now, we're adding another surface where a failed query has to be handled, and we still have the retry and timeout work half finished. I'd prefer we finish the connector hardening first.

**Vikram Bose:** I agree with Oliver on the timing, but I don't think it has to be either/or. The chat integration only needs to send results that have already succeeded. If the composer returns an error, the message just doesn't post. That keeps the risk fairly contained.

**Mei Morgan:** That works for me, provided the SQL is always attached. If someone gets an answer in chat with no way to check how it was produced, we'll have a trust problem very quickly.

**Lars Wang:** Agreed. The SQL is part of the design, not an optional extra. I'd want it visible in every message.

**Marek Reddy:** From the engineering side, the integration is small. The bigger cost is permissions. Chat delivery has to respect the same dataset access rules as the web app, or we'd be leaking results to people who shouldn't see them. I can take that on once the timeout work is finished.

**Leela Adeyemi:** Let me summarise. Customer demand for answers in team chat is clear and it's the most requested change this quarter. Reliability concerns are real, but Vikram's point about only posting successful results reduces the risk. Permissions and visible SQL are non-negotiable. Oliver, are you comfortable with that scope?

**Oliver Costa:** Yes, as long as the connector work keeps its place in the sprint and we don't pull engineers off it.

**Leela Adeyemi:** Agreed. Here is where we've landed.

Decision: answers in team chat ships in Lumen Query 4.0.

Action: Leela Adeyemi to write the rollout plan for answers in team chat by 26 June 2026.

**Leela Adeyemi:** The rollout plan should cover the permission model, the SQL display, and how we handle failed queries. Lars, please review it with me before it goes to the group. Thanks, everyone.

**Lars Wang:** Sounds good.

**Vikram Bose:** Thanks.
