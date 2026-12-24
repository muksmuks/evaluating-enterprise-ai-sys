# Using a language model with the notebooks

From notebook 05 on, the system under evaluation is a language model answering questions through the
Kestrelmark MCP workbench (notebook 04b), in two versions: **mcp-current-system** (the model writes code that runs in a
sandbox) and **mcp-baseline** (the model calls one connector per tool call). Those notebooks need an Anthropic
API key. Notebooks 01 to 04 need none, and notebook 04b needs one only for its last section.

To keep the cost to cents, the model notebooks run **five dev questions** (the same five throughout), and use
the **least costly model your key can use**, chosen when the notebook runs (see Step 3). Each notebook prints
a cost estimate before it calls the model, and its actual cost at the end.

| Notebook | What the model does | Runs | Estimated cost |
|---|---|---|---|
| `04b-mcp-workbench` | Claude answers questions through the workbench, then with direct tools (last section only) | about 12 | about USD 0.03 |
| `05-metrics` | Both systems answer the five questions; statistical metrics and an LLM judge score real and constructed answers | 10 + about 100 judge calls | about USD 0.04 |
| `06-agent-metrics` | Repeats for Pass^k, failing APIs, perturbed questions | up to 50 | about USD 0.08 |
| `07-ground-truths` | A model writes SQL and questions; mcp-current-system answers five generated questions | 10 + a few dozen short calls | about USD 0.02 |
| `08-evaluation-harness` | The evaluation harness: mcp-current-system at three effort levels, each question twice, and the judge | 30 + about 60 judge calls | about USD 0.10 |
| `10-ci-pipeline` | The gate, tolerances and drift, mostly from saved runs | 5 to 40 | up to USD 0.05 |
| `11-public-benchmarks` | mcp-current-system answers five extension questions | 5 to 10 | about USD 0.01 |

The estimates use the cost measured on `claude-haiku-5-5` (about USD 0.002 per agent run on these
questions). Runs are saved and reused: notebooks 06, 09 and 10 reuse the runs of 05, and running a notebook
again costs nothing for the saved runs. Cells that say their runs are not saved (perturbed and generated
questions, the judge) call the model each time they run. All the model notebooks together come to well under
USD 1 on that model.

