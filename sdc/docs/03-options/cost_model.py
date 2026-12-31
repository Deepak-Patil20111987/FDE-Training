"""Token cost model for the three SDC options (increment 1.7).

Rerun:  uv run python docs/03-options/cost_model.py
Every input below is an assumption with a source; results are printed as markdown tables
that are copied into docs/03-options/README.md. Token cost only (no vector store, Flows,
Agents, Lambda or logging charges yet).

Prices are the Day 4 deck teaching numbers (slide 41). Replace them with the Pricing
Calculator figures for the approved region before relying on any result.
"""

import csv
import json
import statistics
from dataclasses import dataclass, field
from pathlib import Path

# ---------------------------------------------------------------- assumptions
BREAKS_PER_DAY = 1_200  # (S) ops dashboard, Day 2 interviews
DAYS_PER_MONTH = 22  # Day 4 deck, slide 37
BREAKS_PER_MONTH = BREAKS_PER_DAY * DAYS_PER_MONTH
USD_TO_INR = 85.0  # (A) planning rate, replace with treasury rate

# USD per 1M tokens. Teaching numbers from Day 4 slide 41.
PRICES = {
    "small": {"in": 0.50, "out": 2.00},
    "large": {"in": 3.00, "out": 15.00},
    "embed": {"in": 0.02, "out": 0.0},  # (A) embedding model, input only
}
CACHE_READ_FACTOR = 0.10  # (A) cached input read = 10% of input price
CACHE_WRITE_FACTOR = 1.25  # (A) cache write = 125% of input price
CACHE_WRITE_SHARE = 0.02  # (A) share of calls that write the cache (5-min TTL, ~2 breaks/min)
BATCH_DISCOUNT = 0.50  # (A) batch inference price = 50% of on-demand


@dataclass
class Step:
    name: str
    model: str
    tokens_in: int  # total input tokens per call (including any cached prefix)
    tokens_out: int  # total output tokens per call (including reasoning)
    calls_per_break: float  # share of breaks x calls per affected break
    cached_prefix: int = 0  # static prefix tokens served from cache
    reasoning_out: int = 0  # part of tokens_out that is reasoning (billed as output)
    note: str = ""

    def monthly_tokens(self) -> tuple[float, float]:
        calls = self.calls_per_break * BREAKS_PER_MONTH
        return calls * self.tokens_in, calls * self.tokens_out

    def monthly_cost(self, use_cache: bool = True) -> float:
        p = PRICES[self.model]
        calls = self.calls_per_break * BREAKS_PER_MONTH
        cached = self.cached_prefix if use_cache else 0
        uncached_in = self.tokens_in - cached
        cache_cost = (
            cached
            * p["in"]
            * ((1 - CACHE_WRITE_SHARE) * CACHE_READ_FACTOR + CACHE_WRITE_SHARE * CACHE_WRITE_FACTOR)
        )
        per_call = (uncached_in * p["in"] + cache_cost + self.tokens_out * p["out"]) / 1e6
        return calls * per_call


@dataclass
class Option:
    name: str
    steps: list[Step] = field(default_factory=list)

    def monthly(self, use_cache: bool = True) -> float:
        return sum(s.monthly_cost(use_cache) for s in self.steps)

    def per_break(self, use_cache: bool = True) -> float:
        return self.monthly(use_cache) / BREAKS_PER_MONTH


# ---------------------------------------------------------------- option A
# Bedrock Knowledge Base, RetrieveAndGenerate. Answers only; no drafts, no actions.
# Deck: 3 questions for 80% of breaks, 3,500 in / 300 out on the large model.
# SDC: + session history (Q2 carries Q1, Q3 carries Q1+Q2: avg 350 tokens).
QUESTIONS_PER_BREAK = 0.80 * 3
OPTION_A = Option(
    "A. Knowledge-base copilot (Bedrock Knowledge Bases)",
    [
        Step(
            "query embedding", "embed", 50, 0, QUESTIONS_PER_BREAK, note="question embedded for vector search"
        ),
        Step(
            "retrieve and generate",
            "large",
            3_900,
            300,
            QUESTIONS_PER_BREAK,
            note="500 template + 50 question + 350 history + 3,000 retrieved (5 x 600)",
        ),
        Step(
            "SOP ingest / re-sync",
            "embed",
            120_000 * 4 / BREAKS_PER_MONTH,
            0,
            1,
            note="40 SOPs x 3,000 tokens, re-synced 4x a month, spread per break",
        ),
    ],
)

