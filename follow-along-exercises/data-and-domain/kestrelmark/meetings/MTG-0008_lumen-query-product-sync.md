---
id: MTG-0008
title: "Lumen Query product sync"
date: 2025-06-10
type: "product_sync"
product: "Lumen Query"
attendees:
  - "Leela Adeyemi (Product Manager, Lumen Query)"
  - "Oliver Costa (Engineering Manager, Lumen Query)"
  - "Marek Reddy (Software Engineer, Lumen Query)"
  - "Aiko Yilmaz (Senior Software Engineer, Lumen Query)"
  - "Vikram Bose (Staff Engineer, Lumen Query)"
  - "Lars Wang (Product Designer, Lumen Query)"
---
# Lumen Query product sync

10 June 2025

**Leela Adeyemi:** Morning, everyone. Let's keep this to thirty minutes. I'll start with status, then move to the main item, which is whether we pick up query history search next. Oliver, shall we start with engineering?

**Oliver Costa:** Sure. The conversation store work is progressing well. Vikram has the schema changes merged, and the remaining work is the migration tooling, which Marek is picking up this week. We're on track for the internal build at the end of the month.

**Marek Reddy:** That's right. The migration tooling is mostly written. I still need to test it against a copy of the staging data, but I don't expect surprises.

**Vikram Bose:** One thing to flag: the web app changes depend on the conversation store API being stable. I'd like to freeze that interface before Aiko starts on the front end, otherwise we'll be reworking components twice.

**Aiko Yilmaz:** Agreed. I've got the layout for the answer panel done, and I can start wiring it up once the API is frozen. I'm not blocked yet.

**Leela Adeyemi:** Good. And support?

**Lars Wang:** Support has zero open tickets on Lumen Query as of this morning, which is the first time I've seen that in a while. Nothing urgent from the design side either.

**Leela Adeyemi:** Great. Now the main item. Query history search has come up a lot in customer conversations. People want to find a query they ran last month without digging through their own notes. I'd like to talk through whether it's the right next thing, given the reliability work and what customers are asking for.

**Lars Wang:** From a design point of view, I think the need is real. When someone gets an answer and the SQL, they often want to tweak it later. Right now they have to copy it somewhere themselves. A search over past questions and their generated SQL would save a lot of effort. I have rough sketches, but I'd want to test them before we commit.

**Aiko Yilmaz:** My worry is scope. Search over history sounds simple until you think about permissions. A query that one team ran may touch tables another team can't see. We'd need to make sure search results respect the same access rules as the warehouse.

**Vikram Bose:** That's the crux, I think. We'd also need to decide how long to keep history and whether it's stored per user or per workspace. Those choices affect the storage design, and I'd rather not guess.

**Oliver Costa:** I'm concerned about the reliability work taking a back seat. We've still got a few open issues from the last release that affect answer accuracy. If we start a large feature now, those could slip again. I'd like to see the effort estimate before we decide.

**Marek Reddy:** I can help with the estimate, but I'd need Vikram's view on the storage model first. Without that, any number I give will be a guess.

**Leela Adeyemi:** Fair. I hear the case for waiting, but I also hear that customers are asking for this now. My suggestion is a middle path: we don't go straight to general availability. We run a closed beta first, so we learn how permissions and storage behave with real use, and we keep the reliability work on track.

**Oliver Costa:** A beta is much easier for me to support. If we keep it small, the risk to the rest of the team is limited.

**Aiko Yilmaz:** I'm happy with that as long as the beta group is chosen carefully, so we get a mix of workspace setups.

**Vikram Bose:** Agreed. A beta also gives us real data on how big the history gets, which answers the storage question better than any guess.

**Leela Adeyemi:** Let's record it. Decision: query history search goes to a closed beta with 10 customers before general availability.

**Leela Adeyemi:** Action: Leela Adeyemi to estimate the engineering effort for query history search by 23 June 2025. Oliver, Vikram and Marek, please send me the storage and reliability inputs by the Friday before so the estimate reflects them.

**Oliver Costa:** Will do.

**Leela Adeyemi:** Thanks, everyone. Same time next week.
