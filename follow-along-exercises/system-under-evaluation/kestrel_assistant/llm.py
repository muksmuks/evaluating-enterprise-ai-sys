"""A small adapter between the agent (or a judge) and a language model provider.

The agent and the judge only call `ModelClient.turn()`. To use another provider,
write a class with the same method and pass it in: nothing else changes.

The included client uses the Anthropic Messages API. It needs credentials, for
example the ANTHROPIC_API_KEY environment variable, or a sign-in with `ant auth login`
plus KESTREL_USE_MODEL=1. The model is the least costly one the account can use, found at run
time by `cheapest_model()` because the list of models changes; set KESTREL_MODEL to choose
another. `available()` says whether credentials are configured; `estimate_cost()` gives a
notebook's expected cost before it runs.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

# USD per million tokens (input, output), prompts under 100K tokens. Check current prices before relying on them.
# USD per million tokens (input, output), list prices for prompts up to 100K tokens. Check the current price
# list before relying on them; a model not listed here is reported in tokens only.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-opus-5": (5.00, 25.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-sonnet-5": (2.00, 10.00),
    "claude-sonnet-4-6": (3.00, 15.00),
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-haiku-4-5": (1.00, 5.00),
}


def price(model: str) -> tuple[float, float] | None:
    """The model's price, also for a dated id such as claude-haiku-4-5-20251001."""
    if model in PRICES:
        return PRICES[model]
    base = re.sub(r"-\d{8}$", "", model)
    return PRICES.get(base)
# Model lines from least to most costly. The Models API reports each model's line but not its price, so the
# cheapest model is the newest active one in the cheapest line available. Lines not listed here come last.
LINE_ORDER = ["haiku", "sonnet", "opus"]
# Typical tokens per question for one run (input, output), measured on the five sample questions with
# claude-haiku-5-5 (code 38K/1.4K, direct 22K/0.7K, rounded up). Most input is read from the prompt cache, so
# estimates that price it all as fresh input are on the safe side.
TOKENS_PER_RUN = {"mcp-current-system": (40_000, 1_500), "mcp-baseline": (25_000, 800), "judge": (1_500, 150)}
# Models that accept server-side fallback after a policy decline (sent as a beta field).
FALLBACK_MODELS = {"claude-opus-5-5", "claude-sonnet-5-5"}


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class ModelTurn:
    text: str
    tool_calls: list[ToolCall]
    content: list = field(default_factory=list)   # provider's raw content, sent back unchanged next turn
    stop_reason: str = ""
    input_tokens: int = 0         # all input tokens, cached or not
    output_tokens: int = 0
    model: str = ""
    cache_read_tokens: int = 0    # part of input_tokens read from the prompt cache (billed at 0.1x)
    cache_write_tokens: int = 0   # part of input_tokens written to the prompt cache (billed at 1.25x)


def available() -> bool:
    """True when the default client has credentials: an API key or token in the environment, or
    KESTREL_USE_MODEL=1 for other sign-ins (such as `ant auth login`) that the SDK finds by itself."""
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")
                or os.environ.get("KESTREL_USE_MODEL") == "1")


GUIDE = "MODEL-SETUP.md at the top of the repository"
_cheapest: str | None = None


def _version(model: str) -> tuple[int, ...]:
    """claude-haiku-5-5 -> (5, 5); a dated id's date is ignored."""
    return tuple(int(x) for x in re.findall(r"-(\d{1,2})(?=-|$)", re.sub(r"-\d{8}$", "", model)))


def offline_cheapest() -> str:
    """The cheapest model when the Models API cannot be asked (no credentials yet, or no network).

    The same rule as cheapest_model(), applied to the models in PRICES: the newest model in the least costly
    line, then the lowest price. It is not cached, so the live lookup runs as soon as credentials exist."""
    rank = {line: i for i, line in enumerate(LINE_ORDER)}

    def key(model):
        line = model.split("-")[1] if model.count("-") >= 1 else ""
        return rank.get(line, len(rank)), tuple(-v for v in _version(model)), sum(PRICES[model])
    return min(PRICES, key=key)


def cheapest_model(refresh: bool = False) -> str:
    """The least costly model this account can use: the newest active model in the cheapest line.

    KESTREL_MODEL overrides it. The answer is looked up once per session (listing models is free)."""
    global _cheapest
    if os.environ.get("KESTREL_MODEL"):
        return os.environ["KESTREL_MODEL"]
    if _cheapest and not refresh:
        return _cheapest
    try:
        import anthropic
        models = [m for m in anthropic.Anthropic().models.list(limit=100)
                  if getattr(m, "lifecycle", "active") == "active" and not getattr(m, "deprecated_at", None)]
    except Exception:              # no credentials or no network: fall back, and let the first call report it
        return offline_cheapest()
    if not models:
        return offline_cheapest()
    rank = {line: i for i, line in enumerate(LINE_ORDER)}
    best = min(models, key=lambda m: (rank.get(getattr(m, "line", "") or "", len(rank)),
                                      -m.created_at.timestamp()))
    _cheapest = best.id
    return _cheapest


def estimate_cost(plan: dict[str, int], model: str | None = None) -> str:
    """A cost estimate before running: plan maps a kind of run ("mcp-current-system", "mcp-baseline", "judge") to a count."""
    model = model or cheapest_model()
    tin = sum(TOKENS_PER_RUN[k][0] * n for k, n in plan.items())
    tout = sum(TOKENS_PER_RUN[k][1] * n for k, n in plan.items())
    runs = ", ".join(f"{n} {k}" for k, n in plan.items())
    if price(model):
        usd = cost_usd(model, tin, tout)
        return (f"Estimate for {model}: {runs} runs, about {tin / 1e6:.2f}M input and {tout / 1e3:.0f}K output tokens, "
                f"about USD {usd:.2f} (up to twice that if answers run long). Saved runs are reused at no cost.")
    return (f"Estimate for {model}: {runs} runs, about {tin / 1e6:.2f}M input and {tout / 1e3:.0f}K output tokens. "
            f"Its price is not in PRICES in llm.py: check the current price list before running.")


