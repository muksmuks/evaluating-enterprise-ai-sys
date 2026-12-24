# The ground-truth format

Every ground truth the harness evaluates against has the same fields, whatever file it comes from: the
Kestrelmark benchmark, a JSONL file or a CSV file of your own. The format is defined once, in
[`eval_harness/schema.py`](../eval_harness/schema.py), and the prepare stage checks every record
against it before anything is asked or paid for. A file that breaks it is refused, and the prepare stage lists
every problem with its file, line and id.

## The fields

| Field | Required | Type | What it holds |
|---|---|---|---|
| `id` | yes | text | A unique id, e.g. `Q0220` |
| `question` | yes | text | The question as a user would ask it |
| `answerable` | yes | true / false | False when the sources do not hold the answer |
| `answer_type` | yes | one of `entity`, `text`, `number`, `date`, `id`, `list`, `boolean`, `none` | How the answer is compared; `none` exactly when the question is unanswerable |
| `answer` | yes | text, or empty | The expected answer; empty when the question is unanswerable |
| `evidence` | yes | list of ids | The records the answer rests on: the citations a correct answer gives. At least one for an answerable question, because evidence recall, precision and system selection are computed against it |
| `answer_list` | for lists | list of text | The items of a list answer; required when `answer_type` is `list` |
| `category` | no | text | A grouping for slices |
| `hops` | no | whole number | How many lookups the answer takes; 0 when unanswerable |
| `split` | no | text | `dev` or `test`. If every record has one, `dataset.split` selects records; if none has one, all are used |
| `check` | no | `text`, `computed` or `absent` | Where the answer comes from: found in the sources, computed from a whole table, or not there |
| `tags` | no | list of text | Free labels for slicing |
| `unanswerable_reason` | no | text | Why the question cannot be answered, e.g. `nonexistent_entity`, `false_premise` |
| `expected_behaviour` | no | text | What the system should do instead of answering |
| `probes` | no | list of text | Names that a wrong answer would mention, such as an entity that does not exist |

Field names are fixed. A field that other tools call something else is refused, and the message gives the name
to use. For example, `query` must be `question`, `expected_answer` or `gold` must be `answer`, and `citations`
or `sources` must be `evidence`. Any other unknown field is refused too, so a typo cannot leave a metric
without data.

## In a file

**JSONL** (`dataset.source: jsonl`): one record per line, with lists as JSON arrays and an empty answer
as `null`. See [`example.jsonl`](example.jsonl).

**CSV** (`dataset.source: csv`): a header row naming the fields, then one row per question. List fields
(`evidence`, `answer_list`, `tags`, `probes`) separate their items with `;`. `answerable` is `true` or `false`
(`1`/`0` and `yes`/`no` are accepted too). See [`example.csv`](example.csv). It holds the same three questions
as the JSONL example.

```yaml
dataset:
  source: jsonl                   # or csv
  path: ../ground-truth/my-use-case.jsonl   # relative to the configuration file
  split: null                     # or dev / test, if every record has a split
  origin: internal                # internal results never reach the leaderboard
```

To check a file without running anything else, run only the first stage:
`python -m eval_harness prepare --config <your configuration>`. Its output, `1-evalset/evalset.jsonl`, is the
set the run will ask, and `dataset_card.json` records the format version (`ground-truth/1`) and a hash of the set.

## Outside the harness

[`ground-truth.schema.json`](ground-truth.schema.json) is the same definition as a JSON Schema (draft
2020-12), generated from `schema.py` and checked against it by the tests. It can validate a JSONL file's records
in an editor, in CI or in a data pipeline before the file reaches the harness.
