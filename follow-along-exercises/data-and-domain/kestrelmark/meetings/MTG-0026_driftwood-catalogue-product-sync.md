---
id: MTG-0026
title: "Driftwood Catalogue product sync"
date: 2026-04-09
type: "product_sync"
product: "Driftwood Catalogue"
attendees:
  - "Lucas Sato (Product Manager, Driftwood Catalogue)"
  - "Emre Rahman (Engineering Manager, Driftwood Catalogue)"
  - "Liam Brennan (Staff Engineer, Driftwood Catalogue)"
  - "Yusuf Hughes (Senior Software Engineer, Driftwood Catalogue)"
  - "Noah Chen (Staff Engineer, Driftwood Catalogue)"
  - "Chloe Walsh (Product Designer, Driftwood Catalogue)"
---
# Driftwood Catalogue product sync

2026-04-09

**Lucas Sato:** Morning, everyone. Let's start with status. Emre, how is the lineage parser going?

**Emre Rahman:** It's on track. Liam finished the column-level lineage pass for the warehouse connector last week, and we're now running it against the staging catalogue. So far it's matching the expected lineage for about nine in ten sampled datasets. The remaining gaps are mostly views built on views, which we're looking at now.

**Liam Brennan:** Yes, the nested views are the awkward part. The parser resolves them one level at a time, so long chains lose the upstream columns. I have a fix in review, and I'd expect it to clear testing this week.

**Lucas Sato:** Good. Noah, tagging?

**Noah Chen:** Tagging is mostly done. Glossary terms can now be attached to columns as well as tables, and the bulk-tagging screen is in beta with two internal teams. Feedback has been positive. The one open item is permissions on who can create new tags, which I'm discussing with the platform group.

**Yusuf Hughes:** Support is quiet, too. We have zero support tickets open for Driftwood Catalogue, so nothing is blocking us from that side.

**Lucas Sato:** Excellent. Right, the main item today is dataset popularity ranking. Chloe, you've done the first design pass?

**Chloe Walsh:** I have. The idea is that search results and the catalogue home page order datasets by how often they're queried, opened and bookmarked over the previous ninety days. Owners can see their own dataset's rank and the trend, but the ranking is read-only so nobody games it. I've put the mockups in the shared folder.

**Lucas Sato:** Thanks. I want to weigh this honestly against the other work. Customers keep asking for it, and three of the top accounts raised it in their last reviews. But I also don't want it to crowd out reliability work.

**Yusuf Hughes:** My concern is cost. Popularity needs usage events aggregated daily, and our current event pipeline already runs close to its budget. If we add this, we need to make sure the aggregation doesn't slow down lineage refreshes.

**Emre Rahman:** Agreed, but I don't think it's a large change. We can aggregate into a summary table with the existing job and reuse the warehouse connector credentials. Liam, does that clash with the lineage work?

**Liam Brennan:** It shouldn't. The lineage refresh reads from a different schema. The main risk is the ranking query being run on every page load, so it should be cached and recomputed on the daily job only.

**Noah Chen:** I'd also want a clear rule for datasets with few views. Otherwise a new, well-governed dataset sits at the bottom forever. Maybe we surface a "new" badge for the first few weeks.

**Chloe Walsh:** That's a reasonable addition. I can fold it into the mockups without much rework.

**Lucas Sato:** Right. Let me summarise what I'm hearing. Customer demand is real, the cost is manageable if we cache and aggregate daily, and the reliability work isn't blocked. Is anyone against shipping this?

**Yusuf Hughes:** No objection, provided the caching is in place before release.

**Liam Brennan:** Fine by me.

**Lucas Sato:** Then we're agreed.

Decision: dataset popularity ranking ships in Driftwood Catalogue 2.2.

**Lucas Sato:** Emre, can you own design sign-off? Chloe needs a clear owner for that.

**Emre Rahman:** Yes, I'll take it.

Action: Emre Rahman to confirm design sign-off for dataset popularity ranking by 27 April 2026.

**Lucas Sato:** Thanks, all. Same time next week.
