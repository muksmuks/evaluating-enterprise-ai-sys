"""The run configuration: one YAML file declares everything a run depends on.

A run is fully described by its configuration plus three fingerprints the harness adds (the frozen
benchmark, the system's code, the harness's own code). Two runs with the same configuration and the same
fingerprints ask the same questions of the same system and score them the same way.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

import yaml

HARNESS_DIR = Path(__file__).resolve().parent
REPO = HARNESS_DIR.parents[1]                       # follow-along-exercises/
DEFAULT_OUTPUT = REPO / "exercises" / "outputs" / "eval-harness"

JUDGE_METRICS = ("correctness", "completeness", "faithfulness")
SLICE_COLUMNS = ("category", "family", "answer_type", "hops", "n_systems", "multi_source", "split")


class ConfigError(ValueError):
    """The run configuration is missing a field or has a value the harness does not accept."""


@dataclass
class DatasetConfig:
    source: str = "kestrelmark"          # kestrelmark: the frozen benchmark; jsonl or csv: a ground-truth file of
                                         # your own, in the ground-truth format of schema.py
    split: str | None = "dev"
    ids: list[str] | None = None         # a subset of the split, e.g. the five sample questions
    path: str | None = None              # for source: jsonl or csv, relative to the configuration file
    origin: str = "internal"             # internal (stays in the history store) or public (may be published)


@dataclass
class McpConfig:
    server: str = "in-process"           # in-process: start the workbench of notebook 04b; or a URL such as
                                         # http://127.0.0.1:8765/mcp for a server started with start_mcp.sh
    mode: str = "code"                   # code: the model writes programs that run in a sandbox (mcp-current-system)
    sandbox_ttl_s: float = 600
    max_turns: int = 12
    skills: str | None = None            # a folder of frozen skills (one sub-folder per skill), relative to this
                                         # file; empty: the system answers with an empty skill store


@dataclass
class SystemConfig:
    name: str = "mcp-current-system"
    mcp: McpConfig = field(default_factory=McpConfig)
    model: str = "cheapest"              # cheapest: the least costly model the key can use, found at run time
    effort: str = "medium"
    repeats: int = 1                     # answer each question this many times (pass^k needs 2 or more)


@dataclass
class JudgeConfig:
    model: str = "cheapest"
    effort: str = "low"
    metrics: list[str] = field(default_factory=lambda: list(JUDGE_METRICS))
    pass_score: int = 70                 # a judge score at or above this counts as a pass


@dataclass
class ReadoutConfig:
    slices: list[str] = field(default_factory=lambda: ["category", "answer_type", "hops"])
    targets: dict = field(default_factory=dict)      # metric -> target, e.g. answer_correctness: 0.8
    compare_with: str = "previous"                   # previous, none, or a run id


@dataclass
class PublishConfig:
    history: bool = True                 # append the run record to the use case's history store
    leaderboard: bool = False            # also add a row to the leaderboard (public datasets only)


@dataclass
class RunConfig:
    name: str
    description: str = ""
    label: str = ""                      # a short name for this configuration in charts, e.g. "medium effort"
    dataset: DatasetConfig = field(default_factory=DatasetConfig)
    system: SystemConfig = field(default_factory=SystemConfig)
    judge: JudgeConfig = field(default_factory=JudgeConfig)
    readout: ReadoutConfig = field(default_factory=ReadoutConfig)
    publish: PublishConfig = field(default_factory=PublishConfig)
    output_dir: str = str(DEFAULT_OUTPUT)
    source_file: str = ""                # where the configuration was read from

    # ------------------------------------------------------------------ identity
    def fingerprint(self) -> str:
        """A hash of every setting that changes what is measured (not where results are written)."""
        d = asdict(self)
        for k in ("description", "label", "output_dir", "source_file", "readout", "publish"):
            d.pop(k)
        mcp = d["system"]["mcp"]
        if mcp.get("skills"):                 # the skills' contents, not where they live, define the system
            mcp["skills"] = skill_store(mcp["skills"])["sha"]
        else:
            mcp.pop("skills", None)           # no skills: the same fingerprint as before the option existed
        return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:8]

    def run_id(self, day: date | None = None) -> str:
        """<name>_<date>_<fingerprint>: the same configuration on the same day resumes the same run."""
        return f"{self.name}_{(day or date.today()).isoformat()}_{self.fingerprint()}"

    def to_dict(self) -> dict:
        return asdict(self)


def skill_store(folder: str | Path) -> dict:
    """The frozen skill store: its skills and a hash of every file in it. Raises ConfigError if a skill is broken."""
    import ast
    root = Path(folder)
    if not root.is_dir():
        raise ConfigError(f"system.mcp.skills: no folder at {root}")
    h, names = hashlib.sha256(), []
    for skill in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
        md, code = skill / "SKILL.md", skill / "skill.py"
        if not (md.is_file() and code.is_file()):
            raise ConfigError(f"system.mcp.skills: {skill.name} needs SKILL.md and skill.py")
        try:
            tree = ast.parse(code.read_text(encoding="utf-8"))
        except SyntaxError as e:
            raise ConfigError(f"system.mcp.skills: {skill.name}/skill.py does not parse: {e}") from None
        if not any(isinstance(n, ast.FunctionDef) and n.name == "run" for n in tree.body):
            raise ConfigError(f"system.mcp.skills: {skill.name}/skill.py must define run(**kwargs)")
        for f in (md, code):
            h.update(f"{skill.name}/{f.name}\n".encode()); h.update(f.read_bytes())
        names.append(skill.name)
    if not names:
        raise ConfigError(f"system.mcp.skills: {root} holds no skills; leave the setting out for an empty store")
    return {"path": str(root), "sha": h.hexdigest()[:12], "skills": names}


def _build(cls, raw: dict | None, where: str):
    raw = raw or {}
    if not isinstance(raw, dict):
        raise ConfigError(f"{where} must be a mapping")
    known = cls.__dataclass_fields__
    unknown = set(raw) - set(known)
    if unknown:
        raise ConfigError(f"{where}: unknown setting(s) {sorted(unknown)}; allowed: {sorted(known)}")
    return cls(**raw)


def from_dict(raw: dict, source_file: str = "") -> RunConfig:
    raw = dict(raw or {})
    if not raw.get("name"):
        raise ConfigError("the run configuration needs a name (it names the use case and its output folder)")
    system = dict(raw.pop("system", {}) or {})
    system["mcp"] = _build(McpConfig, system.get("mcp"), "system.mcp")
    cfg = RunConfig(
        name=str(raw.pop("name")), description=raw.pop("description", ""), label=str(raw.pop("label", "")),
        dataset=_build(DatasetConfig, raw.pop("dataset", None), "dataset"),
        system=_build(SystemConfig, system, "system"),
        judge=_build(JudgeConfig, raw.pop("judge", None), "judge"),
        readout=_build(ReadoutConfig, raw.pop("readout", None), "readout"),
        publish=_build(PublishConfig, raw.pop("publish", None), "publish"),
        source_file=source_file)
    m = cfg.system.mcp
    if m.skills and not Path(m.skills).is_absolute() and source_file:
        m.skills = str((Path(source_file).parent / m.skills).resolve())
    if "output_dir" in raw:
        out = Path(raw.pop("output_dir"))
        cfg.output_dir = str(out if out.is_absolute() or not source_file else (Path(source_file).parent / out).resolve())
    if raw:
        raise ConfigError(f"unknown top-level setting(s) {sorted(raw)}")
    validate(cfg)
    return cfg


def validate(cfg: RunConfig) -> None:
    d, s, j = cfg.dataset, cfg.system, cfg.judge
    if d.source not in ("kestrelmark", "jsonl", "csv"):
        raise ConfigError("dataset.source is kestrelmark, jsonl or csv")
    if d.source in ("jsonl", "csv") and not d.path:
        raise ConfigError(f"dataset.source {d.source} needs dataset.path")
    if d.origin not in ("internal", "public"):
        raise ConfigError("dataset.origin is internal or public")
    if s.name != "mcp-current-system" or s.mcp.mode != "code":
        raise ConfigError("this harness evaluates the system under evaluation: system.name mcp-current-system, mcp.mode code")
    if s.mcp.skills:
        if s.mcp.server != "in-process":
            raise ConfigError("system.mcp.skills needs server: in-process; an external server has its own skill store")
        skill_store(s.mcp.skills)
    if s.repeats < 1:
        raise ConfigError("system.repeats is at least 1")
    bad = set(j.metrics) - set(JUDGE_METRICS)
    if bad:
        raise ConfigError(f"judge.metrics: unknown {sorted(bad)}; choose from {list(JUDGE_METRICS)}")
    bad = set(cfg.readout.slices) - set(SLICE_COLUMNS)
    if bad:
        raise ConfigError(f"readout.slices: unknown {sorted(bad)}; choose from {list(SLICE_COLUMNS)}")
    if cfg.publish.leaderboard and d.origin != "public":
        raise ConfigError("publish.leaderboard needs dataset.origin public: internal results stay internal")


def load(path: str | Path) -> RunConfig:
    path = Path(path)
    if not path.is_file():
        raise ConfigError(f"no run configuration at {path}")
    return from_dict(yaml.safe_load(path.read_text(encoding="utf-8")), source_file=str(path.resolve()))


# ------------------------------------------------------------------ where each stage writes
@dataclass
class RunPaths:
    """outputs/<name>/<run id>/ holds one folder per stage, so each stage's output can be inspected and reused."""
    root: Path

    @classmethod
    def of(cls, cfg: RunConfig, run_id: str | None = None) -> "RunPaths":
        return cls(Path(cfg.output_dir) / cfg.name / (run_id or cfg.run_id()))

    @property
    def use_case(self) -> Path:            # outputs/<name>/: the history of every run of this use case
        return self.root.parent

    def stage(self, name: str) -> Path:
        p = self.root / name
        p.mkdir(parents=True, exist_ok=True)
        return p

    # stage 1: prepare
    evalset = property(lambda s: s.stage("1-evalset") / "evalset.jsonl")
    dataset_card = property(lambda s: s.stage("1-evalset") / "dataset_card.json")
    # stage 2: generate
    responses = property(lambda s: s.stage("2-responses") / "responses.jsonl")
    system_card = property(lambda s: s.stage("2-responses") / "system_card.json")
    # stage 3: evaluate
    scores = property(lambda s: s.stage("3-scores") / "scores.csv")
    judgements = property(lambda s: s.stage("3-scores") / "judgements.jsonl")
    summary = property(lambda s: s.stage("3-scores") / "summary.json")
    review = property(lambda s: s.stage("3-scores") / "review_queue.csv")
    # stage 4: readout
    readout = property(lambda s: s.stage("4-readout"))
    # stage 5: publish
    run_record = property(lambda s: s.root / "run_record.json")
    history = property(lambda s: s.use_case / "history.jsonl")
    leaderboard = property(lambda s: s.use_case.parent / "leaderboard.md")
    config_copy = property(lambda s: s.root / "run_config.json")
