---
name: office_of_fix_author
description: Find the pull requests that fixed an issue, described in words, and return each one's author with their employee id, title, office and manager, plus the evidence ids. Use it for questions about who fixed an issue, where they are based or who they report to.
---

Use it for questions such as "Which office is the engineer who fixed the Beacon Insights issue where
the percentage-change tile shows an error when the previous period has no data based in?".

    skills.run("office_of_fix_author", issue="percentage-change tile error previous period no data",
               repo="beacon-insights")

`issue` is a keyword search over pull request titles and bodies: pass the words that describe the
fault, not the whole question. `repo` is optional (beacon-insights, driftwood-catalogue,
lumen-query). The best match comes first, but read the titles in `candidates` before answering.
