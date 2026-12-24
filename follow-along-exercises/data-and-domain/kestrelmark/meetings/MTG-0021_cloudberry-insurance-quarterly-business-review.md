---
id: MTG-0021
title: "Cloudberry Insurance quarterly business review"
date: 2025-12-22
type: "customer_qbr"
customer: "Cloudberry Insurance"
attendees:
  - "Aarav Evans (Customer Success Manager, Customer Success)"
  - "Rahul Liu (Account Executive, Sales)"
  - "Aditya Gupta (Head of Data, Cloudberry Insurance)"
---
# Cloudberry Insurance quarterly business review

2025-12-22

**Aarav Evans:** Thanks for making time, Aditya, and thanks to Rahul for joining. I'd like to start with where Lumen Query has got to across the business since the last review, then go through a couple of pain points and the roadmap. Does that work for you?

**Aditya Gupta:** Yes, that's fine. Let's start with adoption, because that's what my leadership team will ask about first.

**Aarav Evans:** Good. Usage has grown steadily since the pilot group moved over. The actuarial and pricing teams are using it most, and it's now a regular part of how they pull numbers for their monthly packs. The claims analysts have been slower to adopt, mostly because they were already comfortable writing their own queries. We've started running short sessions with them to show how the returned SQL can help them check their own work.

**Aditya Gupta:** That's useful. The SQL view is the thing my people like most, actually. They can see exactly what ran against the warehouse, so they trust the answer more than they did with the old self-service tool.

**Rahul Liu:** That's encouraging to hear. We've had similar feedback from other insurers, and it's often the reason people stick with it after the first few weeks.

**Aditya Gupta:** Let me raise two pain points. First, some of the broader questions take a while to come back when they touch the larger policy tables. Analysts sometimes give up and go back to asking my team for an extract. Second, the glossary terms in our catalogue don't always match what business users type, so the answers can pick the wrong column.

**Aarav Evans:** Both are fair. On the speed point, we've looked at which questions are slow and most of them scan far more data than they need to. We can share a short list of patterns that help, and we'll work with your data engineers on which tables need better documentation so the query layer has the right context. On glossary matching, that's tied to how the terms are maintained in Driftwood Catalogue. If your stewards keep synonyms up to date there, Lumen Query picks them up far more reliably.

**Aditya Gupta:** Right. Our stewards are stretched, so we'll need to be realistic about that. But I'd rather fix the glossary than have people lose confidence in the answers.

**Rahul Liu:** Agreed. Let's keep that as an action for both teams.

**Aditya Gupta:** Now, the main thing I want to get on the record today. My leadership team needs visibility over who is using Lumen Query, how often, and on which datasets. At the moment I'm relying on requests to your support team for that. I'd like admin usage reports in Lumen Query so my platform team can pull them directly.

**Aarav Evans:** That's a reasonable request, and we've heard it from other customers too. I'll log it with our product team as a formal request from Cloudberry Insurance and make sure they understand the audit angle. I can't commit to a delivery date today, but I'll come back to you with what we can confirm.

**Rahul Liu:** Before we get to the roadmap, I'd like to talk about growth. Given how things have gone, we'd like to propose expanding Lumen Query to 150 seats from 21 January 2026. That would bring the claims and underwriting teams in properly, which is where we think the next wave of value is.

**Aditya Gupta:** I'm open to that, provided the onboarding is staged and we don't switch everyone on at once. We also need the usage reports before the wider rollout, or I won't be able to show the board what's happening.

**Rahul Liu:** That's a fair condition. We can agree a staged plan, with the first group starting on 21 January and the rest following in waves. I'll send the order form and onboarding plan this week.

**Aarav Evans:** For the roadmap, the next items we're working on relate to query performance on wide tables and better handling of glossary terms. I'll send you a written summary so you can share it with your team. I'll also confirm where admin usage reports sit against the other work once product has reviewed the request.

**Aditya Gupta:** Good. Send me the summary and the staged plan, and we'll pick this up again at the next review.

**Aarav Evans:** Will do. Thanks, Aditya.
