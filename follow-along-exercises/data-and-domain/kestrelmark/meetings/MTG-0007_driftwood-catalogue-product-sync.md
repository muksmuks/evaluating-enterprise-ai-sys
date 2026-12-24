---
id: MTG-0007
title: "Driftwood Catalogue product sync"
date: 2025-06-03
type: "product_sync"
product: "Driftwood Catalogue"
attendees:
  - "Lucas Sato (Product Manager, Driftwood Catalogue)"
  - "Emre Rahman (Engineering Manager, Driftwood Catalogue)"
  - "Jack Chen (Senior Software Engineer, Driftwood Catalogue)"
  - "Yusuf Hughes (Senior Software Engineer, Driftwood Catalogue)"
  - "Liam Brennan (Staff Engineer, Driftwood Catalogue)"
  - "Chloe Walsh (Product Designer, Driftwood Catalogue)"
---
# Driftwood Catalogue product sync

2025-06-03

**Lucas Sato:** Morning, everyone. Let's start with status. Emre, how is tagging going?

**Emre Rahman:** Tagging is in good shape. The bulk tag editor is merged and Jack's been testing it against the staging catalogue. We found two edge cases with nested glossary terms, which are fixed now.

**Jack Chen:** Yes, both fixed. The remaining work is the permissions check on bulk actions, and I expect that to land by the end of the week.

**Yusuf Hughes:** On the glossary side, the term import is working for CSV and the review queue is wired up. I still need to finish the audit trail for term changes.

**Liam Brennan:** One thing on that audit trail. Make sure it records who approved a change, not just who made it. Auditors will ask for that first.

**Yusuf Hughes:** Agreed, I'll include approver identity in the record.

**Lucas Sato:** Good. Support, anything I should know about?

**Chloe Walsh:** One support ticket is open. A customer cannot find a dataset after renaming its owner group. It looks like a search index refresh issue, and Jack has a look at it already.

**Jack Chen:** I've reproduced it. The index isn't updated when ownership changes. I'll have a fix ready for review tomorrow.

**Lucas Sato:** Thanks. Right, the main item today is glossary approvals. We've had requests from three larger customers and it keeps coming up in feedback. I want to decide whether it goes into the next release.

**Chloe Walsh:** From the design side, the approval flow is ready for review. Users can request approval, owners can accept or reject with a comment, and the term shows its status in the catalogue. I've tested it with five people from the data team and the feedback was positive.

**Emre Rahman:** My concern is reliability. We still have the search refresh problem and the tagging permissions work. If we add glossary approvals on top of that, we're spreading the team thin. I'd want to protect the time for the reliability fixes.

**Liam Brennan:** I'd push back a little. The reliability work matters, but most of it is internal. The search issue is one ticket. Customers asking for glossary approvals is a clearer signal, and it's the feature that stops people from asking us the same questions every week.

**Jack Chen:** The approval flow touches the same permissions code as the bulk tagging. If we ship it now, we'll have two changes going into that module at once. That's manageable but it adds risk.

**Yusuf Hughes:** The audit trail is close to done, so the backend side is not the blocker. The risk is more about testing the approver logic across the permission model.

**Lucas Sato:** So the question is whether we can carry the reliability work and the approval flow together without cutting corners on either. Emre, is that realistic?

**Emre Rahman:** If the search fix goes out first, and Jack and Yusuf split the permissions testing, yes. I'd want a clear cut-off for the search fix so it doesn't slip.

**Chloe Walsh:** I'm comfortable with that. The design is stable, so I'm not expecting late changes to the flow.

**Liam Brennan:** I think we should commit to it. Customers are waiting for it and we have the design and most of the backend ready.

**Lucas Sato:** Okay. Let me summarise. The search fix goes first, tomorrow for review. Glossary approvals goes in with the permissions testing split between Jack and Yusuf. Emre, please confirm the cut-off for the search fix by Thursday.

**Emre Rahman:** Will do.

Decision: glossary approvals ships in Driftwood Catalogue 1.7.

Action: Lucas Sato to draft the customer announcement for glossary approvals by 20 June 2025.

**Lucas Sato:** Good. Thanks, everyone. Same time next week.
