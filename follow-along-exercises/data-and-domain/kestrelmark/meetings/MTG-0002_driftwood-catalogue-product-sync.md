---
id: MTG-0002
title: "Driftwood Catalogue product sync"
date: 2025-02-13
type: "product_sync"
product: "Driftwood Catalogue"
attendees:
  - "Lucas Sato (Product Manager, Driftwood Catalogue)"
  - "Emre Rahman (Engineering Manager, Driftwood Catalogue)"
  - "Yusuf Hughes (Senior Software Engineer, Driftwood Catalogue)"
  - "Noah Chen (Staff Engineer, Driftwood Catalogue)"
  - "Camila Kelly (Software Engineer, Driftwood Catalogue)"
  - "Chloe Walsh (Product Designer, Driftwood Catalogue)"
---
# Driftwood Catalogue product sync

13 February 2025

**Lucas Sato:** Morning all. Quick round of status first, then we'll get into the digest question. Emre, do you want to start with engineering?

**Emre Rahman:** Sure. The search index work is progressing. Yusuf has the new indexing path running against the staging catalogue, and the remaining work is mostly about handling renamed datasets so the lineage links don't go stale. Yusuf, anything blocking?

**Yusuf Hughes:** Nothing blocking. The main open question is how we backfill glossary terms into the index. I've written up a few options and I'll share them in the channel this afternoon.

**Noah Chen:** I'd like to see those before we commit. Backfilling everything in one pass could be heavy on the warehouse side, so batching by domain might be safer.

**Yusuf Hughes:** Agreed, I'll include that in the write-up.

**Emre Rahman:** On access requests, Camila has the approval flow working end to end in the test environment. Camila, where are you on the notification emails?

**Camila Kelly:** The templates are done. I'm wiring up reminders for requests that sit unapproved for too long. It should be ready for review later this week.

**Chloe Walsh:** I reviewed the request screens last week and left a few comments on the empty states. Nothing major. I'll check the revised version when it's up.

**Lucas Sato:** Good. Support queue, anything to flag?

**Emre Rahman:** 0 support tickets are open at the moment, so there's nothing urgent there.

**Lucas Sato:** Great. Now the main topic: weekly owner digests. The idea is a scheduled email to each dataset owner summarising access requests waiting on them, datasets with no recent review, and glossary terms pending approval. It's been on the list for a while, and several customers have asked for it directly. Thoughts?

**Chloe Walsh:** From a design point of view it's simple enough to mock up. The risk is that people get a digest they don't read, and then the emails feel like noise. I'd want to think about whether it should be a digest at all, or just a list inside the product.

**Camila Kelly:** The access request part is what I'd worry about. If the digest shows pending requests, we need to be sure the counts match what the approval flow shows, or people will lose trust fast. That's extra work on top of the reminders I'm building now.

**Noah Chen:** I'd put reliability ahead of this. The index backfill and the lineage fixes touch the same parts of the system a digest would read from. If we build digests on top of a shaky lineage graph, we'll end up fixing the digest instead of the data.

**Yusuf Hughes:** Agreed. The digest query would fan out across owners and datasets, so it needs the index to be stable first. I don't know the effort yet, which is why I can't say whether it fits this quarter.

**Emre Rahman:** Customer demand is real, though. Several accounts have raised it, and I don't want us to dismiss it just because it's inconvenient.

**Lucas Sato:** Fair point. The demand is there, but the reliability work has to land first, and we don't have a good estimate for the digest itself. I don't want to commit to a date we can't back up.

**Chloe Walsh:** So it's a question of sequencing rather than whether we do it.

**Lucas Sato:** Yes. Let's not call it cancelled. Let's park it properly.

**Emre Rahman:** Okay, that works for me.

Decision: weekly owner digests is postponed; the team will revisit it at the next quarterly planning.

**Lucas Sato:** Right, and I'll own getting the numbers together so the planning discussion has something concrete to work from.

Action: Lucas Sato to estimate the engineering effort for weekly owner digests by 25 February 2025.

**Lucas Sato:** Thanks, everyone. Yusuf, send the backfill options when you can. That's us.
