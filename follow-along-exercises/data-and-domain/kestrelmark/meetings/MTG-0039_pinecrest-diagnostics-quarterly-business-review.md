---
id: MTG-0039
title: "Pinecrest Diagnostics quarterly business review"
date: 2026-11-11
type: "customer_qbr"
customer: "Pinecrest Diagnostics"
attendees:
  - "Jun Reddy (Customer Success Manager, Customer Success)"
  - "Zoya Fraser (Account Executive, Sales)"
  - "Aditya Kowalski (Analytics Lead, Pinecrest Diagnostics)"
---
# Pinecrest Diagnostics quarterly business review

2026-11-11

**Jun Reddy:** Good morning, Aditya, and thanks for making time. Zoya is joining us from the sales side, so we can cover commercial points as well as the usual adoption review. Shall we start with how Driftwood Catalogue has been used across your analytics team this quarter?

**Aditya Kowalski:** Yes, please. Adoption has grown steadily. More of the analysts now search the catalogue before they build a new extract, which was the main reason we bought it. The glossary is getting used too, though some of the clinical terms still have two competing definitions and we need to sort those out.

**Jun Reddy:** That's useful to hear. We can run a glossary clean-up session with your data stewards before the year end. Could you send me the terms you're unsure about, so I can bring the right people from our side?

**Aditya Kowalski:** I will. The bigger issue is lineage. When a source table changes upstream, the downstream lineage graph can lag behind for a day or more. Two of our analysts raised tickets about it, and they were confused about which reports were affected.

**Jun Reddy:** I'm sorry that's been frustrating. I'd like to get the detail from those tickets and check whether the lag is in the ingestion schedule or in how we refresh the graph. Once we know, I'll come back to you with a plan and a date, not a guess.

**Zoya Fraser:** Before we go further, I want to say that the adoption picture is a good story for Pinecrest Diagnostics. You've moved from a pilot group to most of the analytics team in a short time. That's why I wanted to talk about expansion today.

**Aditya Kowalski:** That's the next step we're considering. The finance and operations teams have asked for access as well, and they have their own governance rules. We need to be sure the access request workflow can handle more approvers without becoming slow.

**Jun Reddy:** The access request workflow is one of the areas we've been strengthening. Let's make sure the approval routing works for your structure. Zoya, can you talk through what expansion would look like commercially?

**Zoya Fraser:** Yes. Based on what we've discussed, we agree to expand Driftwood Catalogue to 150 seats from 11 December 2026. Aditya, I'll send the order form and the revised schedule to you this week, and I'll copy Jun so onboarding can start straight away.

**Aditya Kowalski:** That works for us. I'd like to raise one more point on the roadmap. Our data platform team is moving some of its storage to Apache Iceberg. We need Apache Iceberg support in Driftwood Catalogue so that tables in that format show up with their lineage and owners, the same as everything else. Without it, we'd be maintaining a parallel list.

**Jun Reddy:** Understood, and that's a fair request. I can't promise a delivery date in this meeting, but I will take it to the product team with your use case and your timeline. I'll come back to you with what they say and whether it can sit on the roadmap for the coming quarters.

**Aditya Kowalski:** Thank you. Please include the lineage lag issue in that conversation too, since the two are connected.

**Jun Reddy:** Agreed. I'll write both up as a single note, with the tickets attached, and share it with you and Zoya by the end of next week.

**Zoya Fraser:** Perfect. I think we have clear actions on both sides. Aditya, is there anything you'd like us to check before the expansion starts?

**Aditya Kowalski:** Mainly that the new seats are provisioned in groups, so that finance and operations can be onboarded in stages. We don't want to open everything on the same day.

**Jun Reddy:** That's straightforward. I'll build the onboarding plan in stages and confirm it with you before 11 December.

**Aditya Kowalski:** Good. Thank you both. I think this has been a productive review.

**Jun Reddy:** Thank you, Aditya. Let's pick the next review date once Zoya has sent the order form.