# ---------------------------------------------------------------- option B
# Bedrock Flows: fixed path, one job per prompt node; a person approves anything sent.
# Allocation breaks (20%) take a condition node to a rule (Lambda), so no answer call.
OPTION_B = Option(
    "B. Deterministic workflow (Bedrock Flows)",
    [
        Step(
            "classify (prompt node)", "small", 1_500, 50, 1.00, note="1,000 instructions+examples, 500 break"
        ),
        Step(
            "extract fields (prompt node)",
            "small",
            1_200,
            150,
            0.40,
            note="breaks arriving with email/confirmation text",
        ),
        Step(
            "KB retrieve (KB node, retrieve only)",
            "embed",
            50,
            0,
            0.80,
            note="query embedding; retrieved text goes to the answer node",
        ),
        Step(
            "answer from SOP (prompt node)",
            "large",
            5_500,
            400,
            0.80,
            cached_prefix=2_000,
            note="2,000 static (500 instructions, 1,000 policy rules, 500 schema/example) "
            "+ 500 break + 3,000 SOP",
        ),
        Step(
            "draft message (prompt node)",
            "large",
            1_800,
            350,
            0.60,
            note="600 tone rubric/template, 400 break+trade, 800 answer",
        ),
    ],
)

# ---------------------------------------------------------------- option C
# Bedrock Agents: one orchestration model (large) loops reason -> tool -> observe.
# Every orchestration call re-sends the static prefix (instructions, orchestration template,
# action-group schemas, KB description = 3,000 tokens) plus a growing scratchpad.
STATIC = 3_000
OPTION_C = Option(
    "C. Agent with approval gate (Bedrock Agents)",
    [
        Step(
            "orch 1: plan, call get_trade",
            "large",
            STATIC + 500,
            300,
            1.00,
            cached_prefix=STATIC,
            reasoning_out=250,
            note="+500 break",
        ),
        Step(
            "orch 2: call get_ssi",
            "large",
            STATIC + 1_200,
            300,
            1.00,
            cached_prefix=STATIC,
            reasoning_out=250,
            note="+ scratchpad 300 + trade result 400",
        ),
        Step(
            "orch 3: call knowledge base",
            "large",
            STATIC + 1_900,
            250,
            1.00,
            cached_prefix=STATIC,
            reasoning_out=200,
            note="+ scratchpad + SSI result 400",
        ),
        Step("KB response generation", "large", 3_500, 300, 1.00, note="500 template + 3,000 retrieved"),
        Step("KB query embedding", "embed", 50, 0, 1.00),
        Step(
            "orch 4: propose + draft",
            "large",
            STATIC + 2_450,
            750,
            1.00,
            cached_prefix=STATIC,
            reasoning_out=300,
            note="+ KB answer 300; 450 draft",
        ),
        Step(
            "orch 5-6: extra tool turns (complex breaks)",
            "large",
            STATIC + 3_600,
            300,
            0.20 * 2,
            cached_prefix=STATIC,
            reasoning_out=250,
            note="corporate action 9% + insufficient securities 11%: 2 more turns",
        ),
        Step(
            "orch 7: resume after approval, act + log",
            "large",
            STATIC + 3_300,
            150,
            0.60,
            cached_prefix=STATIC,
            reasoning_out=50,
            note="return of control with approval",
        ),
    ],
)

OPTIONS = [OPTION_A, OPTION_B, OPTION_C]


# ---------------------------------------------------------------- sensitivity
def sensitivity() -> list[tuple[str, str, float, float]]:
    """Change one input at a time; returns (option, change, base, new)."""
    rows = []
    base_b = OPTION_B.monthly()

    def with_steps(opt: Option, steps: list[Step]) -> float:
        return Option(opt.name, steps).monthly()

    def replace(step: Step, **kw) -> Step:
        return Step(**{**step.__dict__, **kw})

    b = OPTION_B.steps
    rows.append(
        (
            "B",
            "Classify on the large model",
            base_b,
            with_steps(OPTION_B, [replace(b[0], model="large"), *b[1:]]),
        )
    )
    rows.append(
        (
            "B",
            "Retrieved SOP text doubles (3,000 -> 6,000)",
            base_b,
            with_steps(OPTION_B, [*b[:3], replace(b[3], tokens_in=8_500), b[4]]),
        )
    )
    rows.append(("B", "No prompt caching", base_b, OPTION_B.monthly(use_cache=False)))
    rows.append(("B", "Twice the volume", base_b, base_b * 2))

    a = OPTION_A.steps
    base_a = OPTION_A.monthly()
    rows.append(
        (
            "A",
            "Retrieved text doubles (5 -> 10 chunks)",
            base_a,
            with_steps(OPTION_A, [a[0], replace(a[1], tokens_in=6_900), a[2]]),
        )
    )
    rows.append(("A", "5 questions per break instead of 3", base_a, base_a * 5 / 3))

    c = OPTION_C.steps
    base_c = OPTION_C.monthly()
    rows.append(("C", "No prompt caching", base_c, OPTION_C.monthly(use_cache=False)))
    rows.append(
        (
            "C",
            "Extended thinking: +1,000 reasoning tokens per orchestration call",
            base_c,
            with_steps(
                OPTION_C,
                [
                    s if not s.name.startswith("orch") else replace(s, tokens_out=s.tokens_out + 1_000)
                    for s in c
                ],
            ),
        )
    )
    extra = replace(c[6], calls_per_break=1.0, note="")
    rows.append(("C", "One extra tool turn on every break", base_c, with_steps(OPTION_C, [*c, extra])))
    rows.append(
        (
            "C",
            "Static prefix grows 3,000 -> 5,000 (more tools)",
            base_c,
            with_steps(
                OPTION_C,
                [
                    replace(s, tokens_in=s.tokens_in + 2_000, cached_prefix=5_000) if s.cached_prefix else s
                    for s in c
                ],
            ),
        )
    )
    return rows


