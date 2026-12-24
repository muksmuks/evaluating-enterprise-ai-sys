# System under evaluation: Wayfinder and the workbench

Wayfinder is Kestrelmark's internal search: an MCP server, the workbench, that answers staff questions from the
company's own records. It is the system the book evaluates from notebook 05 on (`mcp-current-system`).

Two packages live here:

- `kestrel_assistant`: the systems the notebooks evaluate, three versions of a search assistant and a
  tool-calling agent.
- `kestrel_mcp`: the **workbench**, an MCP server that any host (Claude, an OpenAI agent, any MCP client) can
  connect to. The model's code runs in a sandbox per query and reaches the company systems through a bridge.
  Flows that work can be saved as skills. See [The workbench (MCP server)](#the-workbench-mcp-server) below
  and Chapter 4 of the book.

`kestrel_assistant` holds the systems the notebooks evaluate. Every system takes a question and returns a
`Response`: the answer, whether it declined, a confidence, the cited evidence ids, the passages it read, the
trace of tool calls, and its usage (calls, tokens, cost). Every metric in `exercises/evalkit` reads that one
shape, so any system that returns it can be scored, compared and gated.

```python
from kestrel_env import Environment
from kestrel_assistant import make_system

with Environment() as env:
    v3 = make_system("search-v3", env)
    r = v3.answer("Which office is Diya Pillai based in?")
    print(r.answer, r.citations, [c["tool"] for c in r.trace])
```

## The systems

| Name | What it is | Needs a model |
|---|---|---|
| `search-v1` | Semantic search over Boxshare and Meetings only, then extracts the best sentence | No |
| `search-v2` | v1 plus keyword search over Chat, Support and Code, with reciprocal rank fusion | No |
| `search-v3` | v2 plus a reranker, search filters, systems-of-record lookups (CRM, HR, tickets, pull requests), one follow-up hop when the first results look insufficient, current documents preferred, and one retry | No |
| `agent` | A language model in a reason-act loop over the 23 tools; it ends by calling `submit_answer` with its answer and evidence | Yes |
| `mcp-current-system` | The MCP workbench driven by a minimal stand-in host: the model writes Python that runs in the query's sandbox and calls the connectors there. The system under evaluation from notebook 05 on. In use, the server is what ships; the host is the user's own assistant | Yes |
| `mcp-baseline` | The same model and server, with the 23 connectors offered as MCP tools: one connector call per tool call. The baseline: direct tool calling, the way most assistants connect a model to tools today (book, Chapter 4) | Yes |

`make_system("mcp-current-system", env, model=...)` starts one workbench per environment on a free port, with both the
`execute` tool and the direct connector tools, and an empty skill store of its own, so skills saved in another
notebook never change the system being evaluated. It closes with the environment. Direct tool calls carry the
run id in MCP request metadata (`kestrel/run_id`), so the server logs them under one trace, as a sandbox does
for code mode. To serve the direct tools from the command line, start the server with `--direct-tools`.

The three search versions are deterministic: the same question always gives the same answer, and they cost
nothing to run. That makes them good subjects for learning. Each version fixes some failures of the one before
and introduces new ones; v3, for example, answers far more questions and declines far fewer that it should
(notebooks 01, 05 and 09). Real systems change this way between releases.

Override any setting of a version as a keyword argument, for example `make_system("search-v3", env, k=10,
rerank=False)`. The settings are in `SearchConfig` in `search.py`. Notebook 09 sweeps several of them.

## The language-model agent

The agent and the LLM judge (`exercises/evalkit/judge.py`) talk to a model only through `ModelClient.turn()`
in `llm.py`. The included client uses the Anthropic Messages API with the Anthropic SDK. It also sets:

- an effort level (default `medium`);
- prompt caching;
- server-side fallback, so a request the model declines is retried on a fallback model.

### Credentials

See **[MODEL-SETUP.md](../MODEL-SETUP.md)**: how to get an Anthropic API key, the ways to give it to the
notebooks (the hidden prompt near the top of each notebook that uses a model, an environment variable
set before Jupyter starts, a `.env` file for VS Code, or `ant auth login` with `KESTREL_USE_MODEL=1`), and what
the code does with it. `ensure_model()` in `llm.py` is the prompt; `available()` says whether credentials are
set. Never write a key into a notebook or a committed file.

By default the model is the least costly one your key can use: `cheapest_model()` in `llm.py` asks the Models
API which models are available and takes the newest active model in the least costly line (Haiku, then Sonnet,
then Opus), so a new model is picked up without a code change. Choose another with `KESTREL_MODEL`.
`estimate_cost({"mcp-current-system": 5, "mcp-baseline": 5})` prints an estimate before a run, from the tokens per run in
`TOKENS_PER_RUN` (measured) and the prices in `PRICES`; check current prices before you rely on them. Costs
count prompt-cache reads and writes at their own rates.

Model calls cost money. A run of the agent on the 20-question smoke set makes about 100 to 200 model calls; a
run on the test split makes about 15 times as many. Start small:

```python
from evalkit import get_run, score, summary
from evalkit.gate import smoke_ids
summary(score(get_run(env, "agent", split=None, ids=smoke_ids())))
```

Runs are saved in `exercises/outputs/runs/` and reused, so a second look at the same run costs nothing.

### Another provider

Write a class with the same three methods as `AnthropicClient`, and pass it in:

- `turn(system, messages, tools)` returns a `ModelTurn` (text, tool calls, the provider's raw content, token
  counts);
- `assistant_message(turn)` and `tool_results_message(results)` build that provider's message shapes.

```python
from kestrel_assistant import ToolAgent
agent = ToolAgent(env, client=MyProviderClient())
```

The agent loop, the tools, the response and every metric stay the same. `tests/test_assistant.py` runs the
loop against a scripted client, which is a template for testing your own.

## The workbench (MCP server)

![The workbench architecture](figures/workbench-architecture.png)

Start it with one script, which prints how to connect each host:

```bash
system-under-evaluation/start_mcp.sh                 # streamable HTTP on http://127.0.0.1:8765/mcp
system-under-evaluation/start_mcp.sh --port 9000     # another port
system-under-evaluation/start_mcp.sh --ttl 120       # sandboxes live 120 s (default 600)
system-under-evaluation/start_mcp.sh --stdio         # for hosts that start the server themselves
system-under-evaluation/start_mcp.sh --manifest      # print the manifest and exit
```

On Windows use `start_mcp.ps1` with the same options. Run `setup.sh` (or `setup.ps1`) first.

| Host | Connect with |
|---|---|
| Claude Code | `claude mcp add --transport http kestrelmark http://127.0.0.1:8765/mcp` |
| Claude Desktop | Settings › Developer › Edit Config, under `"mcpServers"`: `"kestrelmark": {"command": "/full/path/to/system-under-evaluation/start_mcp.sh", "args": ["--stdio"]}` |
| OpenAI Codex | `~/.codex/config.toml`: `[mcp_servers.kestrelmark]`, `command = "/full/path/to/system-under-evaluation/start_mcp.sh"`, `args = ["--stdio"]` |
| OpenAI Agents SDK | `MCPServerStreamableHttp(params={"url": "http://127.0.0.1:8765/mcp"})` |
| MCP Inspector | `npx @modelcontextprotocol/inspector`, transport Streamable HTTP |

Hosted model APIs that call MCP servers from their own cloud need a public HTTPS address, not `127.0.0.1`.

### What it offers

| MCP | Name | What it does |
|---|---|---|
| tool | `execute(code, sandbox_id="")` | Runs Python in the query's sandbox; the first call opens one and returns its id. Returns what the code printed, any error, the number of connector calls and the seconds left |
| tool | `save_skill(name, description, code, notes="")` | Saves a flow as `skills/<name>/SKILL.md` and `skill.py`; the code defines `run(**kwargs)` |
| tool | `list_skills()` | Saved skills, with their descriptions |
| tool | `get_trace(sandbox_id)` | Every connector call the sandbox made: tool, arguments, success, evidence ids, time |
| tool | `close_sandbox(sandbox_id)` | Removes a sandbox now; its trace stays |
| tool | `get_manifest()` | The manifest (also the resource `kestrel://manifest`) |
| resource | `kestrel://manifest`, `kestrel://skills/{name}` | The manifest; one skill's `SKILL.md` and code |
| prompt | `answer_question(question)` | The question, with instructions to cite evidence and not guess |

Inside a sandbox, code calls the 23 connectors as `tools.<name>(**args)` (for example
`tools.hr_sql(sql="SELECT ...")`), and saved skills as `skills.run(name, **kwargs)`. `help(tools.hr_sql)`
describes a connector.

### How it is built

| File | Part |
|---|---|
| `kestrel_mcp/server.py` | `Workbench` (environment, bridge, sandbox pool, skill store) and the MCP server |
| `kestrel_mcp/sandbox.py` | `SandboxPool`: one `python -I` process per query, empty environment, own working folder, fixed lifetime, per-call timeout, output cap |
| `kestrel_mcp/_runner.py` | The process inside a sandbox (standard library only): runs code in a persistent namespace, provides `tools` and `skills` |
| `kestrel_mcp/bridge.py` | The only way out of a sandbox: checks its token, applies the call budget, calls the environment, logs the call under the sandbox id |
| `kestrel_mcp/skills.py` | `SkillStore`: checks and saves skills |
| `kestrel_mcp/manifest.py` | The manifest: connectors by system and access pattern, sandbox policy, skills |
| `kestrel_mcp/host.py` | `McpAgent`: a minimal MCP host with Claude as the outer loop, a stand-in for the hosts users bring; returns a `Response` that evalkit scores |

A local process is not a security boundary. It keeps this code short and shows the design: no credentials in
the sandbox, one door out, a fixed lifetime. Anything that runs model-written code for real users needs a
container or micro-VM with no network except the bridge, and CPU, memory and time limits.

From Python (notebook `exercises/04b-mcp-workbench.ipynb` does this):

```python
from kestrel_mcp import Workbench, Policy
from kestrel_mcp.host import McpAgent

wb = Workbench(policy=Policy(ttl_s=600))   # starts the environment too
url = wb.serve_in_thread(port=8766)
r = McpAgent(url).answer({"id": "Q0220", "question": "..."})   # needs model credentials
wb.close()
```

Skills are saved in `system-under-evaluation/skills/` by default (`--skills-dir` or `KESTREL_SKILLS_DIR` to
change it). In an evaluation, `McpAgent` offers the model `execute` and `list_skills` only: a skill saved
while answering one question would change the system that answers the next.

## Adding your own system

Any object with `name`, `env` and `answer(question, run_id=None) -> Response` can be evaluated. Pass `run_id`
to every `env.call`, so the call log can be joined to the response. Then run it with
`evalkit.run_system(system, questions, name="my-system")`, and score it with `evalkit.score`.
