# Follow-along exercises

Companion code for *Evaluating Enterprise AI Systems: Building reliable evals for agentic retrieval and
generation*. Each chapter of the book has a notebook here. You evaluate a working enterprise search system,
Wayfinder, Kestrelmark's internal search, against a frozen benchmark, Kestrelmark, and build the evaluation code step by step:
metrics, agent measures, ground-truth generation, reports and a CI gate.

Everything runs on your own computer. Notebooks 01 to 04 need no API key or cloud account. From notebook 05
on, the system under evaluation is Wayfinder: a language model working through an MCP server over Kestrelmark's
systems, so those notebooks need an Anthropic API key; they run five questions on the least costly model
available, and all of them together cost well under USD 1. See [MODEL-SETUP.md](MODEL-SETUP.md).

![How Kestrelmark's people and workflows leave behind the records the questions are built from](data-and-domain/figures/system-diagram.png)

## Quick start

You need Python 3.10 to 3.13 and about 1.5 GB of disk space.

```bash
git clone https://github.com/muksmuks/evaluating-enterprise-ai-systems.git
cd evaluating-enterprise-ai-systems/follow-along-exercises
./setup.sh                      # Windows: powershell -ExecutionPolicy Bypass -File setup.ps1
source .venv/bin/activate       # Windows: .venv\Scripts\Activate.ps1
jupyter lab exercises/
```

`setup.sh` does everything in one go:

1. Creates a virtual environment in `.venv`.
2. Installs the packages.
3. Registers a notebook kernel called **Python (Kestrelmark)**.
4. Downloads the 80 MB embedding model, then starts the environment once to check it.

The first run takes a few minutes. If you use VS Code instead of JupyterLab, open `exercises/` and pick the
**Python (Kestrelmark)** kernel.

To check the installation at any time:

```bash
python -m kestrel_env.check      # manifest, start-up, one call per access pattern
python -m pytest -q tests        # 31 tests, about a minute
```

## What is in the repository

| Folder | What it holds | Read |
|---|---|---|
| [`data-and-domain/`](data-and-domain/) | The Kestrelmark company: its records (tables, documents, transcripts, chat, pull requests) and `kestrel_env`, which rebuilds its seven systems in memory behind 23 tools | [README](data-and-domain/README.md) |
| [`system-under-evaluation/`](system-under-evaluation/) | `kestrel_assistant`: three versions of a search assistant (notebooks 01 to 04), a language-model agent, and `mcp-current-system` and `mcp-baseline`, the systems under evaluation from notebook 05 on. `kestrel_mcp`: the workbench, an MCP server with a sandbox per query and saved skills, started by `start_mcp.sh` | [README](system-under-evaluation/README.md) |
| [`ground-truth/`](ground-truth/) | The 385 benchmark questions with gold answers and evidence, and the pipeline that made them | [README](ground-truth/README.md) |
| [`eval-harness/`](eval-harness/) | `eval_harness`, the evaluation harness of Chapter 8: five stages (prepare, generate, evaluate, readout, publish) driven by one YAML run configuration, run from notebook 08 or the command line | [README](eval-harness/README.md) |
| [`exercises/`](exercises/) | One notebook per chapter, and `evalkit`, the evaluation code the notebooks build | [README](exercises/README.md) |
| `tests/` | Proof that the environment, the systems and the metrics work, including that every answer is reachable | |
| `MODEL-SETUP.md` | How to get and give an Anthropic API key, what each notebook costs, how the model is chosen, and what happens to the key | |
| `MANIFEST.json` | A SHA-256 hash of every benchmark file. The environment refuses to start if any file changed | |

## The notebooks

| Notebook | Chapter | You will |
|---|---|---|
| `01-intro` | Introduction | Ask the system a question, score it, and test a first hypothesis with a paired comparison |
| `02-maturity` | Maturity levels | Check calibration, plot risk against coverage, and replay an escalation policy offline |
| `03-domain-and-data` | Domain and data | Explore the data contours and the three access patterns; see how chunking and freshness change what can be found |
| `04-user-information-need` | User information need | Cut the benchmark by need, family, answer type and hops; find the gaps in its coverage |
| `04b-mcp-workbench` | User information need | Connect to the MCP workbench, answer a multi-hop question with one program in a sandbox, save it as a skill, read the trace, and score an MCP host |
| `05-metrics` | Metrics | Compare answer metrics, separate retrieval from generation, build and check an LLM judge, put intervals on scores |
| `06-agent-metrics` | Agent metrics | Measure trajectories and tool selection, find the first failure, and test robustness with pass^k and perturbations |
| `07-ground-truths` | Ground truths | Generate verified questions from the database, grade difficulty, freeze the benchmark, and anonymise it |
| `08-evaluation-harness` | Eval harness (its readouts and charts also serve Chapter 9, Reporting) | Run the evaluation harness end to end on mcp-current-system: prepare, generate, evaluate, readout and publish; then compare three configurations, chart the progression and find the frontier |
| `10-ci-pipeline` | CI pipeline | Gate a candidate with measured tolerances, run the gate as a command, and alert on drift |
| `11-public-benchmarks` | Public benchmarks | Grade a benchmark, prove every answer is reachable, add a versioned extension, and write a dataset card |

Chapter 9 (Reporting) has no notebook of its own: its run map uses the runs that notebooks 05 to 08 make.

Run them in order the first time: later notebooks reuse the runs and files that earlier ones save in
`exercises/outputs/`. Each notebook says which earlier ones it builds on. Runs are cached, so a second pass is
much faster. Delete `exercises/outputs/` to start again from scratch.

## A language model

From notebook 05 on, the notebooks evaluate two systems: a language model answering through the MCP workbench
by writing code that runs in a sandbox (`mcp-current-system`, the system under evaluation), and the baseline it is
measured against: the same model calling one connector per tool call (`mcp-baseline`), the way most assistants
connect a model to tools today. Notebook 04b's last section, the agent (`make_system("agent", env)`) and the LLM judge also use
a model.

Each model notebook has a cell near the top, **A language model, and what it will cost**, which asks for an
Anthropic API key in a hidden box if none is set. It picks the least costly model your key can use, by asking
the Models API (the list of models changes, so it is never hard-coded), and prints a cost estimate before
anything runs. **[MODEL-SETUP.md](MODEL-SETUP.md)** gives the steps to get a key, what each notebook costs, how
to set the key once for all notebooks, and exactly what happens to it: it is held in memory for the session,
sent only to Anthropic's API, and never shown, saved or passed to a sandbox.

To use another provider, see [system-under-evaluation/README.md](system-under-evaluation/README.md).

## The workbench: an MCP server

`system-under-evaluation/start_mcp.sh` starts an MCP server over Kestrelmark's systems, which Claude Code,
Claude Desktop, OpenAI's tools or any MCP host can connect to. The script prints the connection details. See
[system-under-evaluation/README.md](system-under-evaluation/README.md#the-workbench-mcp-server).

## Licence

The Kestrelmark dataset is licensed under CC BY 4.0, and the code under MIT; see [LICENSE.md](LICENSE.md).
Everything in it is fictional.
