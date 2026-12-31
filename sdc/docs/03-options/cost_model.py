"""Token cost model for the three SDC options (increment 1.7).

Rerun:  uv run python docs/03-options/cost_model.py
Every input below is an assumption with a source; results are printed as markdown tables
that are copied into docs/03-options/README.md. Token cost only (no vector store, Flows,
Agents, Lambda or logging charges yet).

Prices are the Day 4 deck teaching numbers (slide 41). Replace them with the Pricing
Calculator figures for the approved region before relying on any result.
"""

from dataclasses import dataclass, field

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


if __name__ == "__main__":
    main()