Each of these notebooks has a cell near the top called **A language model, and what it will cost**. If
credentials are already set, it says so, prints the model and the estimate, and the notebook goes on. If not,
it asks for an Anthropic API key in a hidden box. Without a key the notebook stops at that cell with a message
pointing here. The question is asked again in each notebook and after every kernel restart, because the key is
never stored (see [What happens to your key](#what-happens-to-your-key)).

## Step 1: get an API key

1. Go to the Claude Console, <https://console.anthropic.com>, and sign in or create an account. It is
   separate from a claude.ai chat subscription: API use is billed on its own.
2. Add credit under **Billing**. The API is pay-as-you-go, and the smallest top-up is far more than the
   notebooks need: all of them together cost well under USD 1 on the least costly model (see the table above).
3. Optional but recommended: under **Limits**, set a monthly spending limit, for example USD 5. A limit
   protects you whatever happens to the key.
4. Open **API keys** and choose **Create key**. Give it a name you will recognise, such as
   `kestrelmark-notebooks`, so you can revoke this key alone later.
5. Copy the key. It starts with `sk-ant-` and is shown only once. Keep it in a password manager; do not paste
   it into a notebook cell, a chat or an email.

Organisations may manage keys centrally. If your company gives you a key, use that and its rules.

## Step 2: give the key to the notebooks

Choose one way.

**A. Type it when asked (simplest).** Run the notebook. At the **A language model, and what it will cost**
cell, paste the key into the hidden box and press Enter. The cell checks it with a free call and says whether it was accepted.
You will be asked again in the next notebook, or after a kernel restart.

**B. Set it once in the terminal, before starting Jupyter.** Then no notebook asks:

```bash
# macOS and Linux
export ANTHROPIC_API_KEY=sk-ant-...      # in the terminal only; it is not saved anywhere
source .venv/bin/activate
jupyter lab exercises/
```

```powershell
# Windows PowerShell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
.venv\Scripts\Activate.ps1
jupyter lab exercises/
```

The notebooks see the variable only if it was set **before** Jupyter started, in the same terminal. A variable
set afterwards, or in another terminal, is not seen.

**C. VS Code.** Either start VS Code from a terminal where the variable is set (`code .`), or create a file
named `.env` in the `follow-along-exercises/` folder containing one line, `ANTHROPIC_API_KEY=sk-ant-...`, and
restart the kernel. The Python extension reads `.env` into the kernel's environment. The repository's
`.gitignore` already excludes `.env`, so git will not commit it; it is still a file on your disk, so delete it
when you no longer need it.

**D. Sign in without a key.** If you use Anthropic's `ant` command-line tool, `ant auth login` opens a browser
sign-in and stores a profile that the Anthropic SDK finds by itself. Then set `KESTREL_USE_MODEL=1` before
starting Jupyter, so the notebooks know a model is available.

## Step 3 (optional): choose the model

By default the notebooks use the least costly model your key can use. The list of models changes, so it is
never written into the code: `cheapest_model()` in `system-under-evaluation/kestrel_assistant/llm.py` asks the
Models API which models your key can use (a free call), keeps the active ones that are not deprecated, and takes
the newest model in the least costly line (Haiku, then Sonnet, then Opus). Before a key is set, or when the Models API cannot be reached (for a cost estimate, say), the same rule is applied to the models in the price table, which today picks Haiku; the live lookup takes over as soon as the key works. The Models API does not report
prices, so the cost estimate uses a price table in the same file; for a model missing from it, the estimate is
given in tokens only, and you should check the current price list.

To choose a model yourself, set `KESTREL_MODEL` the same way as the key, before starting Jupyter, for example
`export KESTREL_MODEL=claude-sonnet-5-5`. A more capable model costs more, often by ten to forty times, and gives
different results; the run's name records the model, so runs of different models are never mixed up. Comparing
models is part of what the notebooks teach you to measure.

## What happens to your key

The code in this repository handles a key in one way only, and you can check every line of it.

**What the code does**

- The key is put in the environment of the notebook's own Python process (`os.environ`). The official
  Anthropic SDK reads it from there and sends it, in a request header over HTTPS, **only to Anthropic's API**.
  No other server, including the Kestrelmark systems and the MCP workbench, receives it.
- A key typed into the prompt is checked once by listing the available models. That call is free and uses no
  tokens. If Anthropic rejects the key, it is removed from memory at once.
- It is held **in memory only**. It is never printed, logged, written to a file, saved in the notebook or its
  outputs, or put in the run records under `exercises/outputs/`. It is gone when the kernel stops or restarts.
- The prompt uses a hidden input box (`getpass`): what you type is not shown on screen and does not become part
  of the notebook.
- It is **not** passed to the MCP workbench's sandboxes, where model-written code runs. Their environment is
  emptied except for `PATH`, and notebook `04b` prints that environment so you can see it.
- Nothing in the repository sends telemetry; the vector database's telemetry is switched off. Apart from the
  one-time downloads during setup (the Python packages and the embedding model), the only outside service the
  code contacts is Anthropic's API, and only from the cells that use a model.

**What the code cannot promise**

- Code you add to a notebook runs in the same process and could read the variable. Do not print
  `os.environ` or share notebooks that do.
- A `.env` file (option C) is a plain-text file on your disk until you delete it.
- Calls to the API cost money and are billed to the key's account. The spending limit in Step 1 caps that.

**How to check for yourself**

From the `follow-along-exercises/` folder, list every place the code touches credentials:

```bash
grep -rn "ANTHROPIC_API_KEY\|ANTHROPIC_AUTH_TOKEN\|getpass" --include=*.py .
```

The prompt and the check are `ensure_model` and `_check_credentials` in
`system-under-evaluation/kestrel_assistant/llm.py`. The only place a model is called is `AnthropicClient.turn`
in the same file.

**When you are done**

Revoke the key in the Claude Console under **API keys**, and delete any `.env` file you made. Revoking takes
effect at once, wherever the key might be.

## Troubleshooting

| Message | What to do |
|---|---|
| "That key did not work (Anthropic rejected it)" | The key was mistyped, revoked or belongs to another account. Copy it again, or create a new one |
| "That key did not work (this key may not use the API)" | The account or workspace lacks API access or credit. Check **Billing** and the key's workspace |
| "... APIConnectionError" | No connection to Anthropic's API: check the network, proxy or firewall |
| "This notebook evaluates the MCP agents, so it needs a language model" | No key was given. Run the cell again and paste the key, or use option B or C |
| The notebook asks for a key although the variable is set | The variable was set after Jupyter started. Restart Jupyter from the terminal where it is set, or use the prompt |
| "Its price is not in PRICES in llm.py" | The chosen model is newer than the price table. The run works; check the price list, or add the model to `PRICES` |
| Asked for the key in every notebook | Expected with option A. Use option B or C to set it once |

To use another model provider instead, see
[system-under-evaluation/README.md](system-under-evaluation/README.md#another-provider).
