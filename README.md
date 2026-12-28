# Evaluating Enterprise AI Systems

**Building reliable evals for agentic retrieval and generation**, by Mukesh Kr (Data & AI Scientist)

This is the **companion code site** for the book. Every chapter's code, notebooks, dataset and evaluation
harness are here, so you can run each step of the book on your own computer.

⭐ **If this code helps you, please [star the repository](https://github.com/muksmuks/evaluating-enterprise-ai-systems).**
A star helps other engineers find it, and tells me the companion code is worth keeping up to date.

[![GitHub stars](https://img.shields.io/github/stars/muksmuks/evaluating-enterprise-ai-systems?style=social)](https://github.com/muksmuks/evaluating-enterprise-ai-systems/stargazers)

<p align="center">
  <img src="assets/front-cover.png" alt="Front cover of Evaluating Enterprise AI Systems" width="380">
  &nbsp;&nbsp;
  <img src="assets/back-cover.png" alt="Back cover of Evaluating Enterprise AI Systems" width="380">
</p>

## Why this book

- **An eight-step method.** Understand the domain and data, model the user's information need, choose
  metrics, build ground truths, build an eval harness, report results, run evals in CI, and onboard public
  benchmarks.
- **A working system to evaluate.** Wayfinder is an agentic enterprise search system built on the Model
  Context Protocol (MCP). It works over Kestrelmark, an invented company with seven systems and 23 connectors.
- **A benchmark to practise on.** Kestrelmark comes with 385 questions, each with a gold answer and the
  evidence it rests on, including questions that have no answer in the data.
- **11 runnable notebooks**, one per chapter. Notebooks 01 to 04 need no API key. The rest run five
  questions on the least costly model, for well under USD 1 in all.
- **A five-stage eval harness.** It prepares, generates, evaluates, writes readouts and publishes, driven by
  one run configuration.
- **Metrics for answers, retrieval and agents.** This includes how to score an agent that takes a different
  path to the right answer, and how to check that an LLM judge can be trusted.
- **Built for current systems.** It covers MCP, sandboxes and programmatic tool calling, with the
  open-source tools teams use today: Ragas, DeepEval, promptfoo, Langfuse, Phoenix and Inspect AI.
- **Exercises with worked solutions**, and interview-style questions with answers in every chapter.

## What the book covers

Click the page, or **Next**, to turn to the next page of the table of contents.

<p align="center">
  <a href="contents/2.md"><img src="assets/contents-1.png" alt="Table of contents, page 1 of 5" width="460"></a>
</p>

<p align="center"><b>1 / 5</b> &nbsp;·&nbsp; <a href="contents/2.md">Next ›</a></p>

## Get started

The code is in [`follow-along-exercises/`](follow-along-exercises/). Its
[README](follow-along-exercises/README.md) covers setup, which takes one script and a few minutes:

```bash
git clone https://github.com/muksmuks/evaluating-enterprise-ai-systems.git
cd evaluating-enterprise-ai-systems/follow-along-exercises
./setup.sh                      # Windows: powershell -ExecutionPolicy Bypass -File setup.ps1
source .venv/bin/activate       # Windows: .venv\Scripts\Activate.ps1
jupyter lab exercises/
```

You need Python 3.10 to 3.13. The notebooks that call a model need an Anthropic API key; see
[MODEL-SETUP.md](follow-along-exercises/MODEL-SETUP.md).

Finished a notebook and found it useful? ⭐ [Star the repository](https://github.com/muksmuks/evaluating-enterprise-ai-systems)
so others can find it too.

## Licence

The code is under the MIT licence and the Kestrelmark dataset is under CC BY 4.0. Both are set out in
[follow-along-exercises/LICENSE.md](follow-along-exercises/LICENSE.md).
