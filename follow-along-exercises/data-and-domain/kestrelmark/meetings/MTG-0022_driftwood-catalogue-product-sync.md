---
id: MTG-0022
title: "Driftwood Catalogue product sync"
date: 2025-12-24
type: "product_sync"
product: "Driftwood Catalogue"
attendees:
  - "Lucas Sato (Product Manager, Driftwood Catalogue)"
  - "Emre Rahman (Engineering Manager, Driftwood Catalogue)"
  - "Liam Brennan (Staff Engineer, Driftwood Catalogue)"
  - "Jack Chen (Senior Software Engineer, Driftwood Catalogue)"
  - "Noah Chen (Staff Engineer, Driftwood Catalogue)"
  - "Chloe Walsh (Product Designer, Driftwood Catalogue)"
---
# Driftwood Catalogue product sync

Date: 2025-12-24

**Lucas Sato:** Morning all. Thanks for making it, it's the last sync before the holidays so let's keep this tight. Emre, do you want to start with engineering?

**Emre Rahman:** Sure. The access request work is moving. Liam has the approval routing back-end in review, and Jack has picked up the notification side. We're on track for what we committed to in November, with no blockers that need escalating.

**Liam Brennan:** One caveat. The approval routing depends on the group membership sync, and that's still a bit flaky on retries. I've got a fix in progress but I'd rather not promise a date until it's merged and run against the staging data for a few days.

**Jack Chen:** Tagging is in better shape. The bulk tagging endpoint is done and the UI for it is in review. I'd like another pass on the empty states before we ship, but that's a small amount of work.

**Chloe Walsh:** I've looked at those empty states. I'll send you the revised copy this afternoon, Jack, so it's not blocking you.

**Lucas Sato:** Great. Support queue?

**Emre Rahman:** Zero support tickets open on Driftwood right now, which is the first time that's been true since the summer. Mostly quiet, which is nice for the holiday period.

**Lucas Sato:** Good. Right, the main item today is the self-service access request workflow. Right now, when someone wants access to a dataset, they raise a request and an owner approves it by hand. Customers keep asking whether they can approve requests without going through us, and two of the larger accounts have said it's a blocker for their rollout. I want to decide whether this goes on the roadmap for the next cycle.

**Noah Chen:** I'm wary of that. Our reliability work is already behind. The approval routing Liam mentioned is the same code path a self-service flow would use. If we build self-service on top of it before the retry issues are fixed, we'll be debugging two things at once in front of customers.

**Liam Brennan:** Agreed, though I think the retry fix is nearly done. Once that lands, the core routing is sound. The open question is what the self-service part adds on top: policy checks, audit entries, and what happens when an owner is away.

**Chloe Walsh:** From the design side, the risk is that people treat self-service as "no approval needed". The flow has to make it obvious who is approving what, and owners need a simple way to revoke. I don't think we can skip that step to make the timeline work.

**Jack Chen:** I can build the policy checks, but I'd want Liam or Noah to review the audit model first. I don't want to invent a second source of truth for who has access.

**Emre Rahman:** That's reasonable. I'm not against it, but I'd rather we test it with real users before we commit to a full release. The audit and revocation parts are exactly the sort of thing that looks fine in a demo and then breaks with real owners.

**Lucas Sato:** That's a fair point. The customer demand is real, and I don't want us to ignore it, but I also don't want to ship something we can't stand behind. Would a small group of customers, using it before we open it up, help?

**Noah Chen:** Yes, if the group is small enough that we can watch every request and respond quickly when something goes wrong.

**Lucas Sato:** Let's settle it then.

Decision: a self-service access request workflow goes to a closed beta with 8 customers before general availability.

**Lucas Sato:** Good. I'll own the announcement. Chloe, can you review the wording with me before it goes out?

**Chloe Walsh:** Yes, I'll look at it as soon as you have a draft.

Action: Lucas Sato to draft the customer announcement for a self-service access request workflow by 14 January 2026.

**Lucas Sato:** Anything else before we go? No? Right, thanks everyone, have a good break.

**Emre Rahman:** You too. Happy holidays.
