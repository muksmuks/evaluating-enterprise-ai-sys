# Data and domain: the Kestrelmark company

Kestrelmark is an invented software company that keeps the records a real one would: staff and customer tables,
support tickets, deals, product documents, meeting transcripts, team chat and pull requests. This folder holds
those records (`kestrelmark/`) and `kestrel_env`, which rebuilds the company's seven systems in memory, each
with the access pattern it would have at work. Chapter 3 of the book describes the domain; notebook
`03-domain-and-data` explores it.

Everything is fictional. The data is released under CC BY 4.0 ([../LICENSE.md](../LICENSE.md)).

![How the company's people and workflows leave behind the artifacts that the questions are built from](figures/system-diagram.png)

## The records

| Source | Count | Where |
|---|---|---|
| Employees | 65 | `kestrelmark/structured/employees.csv` |
| Customers | 40 | `kestrelmark/structured/customers.csv` |
| Support tickets | 200 | `kestrelmark/structured/support_tickets.csv` |
| Deals | 102 | `kestrelmark/structured/deals.csv` |
| Products and releases | 3 products, 15 releases | `kestrelmark/structured/products.csv`, `product_versions.csv` |
| Documents | 45 (administration guides, release notes, design documents, policies) | `kestrelmark/documents/` |
| Meeting transcripts | 41 (product syncs, customer reviews, incident reviews, pricing) | `kestrelmark/meetings/` |
| Chat | 221 threads, 1,335 messages in 7 channels | `kestrelmark/chat/threads.jsonl` |
| Pull requests | 230 in 4 repositories | `kestrelmark/code/pull_requests.jsonl` |

The three products are **Lumen Query** (natural-language questions over a data warehouse), **Driftwood
Catalogue** (a data catalogue with lineage and access requests) and **Beacon Insights** (dashboards, reports
and alerts). The records run from January 2025 to December 2026. The benchmark's "today" is 18 December 2026
(`kestrel_env.TODAY`), so questions about the current state have one right answer.

The questions and their gold answers are in [`../ground-truth/`](../ground-truth/README.md).

## The environment

| System | Holds | Access | Store |
|---|---|---|---|
| HR | Employees and reporting lines | Direct SQL (read-only) | In-memory SQLite |
| Boxshare | 45 documents (330 chunks) | Vector search, metadata filters, fetch by id | In-memory Chroma collection |
| Meetings | 41 transcripts (166 chunks) | Vector search, metadata filters, fetch by id | In-memory Chroma collection |
| CRM | Customers, deals, product catalogue | HTTP API | Its own in-memory SQLite |
| Support | 200 tickets | HTTP API, with keyword search | Its own in-memory SQLite (FTS5) |
| Chat | 221 threads, 1,335 messages | HTTP API, with keyword search | Its own in-memory SQLite (FTS5) |
| Code | 230 pull requests in 4 repositories | HTTP API, with keyword search | Its own in-memory SQLite (FTS5) |

No system can read another's data. To answer "Who is the customer success manager for the customer that
reported …?", an agent has to search Chat, read the thread, then look the customer up in the CRM, just as it
would at work.

```python
from kestrel_env import Environment

with Environment() as env:                      # about 10 seconds: checks the manifest, loads, embeds, starts the APIs
    specs = env.tool_specs()                    # 23 tool definitions, plain JSON Schema
    env.call("hr_sql", sql="SELECT name FROM employees WHERE team = 'Support'", run_id="Q0001")
    env.call("boxshare_search", query="default query timeout", product="Lumen Query",
             status="current", run_id="Q0001")
    env.call("crm_list_customers", name="Harbourline", run_id="Q0001")
    for c in env.calls("Q0001"):                # tool, arguments, success, evidence ids, time
        print(c)
```

When it starts, the environment checks every benchmark file against `../MANIFEST.json`, and refuses to run if
anything changed. Several environments can run in one process, for example a normal one and a slow,
unreliable one; they share the vector collections, which are read-only.

To explore the four APIs in a browser, run them on their own:

```bash
python -m kestrel_env.serve --port 8800         # then open http://127.0.0.1:8800/docs
```

### Tools

`tools.json` lists all 23 tool definitions (also `env.tool_specs()`). They use a neutral JSON Schema form: map
them to whatever format your agent framework expects (notebook 11 shows three), and route each call to
`env.call(name, run_id=..., **arguments)`.

| System | Tools |
|---|---|
| HR | `hr_sql` |
| Boxshare | `boxshare_search`, `boxshare_get`, `boxshare_list` |
| Meetings | `meetings_search`, `meetings_get`, `meetings_list` |
| CRM | `crm_list_customers`, `crm_get_customer`, `crm_list_deals`, `crm_get_deal`, `crm_list_products` |
| Support | `support_list_tickets`, `support_get_ticket`, `support_search` |
| Chat | `chat_list_channels`, `chat_list_threads`, `chat_get_thread`, `chat_search` |
| Code | `code_list_repos`, `code_list_pulls`, `code_get_pull`, `code_search` |

List endpoints page their results (`limit` up to 100, `offset`), as real APIs do. Search endpoints return at
most 50 results.

### Scoring from the call log

Every record a tool returns carries an `evidence_id` in the same form as the questions use (`DOC-0042`,
`employee:E019`, `lumen-query#16`, `CHT-0075`). `env.calls(run_id)` gives, for each call, the tool, its
arguments, whether it succeeded, the evidence ids it returned and how long it took. From that you can score
context recall (did the system reach the right records?) and the trajectory measures of Chapter 6.

### Making it harder

```python
Environment(latency_ms=300, error_rate=0.05, seed=1)
```

`latency_ms` adds a random delay of 0.5 to 1.5 times the value to every API call. `error_rate` makes that share
of API calls fail with HTTP 503. Failures are drawn per call from the seed, the run id, the request and the
attempt number, so a run is reproducible, and a retry gets a fresh draw. Use these options to test whether a
system retries sensibly and still answers within its budget (notebooks 06 and 10).

## Limitations

- **It is small.** About 950 records, against tens of thousands in public benchmarks. It is good for learning
  and for regression tests, not for ranking systems.
- **The texts are short.** The longest is about 6,500 characters, so long-context retrieval is barely tested.
- **Multi-source questions go two or three steps, no further.** Most join a text artifact with a table row.
- **The text is model-written.** It is realistic, but its style is more even than real company records, and
  filler conversations sometimes mention a neighbouring product.
- **No permissions.** Every caller sees everything, so permission-aware retrieval is not tested.

The design follows the kind of benchmark HERB is (heterogeneous enterprise sources, a REST API, many
unanswerable questions). No HERB data was used.