def reconcile_with_deck() -> tuple[float, float]:
    """Re-run A and B with the deck's own inputs to prove the method (expect ~$950 / ~$666)."""
    a = Option("A", [Step("ask", "large", 3_500, 300, QUESTIONS_PER_BREAK)]).monthly()
    b = Option(
        "B",
        [
            Step("classify", "small", 1_500, 50, 1.0),
            Step("answer", "large", 4_000, 400, 1.0),
            Step("draft", "large", 1_800, 350, 0.6),
        ],
    ).monthly()
    return a, b


# ---------------------------------------------------------------- output
def main() -> None:
    print(f"Breaks/month: {BREAKS_PER_MONTH:,}\n")
    for opt in OPTIONS:
        print(f"### {opt.name}\n")
        print(
            "| Step | Model | In/call | Out/call | Cached prefix | Calls/break | "
            "In M/month | Out M/month | $/month |"
        )
        print("|---|---|---|---|---|---|---|---|---|")
        for s in opt.steps:
            tin, tout = s.monthly_tokens()
            print(
                f"| {s.name} | {s.model} | {s.tokens_in:,.0f} | {s.tokens_out:,} | "
                f"{s.cached_prefix:,} | {s.calls_per_break:.2f} | {tin / 1e6:,.2f} | "
                f"{tout / 1e6:,.2f} | {s.monthly_cost():,.2f} |"
            )
        print(
            f"\nTotal ${opt.monthly():,.2f}/month (uncached ${opt.monthly(False):,.2f}); "
            f"${opt.per_break():.4f}/break = INR {opt.per_break() * USD_TO_INR:.2f}\n"
        )

    print("### Sensitivity\n")
    for o, change, base, new in sensitivity():
        print(f"| {o} | {change} | {new - base:+,.0f} | {new:,.0f} |")
    a, b = reconcile_with_deck()
    print(f"\nDeck reconciliation: A ${a:,.0f} (deck $950), B ${b:,.0f} (deck $666)")
    print_calibration()


# ---------------------------------------------------------------- calibration to the data pack
DATA_DIR = Path(__file__).resolve().parents[2] / "data"
CHARS_PER_TOKEN = 4  # Day 4 deck rule of thumb; the model's usage field gives the true count
BREAK_VISIBLE = ["break_id", "trade_id", "counterparty_id", "source", "description"]
TRADE_VISIBLE = [
    "trade_id",
    "trade_date",
    "settlement_date",
    "isin",
    "security_name",
    "asset_class",
    "side",
    "quantity",
    "price",
    "currency",
    "counterparty_id",
    "is_block",
    "accounts",
]


