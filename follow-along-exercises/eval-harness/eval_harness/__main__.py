"""python -m eval_harness <stage | run | estimate> --config CONFIG [--run-id ID]

    python -m eval_harness estimate --config eval-harness/configs/kestrelmark-sample.yaml
    python -m eval_harness run      --config eval-harness/configs/kestrelmark-sample.yaml
    python -m eval_harness readout  --config ...       # rebuild the pages only: no model calls

A stage that needs a model (generate, and the judge in evaluate) uses ANTHROPIC_API_KEY from the environment.
The key is never written to any file the harness produces.
"""
from __future__ import annotations

import argparse
import sys

from .config import ConfigError, load
from .pipeline import STAGES, Harness, estimate


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m eval_harness", description="Run the evaluation harness")
    p.add_argument("command", choices=(*STAGES, "run", "estimate"))
    p.add_argument("--config", required=True, help="the run configuration (YAML)")
    p.add_argument("--run-id", default=None, help="an earlier run to work on (default: today's run of this config)")
    a = p.parse_args(argv)
    try:
        cfg = load(a.config)
    except ConfigError as e:
        print(f"configuration error: {e}", file=sys.stderr)
        return 2
    h = Harness(cfg, a.run_id)
    if a.command == "estimate":
        card = h.prepare()                      # free: reads the ground truth, calls no model
        print(estimate(cfg, card["questions"]))
        return 0
    if a.command in ("generate", "run"):
        from kestrel_assistant import available
        if not available():
            print("generate needs a model: set ANTHROPIC_API_KEY (see MODEL-SETUP.md)", file=sys.stderr)
            return 2
    print(f"run {h.run_id}")
    h.run(STAGES if a.command == "run" else (a.command,))
    return 0


if __name__ == "__main__":
    sys.exit(main())