def ensure_model(ask: bool = True) -> bool:
    """Make a model available for this notebook session, or decide to run without one.

    Uses credentials that are already set (see `available()`). Otherwise asks for an Anthropic API key
    in a hidden input box; pressing Enter skips, and the model cells then print a note instead of running.

    What happens to a key typed here: it is put in this Python process's environment
    (os.environ["ANTHROPIC_API_KEY"]), where the Anthropic SDK reads it and sends it, in a request header,
    only to Anthropic's API. It is checked once with a call that lists models (no tokens, no cost). It is
    never printed, logged, written to a file or to the notebook, or passed to the MCP workbench or its
    sandboxes, and it is gone when the kernel stops. A key that Anthropic rejects is discarded at once.
    """
    if available():
        print(f"Language model: credentials found in the environment. Model cells will use {cheapest_model()}, "
              f"the least costly model available (set KESTREL_MODEL to choose another).")
        return True
    key = ""
    if ask and os.environ.get("KESTREL_NO_PROMPT") != "1":
        import getpass
        try:
            key = getpass.getpass("Anthropic API key (hidden; press Enter to skip): ").strip()
        except Exception:      # no way to ask (a batch run, CI, a front end without input): run without
            key = ""
    if not key:
        print(f"No language model for this session: the model cells will print a note instead of running.\n"
              f"To use one, see {GUIDE}, then run this cell again.")
        return False
    os.environ["ANTHROPIC_API_KEY"] = key
    del key
    problem = _check_credentials()
    if problem:
        os.environ.pop("ANTHROPIC_API_KEY", None)
        print(f"That key did not work ({problem}), so it was discarded. Check it in the Claude Console and run "
              f"this cell again; see {GUIDE}.")
        return False
    print("Key accepted for this session only. It is held in memory, never shown or saved, and is gone when the "
          f"kernel restarts. Model cells will use {cheapest_model(refresh=True)}, the least costly model available.")
    return True


def _check_credentials() -> str:
    """'' if Anthropic accepts the credentials; otherwise a short reason. Lists models: free, no tokens."""
    try:
        import anthropic
        anthropic.Anthropic().models.list(limit=1)
        return ""
    except Exception as e:      # report the kind of failure only: never echo request details
        status = getattr(e, "status_code", None)
        return {401: "Anthropic rejected it", 403: "this key may not use the API"}.get(
            status, f"{type(e).__name__}{f', HTTP {status}' if status else ''}")


def cost_usd(model: str, input_tokens: int, output_tokens: int, cache_read: int = 0, cache_write: int = 0) -> float:
    """Cost at list price. input_tokens includes cache_read and cache_write, which are billed at 0.1x and 1.25x."""
    pin, pout = price(model) or (0.0, 0.0)
    plain = input_tokens - cache_read - cache_write
    return round((plain + 0.1 * cache_read + 1.25 * cache_write) / 1e6 * pin + output_tokens / 1e6 * pout, 6)


def turn_cost(model: str, turn: "ModelTurn") -> float:
    return cost_usd(model, turn.input_tokens, turn.output_tokens, turn.cache_read_tokens, turn.cache_write_tokens)


class AnthropicClient:
    """ModelClient for the Anthropic Messages API."""

    def __init__(self, model: str | None = None, effort: str = "medium", max_tokens: int = 4096):
        import anthropic
        self.client = anthropic.Anthropic()
        self.model = model or cheapest_model()
        self.effort = effort
        self.max_tokens = max_tokens

    def turn(self, system: str, messages: list[dict], tools: list[dict] | None = None) -> ModelTurn:
        body: dict = {"output_config": {"effort": self.effort}, "cache_control": {"type": "ephemeral"}}
        headers: dict = {}
        if self.model in FALLBACK_MODELS:
            headers["anthropic-beta"] = "server-side-fallback-2026-07-01"
            body["fallbacks"] = "default"
        kwargs = dict(model=self.model, max_tokens=self.max_tokens, system=system, messages=messages,
                      extra_headers=headers, extra_body=body)
        if tools:
            kwargs["tools"] = [{"name": t["name"], "description": t["description"], "input_schema": t["parameters"]}
                               for t in tools]
        r = self.client.messages.create(**kwargs)
        text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        calls = [ToolCall(b.id, b.name, dict(b.input)) for b in r.content if getattr(b, "type", "") == "tool_use"]
        read = getattr(r.usage, "cache_read_input_tokens", 0) or 0
        write = getattr(r.usage, "cache_creation_input_tokens", 0) or 0
        return ModelTurn(text=text, tool_calls=calls, content=list(r.content), stop_reason=r.stop_reason or "",
                         input_tokens=r.usage.input_tokens + read + write, output_tokens=r.usage.output_tokens,
                         model=r.model, cache_read_tokens=read, cache_write_tokens=write)

    # Message shapes for this provider, so the agent loop stays provider-neutral.
    @staticmethod
    def assistant_message(turn: ModelTurn) -> dict:
        return {"role": "assistant", "content": turn.content}

    @staticmethod
    def tool_results_message(results: list[tuple[ToolCall, str, bool]]) -> dict:
        return {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": c.id, "content": out, **({"is_error": True} if err else {})}
            for c, out, err in results]}
