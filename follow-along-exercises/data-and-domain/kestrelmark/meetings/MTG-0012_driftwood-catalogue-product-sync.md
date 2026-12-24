---
id: MTG-0012
title: "Driftwood Catalogue product sync"
date: 2025-08-25
type: "product_sync"
product: "Driftwood Catalogue"
attendees:
  - "Lucas Sato (Product Manager, Driftwood Catalogue)"
  - "Emre Rahman (Engineering Manager, Driftwood Catalogue)"
  - "Yusuf Hughes (Senior Software Engineer, Driftwood Catalogue)"
  - "Camila Kelly (Software Engineer, Driftwood Catalogue)"
  - "Noah Chen (Staff Engineer, Driftwood Catalogue)"
  - "Chloe Walsh (Product Designer, Driftwood Catalogue)"
---
# Driftwood Catalogue product sync

2025-08-25

**Lucas Sato:** Morning all. Let's start with quick status updates, then get into data contracts, which is the main item today. Emre, you first.

**Emre Rahman:** Thanks, Lucas. The glossary work is progressing well. Term import from spreadsheets is working end to end in staging, and Yusuf has the bulk edit view mostly done. We still need to sort out how duplicate terms are merged, but that's scoped and we know what to do.

**Yusuf Hughes:** Right, the bulk edit view is nearly there. I'm working through the keyboard navigation and the error states now. I expect it to be ready for review later this week.

**Camila Kelly:** On the web app, I've finished the dataset owner panel and the access request flow is connected to the backend. I'm now fixing the lineage graph so it renders properly on smaller screens. Most of it works, but there are a few layout bugs I want to clear first.

**Chloe Walsh:** I reviewed the owner panel yesterday. The layout is clear, but the empty state needs more guidance text, so I've sent Camila some copy. I'll look at the lineage graph mockups again once the layout fixes are in.

**Noah Chen:** From the support side, we have 1 support ticket open. It's about a lineage view that doesn't load for a dataset with a very large number of upstream tables. I've looked at it and I think it's a query performance issue, not a rendering one. I'll write it up properly after this.

**Lucas Sato:** Good, thanks. Now data contracts. For anyone who hasn't read the proposal, the idea is that a data producer publishes an explicit contract for a dataset: schema, expected freshness, quality checks and an owner. Catalogue then shows whether each contract is being met. Customers have asked for this repeatedly, and two of the larger accounts have made it a condition of renewal discussions. So the demand is real.

**Noah Chen:** I agree the demand is real, but I want to be honest about the cost. Contracts need a validation step that reads from the warehouse, and that means we're taking on scheduling, credentials handling and failure notifications. Right now Catalogue mostly reads metadata. This would make it actively check data, which is a different kind of product.

**Yusuf Hughes:** And reliability is already a concern. The metadata sync has had two incidents this quarter where lineage went stale for hours. If we add contract checks on top of that sync without fixing the underlying queue, we'll make the stale data problem harder to spot, not easier.

**Camila Kelly:** I'd add that the schema part is quite contained. We could start with schema contracts only, which just compare declared columns and types against what the catalogue already holds. Freshness and quality checks could come later. That would give customers something useful sooner.

**Chloe Walsh:** From a design point of view, the risk is that contracts become a warning badge that everyone ignores. If the status isn't clear and tied to an owner, it won't change behaviour. I'd want to design the owner's view carefully before we commit to a date.

**Lucas Sato:** Those are fair points. My view is that the customer demand is strong enough that we shouldn't keep deferring this, but I also don't want us to take it on without the reliability fixes underneath. I think the right answer is to commit to the feature, and sequence the reliability work ahead of it so it doesn't land on a shaky base.

**Emre Rahman:** I'm comfortable with that, provided we size it properly first. I don't yet know whether schema-only is a few weeks or a whole quarter once you include the scheduling and notification work. I'd rather estimate before we promise anything externally.

**Lucas Sato:** Agreed. Let's record the outcome.

Decision: data contracts ships in Driftwood Catalogue 2.0.

**Lucas Sato:** Emre, can you take the sizing?

**Emre Rahman:** Yes. I'll break it down into schema checks, scheduling, notifications and the owner view, and include what reliability work needs to come first.

Action: Emre Rahman to estimate the engineering effort for data contracts by 10 September 2025.

**Lucas Sato:** Perfect. Thanks everyone. Next sync is the same time next week.
