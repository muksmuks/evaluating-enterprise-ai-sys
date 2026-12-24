---
id: MTG-0015
title: "Incident review: Strip byte-order marks in glossary imports"
date: 2025-10-27
type: "incident_review"
product: "Driftwood Catalogue"
attendees:
  - "Emre Rahman (Engineering Manager, Driftwood Catalogue)"
  - "Yusuf Hughes (Senior Software Engineer, Driftwood Catalogue)"
  - "Harry Kim (Support Engineer, Support)"
  - "Diego Deshpande (Head of Support, Support)"
---
# Incident review: Strip byte-order marks in glossary imports

2025-10-27

**Diego Deshpande:** Thanks all for making time. This is a blameless review of the S1 issue in Driftwood Catalogue 1.7, where the glossary import rejected UTF-8 files that began with a byte-order mark. Harry, could you take us through how it came in?

**Harry Kim:** It came through ticket TKT-0078. A customer tried to import a glossary export from a spreadsheet tool and got a parse error on the first row. Because the error looked like a malformed header, the first two replies from support suggested they check their column names. That wasted a bit of time. Once we had the file, it was clear the first three bytes were the byte-order mark.

**Diego Deshpande:** And then we saw that other customers were hitting the same thing?

**Harry Kim:** Yes. Once we searched for the error string, we found that 10 customers had reported the same failure within the window. Some had worked around it by re-saving the file without the mark, and some had simply given up and typed their terms in by hand.

**Emre Rahman:** Yusuf, you did the investigation on the engineering side. What did you find?

**Yusuf Hughes:** The root cause is simple. The importer did not strip the byte-order mark, so the first header was read as a column name with an invisible prefix. The validator then saw a required column as missing and rejected the whole file. Spreadsheet tools on some platforms add that mark by default, which is why it looked random from our side. The importer had passed our own test files, because none of them were saved that way.

**Emre Rahman:** So the gap was in our test fixtures as much as in the code.

**Yusuf Hughes:** Yes. We had good coverage for CSV quoting and line endings, but nothing for encoding edge cases at the start of the file.

**Diego Deshpande:** Is the fix in place?

**Yusuf Hughes:** The fix is driftwood-catalogue#22. It strips a leading UTF-8 byte-order mark before header validation and adds fixtures that cover it. It is merged to the release branch and will ship in Driftwood Catalogue 2.0. For customers on 1.7 we have a documented workaround, which is to re-save the file as plain UTF-8, but that is a stopgap.

**Harry Kim:** I'd like the support macro updated so the first reply asks about the file's encoding before anything else. We lost time on the column-name theory.

**Diego Deshpande:** Agreed. Let's agree the follow-up actions. Emre, what do you suggest?

**Emre Rahman:** Three things. First, Yusuf adds encoding cases to the importer test suite, covering byte-order marks in every supported encoding, before 2.0 goes out. Second, Harry updates the support macro and the troubleshooting article for glossary imports. Third, I'll take a look at whether the importer should report the specific byte-order mark problem in its error message rather than a generic missing column error.

**Diego Deshpande:** Good. Owners are Yusuf for the test suite, Harry for the macro and article, and Emre for the error message review. Yusuf, can you confirm the test work is scheduled before the 2.0 release?

**Yusuf Hughes:** Yes, it's in the 2.0 scope already, so I'll move it to the top of my list.

**Diego Deshpande:** Right. Anything else before we close?

**Harry Kim:** Only that I'd like to thank Yusuf for turning the fix around quickly. The customers who were affected were patient once we gave them a clear answer.

**Diego Deshpande:** Agreed. Thanks everyone. We'll circulate the written summary with the three actions and their owners.
