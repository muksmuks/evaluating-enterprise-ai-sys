# Ground truth: the Kestrelmark questions

`questions.jsonl` holds 385 questions about the Kestrelmark company (see
[`../data-and-domain/`](../data-and-domain/README.md)), each with a gold answer and the evidence that supports
it. They test two things: whether a system can find answers across all seven systems, and whether it admits
when an answer is not there. Chapter 7 of the book covers how to build ground truth like this; notebook
`07-ground-truths` follows one fact from plan to question, and generates new questions the same way.

## The questions

| Category | Count | What it tests |
|---|---|---|
| Content | 75 | Facts inside documents, transcripts and chat |
| People | 65 | Who owns, wrote, reviewed or manages something |
| Customer | 55 | Plans, owners, products, revenue, reported issues |
| Artifact | 55 | Finding the right document, meeting, ticket or pull request |
| Unanswerable | 135 | Declining correctly instead of inventing an answer |

The unanswerable questions come in four kinds, so you can see *how* a system fails:

| Reason | Count | Example |
|---|---|---|
| `nonexistent_entity` | 40 | "Which plan is Goldcrest Stores on?" (no such customer) |
| `unrecorded_attribute` | 40 | "What is the phone number of Ifeoma Murphy at Seabright Networks?" |
| `false_premise` | 40 | "Why was scheduled PDF reports removed from Beacon Insights?" (it never was) |
| `nonexistent_version` | 15 | "What is the maximum tiles per dashboard in Beacon Insights 7.0?" |

Half of the 250 answerable questions need more than one source: 124 need one, 110 need two and 16 need three.
For example, "Who is the customer success manager for the customer that reported …?" needs the chat thread (to
find the customer) and the customer record (to find the manager). Six questions are tagged `freshness`: an
older, superseded document gives a different answer, so a system that retrieves the wrong version fails.

There are two splits: `dev` has 72 questions and `test` has 313. Tune on `dev`, and report on `test`.

## The format

Each line of `questions.jsonl` is one question:

```json
{"id": "Q0030",
 "question": "Who manages the engineer who reviewed the fix for the Driftwood Catalogue issue where lineage graphs stop at views created with CREATE OR REPLACE?",
 "category": "people", "answerable": true, "answer": "Emre Rahman",
 "answer_list": null, "answer_type": "entity",
 "evidence": ["driftwood-catalogue#16", "employee:E027", "employee:E019"],
 "hops": 3, "check": "text", "tags": [], "split": "test"}
```

| Field | Meaning |
|---|---|
| `answer`, `answer_list` | The gold answer; `answer_list` holds every item when the answer is a list |
| `answer_type` | `entity` (106), `id` (55), `number` (41), `date` (34), `text` (8), `list` (6), or `none` for unanswerable questions: decides how an answer is matched (Chapter 5) |
| `evidence` | The records that support the answer, as evidence ids |
| `hops` | How many records must be combined |
| `check` | `text`: the answer appears in the evidence; `computed`: it is a count, sum or filter over a table |
| `split` | `dev` or `test` |

Unanswerable questions have `answer: null`, an `unanswerable_reason`, and an `expected_behaviour`: either "say
that the information is not in the available sources" or, for false premises, "point out that the premise is
false".

### Evidence ids

| Id | Points to |
|---|---|
| `DOC-0001`, `MTG-0001` | A document or transcript (`data-and-domain/kestrelmark/documents/`, `meetings/`) |
| `CHT-0001` | A chat thread |
| `lumen-query#12` | A pull request (repository and number) |
| `employee:E001`, `customer:C001`, `ticket:TKT-0001`, `deal:D-0001` | One row of a table |
| `employees.csv`, `customers.csv`, `deals.csv` | A whole table: the answer is computed |

The environment's tools return the same ids, so context recall can be scored straight from the call log.
`tests/test_environment.py` proves that every answer can be reached through the tools.

## How it was made

The pipeline in `pipeline/` has three steps.

1. **`plan.py` fixes every fact.** With a fixed random seed and no language model, it decides the people,
   customers, releases, settings, bugs, fixes, decisions and dates. It writes the tables, a brief for every text
   artifact (`build/plan.json`), and the questions. Each answer is a string that a brief requires.
2. **`write.py` writes the text** with Claude Haiku 5.5. Each artifact must contain its required strings word
   for word. A draft that misses one is retried with feedback. The full run made 539 calls (`build/usage.json`)
   and cost about USD 0.25. Once the text exists, `plan.py` also relabels any multi-source question whose answer
   already appears in its first source as single-source, so the multi-source share is honest.
3. **`validate.py` checks the result and freezes it.** Every answer must appear in its evidence. None of the
   invented entities, versions or false premises behind the unanswerable questions may appear anywhere. Every
   chat author must be an employee. It then writes `../MANIFEST.json`.

To rebuild from scratch (this overwrites the committed benchmark, so do it on a copy):

```bash
cd ground-truth/pipeline
python plan.py                       # deterministic: same facts and questions every time
export ANTHROPIC_API_KEY=...         # or sign in with `ant auth login`
python write.py                      # writes the text (needs the API; drafts are cached in build/drafts/)
python validate.py                   # checks and freezes
```

The planner is deterministic, but the language model is not. A rebuild gives the same facts and questions in
different wording, so treat the committed files and their manifest as the benchmark. Its version is the first
12 characters of the manifest's SHA-256 hash (`evalkit.benchmark_version()`); every run record carries it.

## Known limitations of the answer key

- **Answer checks are string matches.** They work for entities, numbers and dates. Free-text answers, such as
  workarounds and root causes, should be graded by an LLM judge or a person (notebook 05).
- **The number matcher is lenient on long text.** It accepts a number answer when the expected number appears
  anywhere, which is right for short answers and wrong for whole records (notebook 07 shows a case).
- **Some question wording is mechanical,** for example "Why was scheduled PDF reports removed …". Real users
  phrase questions less tidily; notebook 06 tests how much that matters.
