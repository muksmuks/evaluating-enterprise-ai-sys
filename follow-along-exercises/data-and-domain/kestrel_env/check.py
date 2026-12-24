"""Check that the follow-along setup works: python -m kestrel_env.check

Downloads the embedding model on first use (about 80 MB, cached afterwards), checks
the frozen files against MANIFEST.json, starts every system and calls one tool of
each access pattern.
"""
from __future__ import annotations

import time


def prefetch_embeddings() -> None:
    """Download the default embedding model now, so the notebooks do not wait for it."""
    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
    DefaultEmbeddingFunction()(["warm-up"])


def main() -> None:
    from .data import questions, verify_manifest
    from .env import Environment

    t = time.time()
    prefetch_embeddings()
    print(f"embedding model ready        ({time.time() - t:.1f} s)")
    verify_manifest()
    print(f"frozen files match manifest  ({len(questions())} questions)")
    t = time.time()
    with Environment() as env:
        print(f"environment started          ({time.time() - t:.1f} s, {len(env.tool_specs())} tools)")
        checks = {
            "HR (direct SQL)": env.call("hr_sql", sql="SELECT count(*) AS n FROM employees"),
            "Boxshare (vector database)": env.call("boxshare_search", query="query timeout", k=1),
            "CRM (API)": env.call("crm_list_customers", limit=1),
        }
        for name, result in checks.items():
            status = "error: " + str(result["error"]) if "error" in result else "ok"
            print(f"{name:<29}{status}")
        if any("error" in r for r in checks.values()):
            raise SystemExit(1)
    print("setup complete")


if __name__ == "__main__":
    main()
