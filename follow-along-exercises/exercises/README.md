# Exercises

One notebook per chapter of the book, and `evalkit`, the evaluation code they build. Start JupyterLab from
the repository folder with `jupyter lab exercises/`, and choose the **Python (Kestrelmark)** kernel if asked.

## The notebooks and how they connect

| Notebook | Builds on | Saves for later | Needs a key | About |
|---|---|---|---|---|
| `01-intro` | | dev runs of v1, v2, v3 | | 1 min |
| `02-maturity` | 01 | | | 2 min |
| `03-domain-and-data` | | | | 1 min |
| `04-user-information-need` | 01 | | | 1 min |
| `04b-mcp-workbench` | 03 | `outputs/skills/` | last section only | 1 min |
| `05-metrics` | 04b | runs of mcp-current-system and mcp-baseline on the five sample questions | yes | 4 min |
| `06-agent-metrics` | 05 | repeats, runs on failing APIs | yes | 6 min |
| `07-ground-truths` | 03, 05 | `outputs/ground-truth/hr_questions.jsonl` | yes | 3 min |
| `08-evaluation-harness` | 04b, 05 | `outputs/eval-harness/`: three harness runs, their readouts, the history store and the leaderboard | yes | 6 min |
| `10-ci-pipeline` | 05, 06 | `outputs/ci/` baselines, `outputs/feedback/` | yes | 2 min |
| `11-public-benchmarks` | 03, 07 | `outputs/release/DATASET_CARD.md` | yes | 2 min |

Chapter 9 (Reporting) has no notebook of its own: its run map uses the runs that notebooks 05 to 08 make.

From notebook 05 on, the system under evaluation is Wayfinder, a language model on the MCP workbench of notebook 04b, in
two versions: `mcp-current-system`, the system under evaluation (it writes code that runs in a sandbox), and
`mcp-baseline`, the baseline (it calls one connector per tool call, the way most assistants work today; see the
book's Chapter 4, "The baseline: direct tool calling"). Those notebooks run the same five dev questions (`evalkit.SAMPLE`) with the least costly model
your key can use, and print a cost estimate before calling the model. All of them together cost well under
USD 1; [MODEL-SETUP.md](../MODEL-SETUP.md) has the details. Five questions are enough to see every method work
and far too few to rank systems, and the notebooks say so where it matters.

The times are for a first run on a laptop; the model notebooks are much faster the second time, because their
runs are saved. Each notebook opens with a table of what it covers, the book section
for each part, and which earlier notebooks it builds on. It ends with a few **Try it** exercises.

Every notebook runs on its own. A notebook that needs an earlier notebook's runs makes them itself, so the
order only matters for speed, with one exception: `08` needs the questions that `07` writes.

## Outputs and caching

Everything a notebook writes goes to `outputs/`, which git ignores:

| Folder | What |
|---|---|
| `outputs/runs/` | Every system run: one JSON line per question (answer, citations, passages, trace, usage), plus a `.meta.json` with what produced it |
| `outputs/run-records/` | `EvalRun` records (Chapter 8): the run, system version, benchmark version, config and scores |
| `outputs/skills/` | The skill notebook 04b saves through the MCP workbench |
| `outputs/ground-truth/`, `release/`, `reports/`, `ci/`, `feedback/` | Files made in notebooks 07 to 10 |

`get_run` reuses a saved run only when everything that could change it matches: the system and its settings,
the questions, the environment options, the repeat number, a hash of the system and environment code, and the
benchmark version. Change any of them and the run is redone. Delete `outputs/` to start again from scratch.

## evalkit

| Module | Chapter | What it holds |
|---|---|---|
| `slices` | 4 | Cut the benchmark by need, family, source and hops |
| `answers` | 5 | Normalisation, exact match, token F1, type-aware correctness, refusals |
| `retrieval` | 5 | Precision@k, recall@k, MRR, nDCG; context and citation recall |
| `judge` | 5 | LLM-as-a-judge rubrics and parser; a statistical faithfulness stand-in |
| `stats` | 5 | Standard error, bootstrap intervals, paired comparison, Cohen's kappa |
| `agent_metrics` | 6 | Trajectories, tool selection, first failure, pass@k and pass^k, perturbations |
| `groundtruth` | 7 | Verified triple generation, complexity grading, anonymising, freezing |
| `benchmark` | 8 | Evidence access paths, reachability, connector mapping, extension versions |
| `harness` | 9 | Run a system, save the run, score it, summarise it |
| `report` | 9 | Run records, side-by-side, changed questions, slices, Pareto frontier |
| `gate` | 10 | Regression gate, tolerances and tiers; runnable as `python -m evalkit.gate` |
| `plotting` | | The chart style and three colour-blind-safe series colours |

Where the book prints a listing, `evalkit` uses the same code, so you can read the two side by side.

## The regression gate in CI

```bash
python -m evalkit.gate --system mcp-current-system --tier sample --baseline exercises/ci/baseline-sample.json
echo $?                                   # 1 when a gated metric regressed beyond its tolerance
```

The gate needs `ANTHROPIC_API_KEY` in the environment and uses the least costly model available unless
`--model` or `KESTREL_MODEL` names one. Tiers: `sample` (the five notebook questions), `smoke` (20 stratified
dev questions), `standard` (the dev split) and `full` (the test split).

`ci/github-actions-eval.yml` is an example workflow: copy it to `.github/workflows/` at the root of the
repository and add the key as the repository secret `ANTHROPIC_API_KEY`. It runs the sample tier on every
push, the smoke tier on pull requests, the standard tier nightly and the full tier on demand, each against a
committed baseline in `ci/`. Record each baseline once with `--write-baseline` (notebook 10 records the sample
tier's), and refresh it deliberately after a release, never automatically.
