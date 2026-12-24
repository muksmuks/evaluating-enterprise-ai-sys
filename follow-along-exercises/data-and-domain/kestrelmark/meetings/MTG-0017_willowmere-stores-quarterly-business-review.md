---
id: MTG-0017
title: "Willowmere Stores quarterly business review"
date: 2025-11-03
type: "customer_qbr"
customer: "Willowmere Stores"
attendees:
  - "Jun Reddy (Customer Success Manager, Customer Success)"
  - "Zoya Fraser (Account Executive, Sales)"
  - "Ifeoma Sharma (Head of Data, Willowmere Stores)"
---
# Willowmere Stores quarterly business review

2025-11-03

**Jun Reddy:** Good morning, Ifeoma, and thanks for making time. Zoya and I wanted to walk through how Driftwood Catalogue has been going at Willowmere Stores since the last review, look at a couple of pain points, and then talk about what's next on the roadmap. Shall we start with adoption?

**Ifeoma Sharma:** Yes, please. From our side, adoption has been good in the data team, but it's patchy elsewhere. The merchandising analysts have taken to it quickly. Finance is still mostly using the spreadsheets they had before.

**Zoya Fraser:** That matches what we're seeing in the usage reports. The searches from merchandising are steady, and the glossary terms they've added are being picked up by other teams. Finance logins are lower, which is why we wanted to look at it together rather than assume it will sort itself out.

**Ifeoma Sharma:** Right. I think part of it is that Finance want to see their own datasets in there before they bother. They've got a month-end close that eats their time, so nobody has had the space to load their sources.

**Jun Reddy:** That's useful to know. If it helps, we can run a short session with their team where we load two or three of their key tables together and set up owners, so they see their own data before they're asked to do anything else with it.

**Ifeoma Sharma:** That would help. Let's pencil that in after close, not during it.

**Jun Reddy:** Agreed. Now, the pain points. You raised lineage gaps for some of the pipelines feeding the pricing datasets. Where has that got to?

**Ifeoma Sharma:** Partly fixed. The lineage for the main pricing tables is complete now, which was the big one. Two of the older transformation jobs still don't show upstream sources properly, and when someone asks where a number came from, we end up tracing it by hand.

**Zoya Fraser:** Thanks for being specific. We'll take those two jobs to our engineering team and come back to you with a clear view of what's needed. I'd rather give you an honest timeline once we've looked than guess one now.

**Ifeoma Sharma:** Fair. The second pain point is more pressing for us. We are reviewing personal data across our customer and loyalty datasets, and at the moment our team tags those columns by hand. It's slow, and it's easy to miss one.

**Jun Reddy:** I understand. So what would you like to see?

**Ifeoma Sharma:** I'd like to ask for automatic tagging of personal data in Driftwood Catalogue. Ideally, when a new dataset lands, the catalogue flags columns that look like names, addresses, contact details or identifiers, and the data owner confirms or corrects them. We'd still want a human in the loop, but starting from a suggestion would save a lot of time.

**Zoya Fraser:** That's a clear request, and I'll make sure it goes into the roadmap discussion with the product team with your wording. I can't promise a delivery date in this meeting, but I can tell you it's been logged as a priority from Willowmere Stores and I'll follow up in writing.

**Ifeoma Sharma:** Please do. That's the thing that would change how the data team spends its week.

**Jun Reddy:** Understood. Before we get to commercials, is there anything else on the roadmap you're interested in?

**Ifeoma Sharma:** Better access request workflows would help, but personal data tagging is the one I'd put first.

**Zoya Fraser:** Noted. Now, on the commercial side. Based on what we've seen, I'd like to propose expanding your Driftwood Catalogue licence to 25 seats from 3 December 2025. That gives Finance and the merchandising team room to grow without sharing logins.

**Ifeoma Sharma:** That works for us in principle. I'll need to check the budget line with procurement, but I don't expect a problem. Can you send the order form to me directly?

**Zoya Fraser:** Yes, I'll send it today. If procurement needs anything from us, copy Jun on the email and we'll respond quickly.

**Jun Reddy:** Agreed. Let's set the lineage follow-up and the Finance onboarding session in the calendar before we close.

**Ifeoma Sharma:** Sounds good. Thanks both.

**Zoya Fraser:** Thank you, Ifeoma. We'll be in touch this week.
