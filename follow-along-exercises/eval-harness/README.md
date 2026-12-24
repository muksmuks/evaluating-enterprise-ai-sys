# eval-harness: the evaluation harness of Chapter 8

A minimal, complete evaluation harness for the system under evaluation, **mcp-current-system**: Wayfinder, the
workbench of notebook 04b (the MCP server, its manifest, tools, sandbox and skills), driven by a minimal host that
calls a language model. The host stands in for the assistants users connect the server to, such as Claude or an
OpenAI agent; it is what lets an evaluation run the server, and a score belongs to that host, model and server together. One YAML file configures a
run; five stages carry it out, each writing files the next one reads.

```
ground truth ─► 1 prepare ─► 2 generate ─► 3 evaluate ─► 4 readout ─► 5 publish
                evaluation    answers and   statistical    pages,        run record,
                set + card    trajectories  + judge scores charts, report history, leaderboard
```

Both the system and the judge use the least costly Claude model your key can use, looked up from the Models API
when the run starts (`KESTREL_MODEL` overrides it). The key is read from the environment and never written to any
output.

## Run it

From notebook `exercises/08-evaluation-harness.ipynb`, which runs every stage on the five sample questions and
explains each output. Or from the command line, in the repository's environment:

```bash
export ANTHROPIC_API_KEY=...                       # see MODEL-SETUP.md
python -m eval_harness estimate --config eval-harness/configs/kestrelmark-sample.yaml
python -m eval_harness run      --config eval-harness/configs/kestrelmark-sample.yaml
python -m eval_harness readout  --config eval-harness/configs/kestrelmark-sample.yaml   # pages only, no model
```

Or from Python:

```python
from eval_harness import Harness
h = Harness("eval-harness/configs/kestrelmark-sample.yaml")
h.run()                       # or h.prepare(), h.generate(), h.evaluate(), h.readout(), h.publish()
```

## Skills: runs 2 and 4 of the run map

By default the system answers with an empty skill store of its own. To evaluate it with skills, name a
folder of frozen skills under `system.mcp.skills`:

```yaml
system:
  mcp: {server: in-process, mode: code, max_turns: 12, skills: ../skills/examples}
```

The harness checks every skill (a `SKILL.md` and a `skill.py` that defines `run`), copies the folder into
the run, makes the copy read-only, and records the skills' names and a hash of their files in the system card,
the run card and the run record. The hash is part of the run id, so editing a skill makes a new run.
`configs/kestrelmark-runmap.yaml` (no skills) and `configs/kestrelmark-runmap-skills.yaml` (skills) ask the
same eight test questions. [`skills/README.md`](skills/README.md) describes the example skills and the
exercise of Chapter 9.

## The stages, what each writes, and why

| Stage | Writes (in the run folder) | Why |
|---|---|---|
| 1 prepare | `1-evalset/evalset.jsonl`, `dataset_card.json` | Checks the ground truth against the fixed format and freezes exactly what is asked. The card's hash proves two runs asked the same questions |
| 2 generate | `2-responses/responses.jsonl`, `system_card.json` | Every metric is computed from this record, so any score traces back to its answer and trajectory. Written line by line, so a run resumes |
| 3 evaluate | `3-scores/scores.csv`, `judgements.jsonl`, `summary.json`, `review_queue.csv` | Scores live apart from answers, so a metric or judge can change without asking the system again. Judgements are kept for audit; disagreements become a reading list |
| 4 readout | `4-readout/index.html`, `details.html`, `traces/*.html`, `report.md`, `*.png` | One page per audience: the verdict and trend, the slices, the trace of the answer that broke |
| 5 publish | `run_record.json`; `<use case>/history.jsonl`; `leaderboard.md` | The history store feeds comparison, progression, the frontier and CI baselines. Only public datasets reach the leaderboard |

Runs live in `exercises/outputs/eval-harness/<use case>/<use case>_<date>_<fingerprint>/` (not committed). The
fingerprint hashes every setting that changes what is measured, so the same configuration on the same day resumes
its run, and an unchanged answer reuses its saved judgement as long as the rubric and the judge model are unchanged too.

## Metrics

Statistical (by formula): type-aware correctness, exact match, token F1, refusals and hallucinations, context
recall, citation recall and precision, grounded citations, tool calls, failed and repeated calls, system recall,
model turns, first failure, tokens, cost and latency. Judge (the cheapest Claude model, written rubrics, 0 to 100
with reasons): correctness and completeness against the gold answer, and faithfulness to the cited records.
`eval_harness.evaluate.METRICS` lists them all. The summary reports each headline with a 95% interval (Wilson for
proportions, the bootstrap for means) and its n; **reliability** counts a question only when every repeat was right.

The statistical metrics reuse `evalkit`, the code the earlier notebooks build, so a number here means what it
meant there.

## The run configuration

[`configs/kestrelmark-sample.yaml`](configs/kestrelmark-sample.yaml) documents every setting. In short:

| Section | Settings |
|---|---|
| `dataset` | `source` (kestrelmark, jsonl or csv, in the [ground-truth format](ground-truth/README.md)), `split`, `ids`, `path`, `origin` (internal or public) |
| `system` | `name: mcp-current-system`; `mcp.server` (in-process, or the URL of a server from `start_mcp.sh`), `mcp.mode: code`, `mcp.sandbox_ttl_s`, `mcp.max_turns`; `model`, `effort`, `repeats` |
| `judge` | `model`, `effort`, `metrics` (correctness, completeness, faithfulness), `pass_score` |
| `readout` | `slices`, `targets` (met only when the whole interval clears them), `compare_with` |
| `publish` | `history`, `leaderboard` (public datasets only) |

## Extending it

- **A new use case:** write a ground truth in the [ground-truth format](ground-truth/README.md), as JSONL or CSV
  (`id`, `question`, `answerable`, `answer_type`, `answer` and `evidence`, the citations a correct answer gives),
  and a configuration with `dataset.source: jsonl` or `csv`. The prepare stage refuses a file that breaks the
  format and lists every problem. No code changes.
- **A new metric:** add it to `score_statistical` (or a rubric to `judge.py`) and to `METRICS`, then rerun
  `evaluate` and `readout`. Saved answers are reused.
- **A new chart:** add it to `charts.py` and call it from `readout.py`; rerun `readout`, which calls no model.

## Tests

`tests/test_eval_harness.py` runs every stage with scripted models (no key, no cost): files written, resumption,
judgement reuse, comparison and progression across configurations, and configuration checks.
