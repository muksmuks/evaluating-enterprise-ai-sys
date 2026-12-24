---
id: MTG-0040
title: "Driftwood Catalogue product sync"
date: 2026-11-30
type: "product_sync"
product: "Driftwood Catalogue"
attendees:
  - "Lucas Sato (Product Manager, Driftwood Catalogue)"
  - "Emre Rahman (Engineering Manager, Driftwood Catalogue)"
  - "Freya Costa (Software Engineer, Driftwood Catalogue)"
  - "Camila Kelly (Software Engineer, Driftwood Catalogue)"
  - "Liam Brennan (Staff Engineer, Driftwood Catalogue)"
  - "Chloe Walsh (Product Designer, Driftwood Catalogue)"
---
# Driftwood Catalogue product sync

2026-11-30

**Lucas Sato:** Morning, everyone. Quick status round first, then the main item, which is automatic tagging of personal data. Freya, do you want to start with access requests?

**Freya Costa:** Yes. The access request workflow is in good shape. Requesters can now see the owner of a dataset and the approval state without leaving the catalogue page. The remaining work is the notification step when an approver is out of office, and I expect that to be finished this week.

**Lucas Sato:** Good. Camila, metadata sync?

**Camila Kelly:** Sync is running nightly and the lineage links are holding up. We had one failure last week where a renamed column broke the glossary mapping, but Liam and I patched the matching logic and it hasn't recurred. I'd like another week of monitoring before we call it stable.

**Liam Brennan:** I'd support that. I looked at the logs and the fix is sound, but the sample is small.

**Lucas Sato:** Agreed. And support: we have zero open tickets on Driftwood right now, which is the best we've seen since launch. Thanks to whoever has been triaging the queue.

**Chloe Walsh:** That's the support team, and they've been good about flagging things to design early. I've got two small layout changes coming out of their feedback, nothing blocking.

**Lucas Sato:** Right, let's move on. The main topic is automatic tagging of personal data. Several customers have asked for it, mostly teams trying to meet internal review requirements for where personal data lives. I want to hear whether we should build it now, and how it sits against the reliability work Camila and Liam have been doing.

**Emre Rahman:** My concern is that we don't yet know the effort. The classifier we'd use is not something we've run against our own customers' metadata, so I'm not comfortable committing a date to the roadmap. Reliability is the bigger risk to the product today. If sync breaks, nothing else matters.

**Liam Brennan:** I'd push back slightly. The reliability work is almost done. Camila's monitoring period covers it. Tagging is a different kind of problem, and it's where the customer demand is. If we wait much longer, we lose the people who asked.

**Freya Costa:** The risk I see is false positives. If the tagger marks a column as personal data when it isn't, people will stop trusting the labels. That's worse than no tags at all.

**Chloe Walsh:** That's a design issue as much as a technical one. If we surface tags as suggestions that an owner confirms, the trust problem gets smaller, and the review burden stays manageable. I can sketch that flow quickly.

**Camila Kelly:** I like that. Confirmation before tags take effect also gives us a feedback signal to improve the model.

**Lucas Sato:** Let me try to pull this together. We have strong demand, a real trust risk around false positives, and an unknown engineering cost. I don't think we can make the general availability call yet, but we can learn from real use before committing to it.

**Emre Rahman:** That makes sense to me, as long as the scope is tight and we control who gets it.

**Lucas Sato:** Agreed. Let's record it.

Decision: automatic tagging of personal data goes to a closed beta with 20 customers before general availability.

**Lucas Sato:** Emre, the estimate is the next step. Can you own that?

**Emre Rahman:** Yes, I'll put together the effort estimate with the classifier options and the confirmation flow Chloe describes.

Action: Emre Rahman to estimate the engineering effort for automatic tagging of personal data by 8 December 2026.

**Lucas Sato:** Good. Chloe, please send your sketch to Emre and copy the group. Anything else before we close?

**Liam Brennan:** Only that the beta customer list should include a mix of large and small teams, so we don't only hear from the most experienced users.

**Lucas Sato:** Noted, I'll take that into the selection. Thanks, everyone.
