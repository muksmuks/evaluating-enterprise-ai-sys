---
id: MTG-0019
title: "Driftwood Catalogue product sync"
date: 2025-11-06
type: "product_sync"
product: "Driftwood Catalogue"
attendees:
  - "Lucas Sato (Product Manager, Driftwood Catalogue)"
  - "Emre Rahman (Engineering Manager, Driftwood Catalogue)"
  - "Jack Chen (Senior Software Engineer, Driftwood Catalogue)"
  - "Noah Chen (Staff Engineer, Driftwood Catalogue)"
  - "Camila Kelly (Software Engineer, Driftwood Catalogue)"
  - "Chloe Walsh (Product Designer, Driftwood Catalogue)"
---
# Driftwood Catalogue product sync

2025-11-06

**Lucas Sato:** Morning, everyone. Thanks for making it. Let's start with status, then move to the Apache Iceberg question, which is the main item today. Emre, do you want to go first?

**Emre Rahman:** Sure. The lineage parser is progressing well. Noah has finished the column-level pass for the SQL dialects we support, and the remaining work is the edge cases around nested subqueries. We're on track for the internal test milestone at the end of the month. Access requests are also moving. The approval workflow is in review, and Camila has been wiring up the audit trail.

**Camila Kelly:** That's right. The audit entries now record who approved a request and when, and the reviewer can see the dataset owner beside the request. I still need to add the expiry handling for time-limited grants, but that's a day or two of work.

**Noah Chen:** One thing to flag on the parser. The nested subquery work is taking longer than I expected because some warehouse dialects handle aliases differently inside correlated subqueries. I'm not worried yet, but I wouldn't promise a firm date until I've run the full regression set.

**Lucas Sato:** Understood. Jack, anything from the support side that engineering needs to know about?

**Jack Chen:** Only one support ticket is open at the moment, and it's a question about how lineage is displayed for views built on top of other views. It isn't a bug as far as I can tell, but the display is confusing, so Chloe and I should look at it together.

**Chloe Walsh:** Yes, I've seen it. The graph gets very crowded once a view depends on several other views. I've got some ideas for collapsing intermediate nodes by default. I'll share a sketch later this week.

**Lucas Sato:** Good. Now the main item. We've had several enterprise prospects ask whether Driftwood Catalogue can register and track Apache Iceberg tables. Three of those conversations are at a stage where the answer affects whether they go ahead, so I want to decide whether this goes on the roadmap for the next release.

**Noah Chen:** From an engineering point of view, the main concern is that Iceberg metadata is more structured than what we currently ingest. We'd need to read snapshots and manifests, and map partition specs onto our dataset model. It's doable, but it's not a small job, and it touches the ingestion path that the lineage parser relies on.

**Jack Chen:** I'd add that reliability is the real cost here. Our ingestion has had a few intermittent failures on large catalogues over the last quarter. If we take on a new table format now, there's a risk we spread ourselves thinner and those failures get worse.

**Emre Rahman:** I agree that reliability has to come first. But I don't think the two are strictly in competition. If we scope the Iceberg work to read-only registration, with no write paths and no attempt to handle every table option, the surface area is much smaller. The reliability fixes can run alongside it, as long as Noah and Jack aren't both pulled onto the same code.

**Camila Kelly:** From the front end side, the Iceberg tables would show up in the same catalogue views as everything else, so there's not much new UI, provided the partition information is shown clearly. I'd want Chloe to confirm how that should look before I start.

**Chloe Walsh:** I can do that. The main design question is how to show partition specs without overwhelming someone who just wants to find a table and see its owner. I'd keep the detail behind a secondary panel.

**Lucas Sato:** Right. So the customer demand is real, the reliability concern is real, and the scope is what we control. I think the answer is to commit to Iceberg support in the next release, scoped to read-only registration, with the reliability work staying on its own track.

**Emre Rahman:** I'm comfortable with that, provided we don't promise write support or any performance targets at this stage.

**Noah Chen:** Agreed. That scope is one I can size properly.

**Lucas Sato:** Good. Here's where we've landed.

Decision: Apache Iceberg support ships in Driftwood Catalogue 2.1.

Action: Lucas Sato to estimate the engineering effort for Apache Iceberg support by 24 November 2025.

**Lucas Sato:** Noah, Emre, I'd like the estimate to cover the read-only scope we just described, and to call out anything that would need to change in the ingestion path. Chloe, please send the partition panel sketch to Camila and Noah once you have it.

**Chloe Walsh:** Will do.

**Lucas Sato:** Thanks, everyone. That covers today. Next sync is the same time next week.