def _rows(name: str) -> list[dict]:
    with (DATA_DIR / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def measure_pack() -> dict[str, float]:
    """Token sizes (chars/4) of what each step would actually see, from data/*.csv."""
    trades, ssis, breaks = _rows("trades.csv"), _rows("ssi.csv"), _rows("breaks.csv")

    def tok(text: str) -> float:
        return len(text) / CHARS_PER_TOKEN

    emails = [tok(b["counterparty_email"]) for b in breaks if b["counterparty_email"]]
    return {
        "break": statistics.mean(tok(json.dumps({k: b[k] for k in BREAK_VISIBLE})) for b in breaks),
        "trade": statistics.mean(tok(json.dumps({k: t[k] for k in TRADE_VISIBLE})) for t in trades),
        "ssi": statistics.mean(tok(json.dumps({**s, "account": "[REDACTED]"})) for s in ssis),
        "email_when_present": statistics.mean(emails),
        "email_share": len(emails) / len(breaks),
        "draft_share": sum(b["draft_sent"] == "Y" for b in breaks) / len(breaks),
        "allocation_share": sum(b["break_type"] == "missing_or_wrong_allocation" for b in breaks)
        / len(breaks),
        "complex_share": sum(
            b["break_type"] in ("insufficient_securities", "corporate_action_impact") for b in breaks
        )
        / len(breaks),
        "sop_corpus": sum(tok(p.read_text(encoding="utf-8")) for p in (DATA_DIR / "sops").glob("*.md")),
        "tickets": len(breaks),
    }


def calibrated_options(m: dict[str, float]) -> list[Option]:
    """B and C with measured break/tool/draft inputs; instructions, SOP text and email length stay (A).

    Synthetic emails are short templates and the 3 SOPs are stubs (3 of 40), so email length keeps the
    (A) allowance of 300 tokens and retrieved SOP text keeps 3,000 tokens.
    """
    email = 300 * m["email_share"]  # (A) allowance per email x (M) share of breaks with an email
    brk = round(m["break"] + email)
    trade, ssi = round(m["trade"]), round(m["ssi"])
    answer_share = 1 - m["allocation_share"]
    b = Option(
        "B (calibrated)",
        [
            Step("classify (prompt node)", "small", 1_000 + brk, 50, 1.00),
            Step("extract fields (prompt node)", "small", 1_200, 150, 0.40),
            Step("KB retrieve (KB node)", "embed", 50, 0, answer_share),
            Step(
                "answer from SOP (prompt node)",
                "large",
                2_000 + brk + trade + ssi + 3_000,
                400,
                answer_share,
                cached_prefix=2_000,
            ),
            Step("draft message (prompt node)", "large", 600 + brk + trade + 800, 350, m["draft_share"]),
        ],
    )
    o1 = STATIC + brk
    o2 = o1 + 300 + trade
    o3 = o2 + 300 + ssi
    o4 = o3 + 250 + 300
    c = Option(
        "C (calibrated)",
        [
            Step(
                "orch 1: plan, call get_trade",
                "large",
                o1,
                300,
                1.00,
                cached_prefix=STATIC,
                reasoning_out=250,
            ),
            Step("orch 2: call get_ssi", "large", o2, 300, 1.00, cached_prefix=STATIC, reasoning_out=250),
            Step(
                "orch 3: call knowledge base", "large", o3, 250, 1.00, cached_prefix=STATIC, reasoning_out=200
            ),
            Step("KB response generation", "large", 3_500, 300, 1.00),
            Step("KB query embedding", "embed", 50, 0, 1.00),
            Step("orch 4: propose + draft", "large", o4, 750, 1.00, cached_prefix=STATIC, reasoning_out=300),
            Step(
                "orch 5-6: extra tool turns",
                "large",
                o4 + 750,
                300,
                m["complex_share"] * 2,
                cached_prefix=STATIC,
                reasoning_out=250,
            ),
            Step(
                "orch 7: resume after approval",
                "large",
                o4 + 850,
                150,
                m["draft_share"],
                cached_prefix=STATIC,
                reasoning_out=50,
            ),
        ],
    )
    return [OPTION_A, b, c]


def pack_workloads(opts: list[Option], m: dict[str, float]) -> list[tuple[str, float, float, float]]:
    """Cost of running each option over the data pack: (option, backtest $, evals $/month, batch evals)."""
    out = []
    for o in opts:
        pb = o.per_break()
        backtest = pb * m["tickets"]  # every ticket in breaks.csv once
        evals = pb * 40 * 20  # 40-case golden set x ~20 PR runs a month
        out.append((o.name, backtest, evals, evals * BATCH_DISCOUNT))
    return out


def print_calibration() -> None:
    m = measure_pack()
    print("\n### Measured from the data pack (chars / 4)\n")
    for k, v in m.items():
        print(f"| {k} | {v:,.3f} |" if v < 1 else f"| {k} | {v:,.0f} |")
    print("\n### Calibrated results vs base\n")
    for base, cal in zip(OPTIONS, calibrated_options(m), strict=True):
        print(
            f"| {base.name[:2]} | base ${base.monthly():,.0f} | calibrated ${cal.monthly():,.0f} "
            f"(uncached ${cal.monthly(False):,.0f}) | ${cal.per_break():.4f}/break = "
            f"INR {cal.per_break() * USD_TO_INR:.2f} |"
        )
    for name, cal in [("B", calibrated_options(m)[1]), ("C", calibrated_options(m)[2])]:
        print(f"\n#### {name} calibrated steps\n")
        for s in cal.steps:
            print(
                f"| {s.name} | {s.model} | {s.tokens_in:,.0f} | {s.tokens_out:,} | {s.cached_prefix:,} "
                f"| {s.calls_per_break:.2f} | {s.monthly_cost():,.2f} |"
            )
    print("\n### Workloads on the pack (calibrated)\n")
    for name, backtest, evals, batch in pack_workloads(calibrated_options(m), m):
        print(f"| {name[:2]} | ${backtest:,.2f} | ${evals:,.2f} | ${batch:,.2f} |")


if __name__ == "__main__":
    main()
