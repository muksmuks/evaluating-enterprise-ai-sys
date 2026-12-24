---
id: MTG-0034
title: "Driftwood Catalogue product sync"
date: 2026-07-14
type: "product_sync"
product: "Driftwood Catalogue"
attendees:
  - "Lucas Sato (Product Manager, Driftwood Catalogue)"
  - "Emre Rahman (Engineering Manager, Driftwood Catalogue)"
  - "Yusuf Hughes (Senior Software Engineer, Driftwood Catalogue)"
  - "Jack Chen (Senior Software Engineer, Driftwood Catalogue)"
  - "Liam Brennan (Staff Engineer, Driftwood Catalogue)"
  - "Chloe Walsh (Product Designer, Driftwood Catalogue)"
---
# Driftwood Catalogue product sync

2026-07-14

**Lucas Sato:** Morning, everyone. Let's start with quick updates, then move to column-level lineage, which is the main item today. Emre, you're first.

**Emre Rahman:** Thanks, Lucas. The lineage parser rework is progressing. Yusuf has finished the SQL dialect handling for the two warehouses we support most, and the remaining work is edge cases in nested subqueries. We're on track for the internal test build next week. Tagging is also moving. Jack merged the bulk-tagging endpoint yesterday.

**Yusuf Hughes:** Yes, and the bulk tagging is covered by tests now. The only open item on my side is the retry logic for large glossary imports, which I expect to finish this week.

**Jack Chen:** I can confirm the tagging endpoint is working against the staging catalogue. Nothing blocking from my side.

**Liam Brennan:** On the support side, we have zero open tickets for Driftwood Catalogue as of this morning. That's the first time in a while, so it's worth noting.

**Lucas Sato:** Good to hear. Let's move on. Column-level lineage has come up in three customer calls this month, so I want to decide whether it goes into the next cycle. Chloe, do you want to take us through the design side first?

**Chloe Walsh:** Sure. The design is mostly done for the lineage view at table level. For column-level, we'd need a separate panel that shows how a single column flows through transformations. I've sketched two options. The first is a side panel that opens from the column header. The second is an inline expansion in the existing lineage graph. The inline option is cleaner but gets crowded on wide tables, so I'd lean towards the panel.

**Emre Rahman:** The engineering cost is real. Column-level lineage depends on the parser output being exact, and that's the same parser we're still hardening. If we build the column view now, we'd be building on something that still has known gaps in nested subqueries. That could mean wrong lineage shown to users, which is worse than no lineage.

**Yusuf Hughes:** I agree with Emre. I'd estimate the column-level work at several weeks once the parser is stable, and the parser isn't stable yet.

**Jack Chen:** I'd push back a little. Customers are asking for it, and some of them have compliance reviews that need column-level answers. If we wait too long, they'll look at other tools. But I accept that a wrong answer is a bigger problem than a missing feature.

**Liam Brennan:** From a reliability standpoint, I'd prioritise finishing the parser and the test coverage first. We have the reliability backlog that affects every customer today. Column-level lineage would help a subset of them.

**Lucas Sato:** That's useful. So the trade-off is clear. Demand is real, but the parser isn't ready, and reliability issues affect more customers now. Is there anything that would change that view?

**Emre Rahman:** Only if the parser passes the nested subquery tests with no known gaps. We're not there yet.

**Lucas Sato:** Right. I'm going to make the call. Let's record it.

Decision: column-level lineage is postponed; the team will revisit it at the next quarterly planning.

**Lucas Sato:** Customers who have asked for it still need to hear from us, so we should tell them what's happening. I'll take that.

Action: Lucas Sato to draft the customer announcement for column-level lineage by 3 August 2026.

**Chloe Walsh:** Can I keep the panel design in the drafts folder so we're ready when it comes back?

**Lucas Sato:** Yes, please. Emre, can you send the parser status to the group before quarterly planning, so we have current numbers?

**Emre Rahman:** Will do.

**Lucas Sato:** Thanks, everyone. That's all for today.
