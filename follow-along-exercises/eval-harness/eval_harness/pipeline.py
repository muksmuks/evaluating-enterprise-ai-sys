"""The pipeline: the five stages in order, each reading the previous stage's files.

    prepare -> generate -> evaluate -> readout -> publish

Every stage can run on its own (python -m eval_harness <stage>), because each one reads only files. That is
what makes a stage cheap to rerun: a new metric reruns evaluate, a new chart reruns readout, and neither asks
the system or the judge again.
"""
from __future__ import annotations

from .config import RunConfig, RunPaths, load
from .evaluate import evaluate
from .generate import generate
from .prepare import prepare
from .publish import publish
from .readout import readout

STAGES = ("prepare", "generate", "evaluate", "readout", "publish")


def estimate(cfg: RunConfig, questions: int) -> str:
    """The cost of a run before it starts (nothing is called)."""
    from kestrel_assistant import estimate_cost
    from .generate import resolve_model
    n = questions * cfg.system.repeats
    judge_calls = n * (("correctness" in cfg.judge.metrics or "completeness" in cfg.judge.metrics)
                       + ("faithfulness" in cfg.judge.metrics))
    return estimate_cost({"mcp-current-system": n, "judge": judge_calls}, resolve_model(cfg.system.model))


class Harness:
    """One run of one configuration. `Harness("configs/x.yaml").run()` runs every stage."""

    def __init__(self, config: str | RunConfig, run_id: str | None = None, client=None, judge_client=None):
        self.cfg = config if isinstance(config, RunConfig) else load(config)
        self.paths = RunPaths.of(self.cfg, run_id)
        self.client, self.judge_client = client, judge_client      # injected models, for tests
        self.verdicts: dict = {}

    @property
    def run_id(self) -> str:
        return self.paths.root.name

    def prepare(self):
        return prepare(self.cfg, self.paths)

    def generate(self, env=None):
        return generate(self.cfg, self.paths, env=env, client=self.client)

    def evaluate(self, env=None):
        return evaluate(self.cfg, self.paths, env=env, judge_client=self.judge_client)

    def readout(self):
        r = readout(self.cfg, self.paths)
        self.verdicts = r["verdicts"]
        return r

    def publish(self):
        return publish(self.cfg, self.paths, self.verdicts)

    def run(self, stages=STAGES, env=None) -> dict:
        out = {}
        for stage in stages:
            if stage not in STAGES:
                raise ValueError(f"unknown stage {stage!r}; stages are {STAGES}")
            fn = getattr(self, stage)
            out[stage] = fn(env) if stage in ("generate", "evaluate") else fn()
        return out
