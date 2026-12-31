"""ROI model v1 (increment 1.6, Day 3 method) for the pilot slice, option B.

Rerun:  uv run python docs/02-value/roi_model.py
Every input is an assumption with a source marker: (S) said, (M) measured, (A) assumed.
Benefits are labelled by kind (Day 3): capacity released, cash saved, loss avoided.
"""

from dataclasses import dataclass, replace

USD_TO_INR = 85.0  # (A) same planning rate as docs/03-options/cost_model.py


@dataclass(frozen=True)
class Inputs:
    breaks_per_day: float = 1_200  # (S) ops dashboard
    days_per_year: float = 250  # Day 3 deck worked example
    in_scope_share: float = 0.48  # (S) deck shares SSI 28% + allocation 20%; ops lead says ~55%
    coverage: float = 0.80  # (A) in-scope breaks that get a proposal; rest are exceptions
    minutes_saved: float = 8.0  # (A) to-be map: ~17 -> ~9 hands-on minutes per assisted break
    inr_per_minute: float = 12.0  # (S) sponsor quoting Finance; deck assumes 20 (A)
    # Loss avoided: breaks open after T+2 fall 6% -> 3% (O1 target) on in-scope breaks.
    t2_open_before: float = 0.06  # (S) ageing report
    t2_open_after: float = 0.03  # O1 target (criteria sheet)
    inr_per_fail: float = 0.0  # unknown -> Finance; 0 in the base case (placeholder in upside)
    # Run cost.
    token_inr_per_break: float = 1.82  # option B token model, docs/03-options §6
    platform_inr_per_break: float = 1.0  # (A) Flows, Lambda, logging per break
    vector_store_usd_month: float = 500.0  # Day 4 deck placeholder floor
    support_inr_year: float = 2_400_000  # (A) 0.5 FTE support and evals at ₹4 lakh/month
    # Build cost (one-time).
    build_inr: float = 10_000_000  # (A) see build_breakdown()
    contingency: float = 0.20  # (A) Day 4: state the % on uncertain lines


def build_breakdown() -> list[tuple[str, float]]:
    """Build cost lines (A): replace with the Platform and DevOps effort estimate."""
    return [
        ("Team: 5 people x 3 months at ₹5 lakh/person-month (design, build, evals)", 7_500_000),
        ("Integration: batch file, SSI/trade read access, email linking", 1_000_000),
        ("Security review, red-team and the controls it asks for", 500_000),
        ("Training and rollout for the day-shift team", 1_000_000),
    ]


def model(i: Inputs) -> dict[str, float]:
    in_scope = i.breaks_per_day * i.in_scope_share * i.days_per_year
    assisted = in_scope * i.coverage
    minutes = assisted * i.minutes_saved
    capacity = minutes * i.inr_per_minute
    fails_avoided = in_scope * (i.t2_open_before - i.t2_open_after)
    loss_avoided = fails_avoided * i.inr_per_fail
    benefit = capacity + loss_avoided
    run = (
        in_scope * (i.token_inr_per_break + i.platform_inr_per_break)
        + i.vector_store_usd_month * 12 * USD_TO_INR
        + i.support_inr_year
    )
    net = benefit - run
    build = i.build_inr * (1 + i.contingency)
    return {
        "in_scope_breaks": in_scope,
        "assisted_breaks": assisted,
        "hours_released": minutes / 60,
        "fte_released": minutes / 60 / 1_800,  # (A) ~1,800 productive hours per analyst-year
        "capacity_inr": capacity,
        "fails_avoided": fails_avoided,
        "loss_avoided_inr": loss_avoided,
        "benefit_inr": benefit,
        "run_inr": run,
        "net_inr": net,
        "build_inr": build,
        "payback_months": build / net * 12 if net > 0 else float("inf"),
        "roi_year1": (net - build) / build,
        "roi_3yr": (3 * net - build) / build,
        "run_inr_per_break": run / in_scope,
    }


def m(x: float) -> str:
    return f"₹{x / 1e6:,.2f}M"


BASE = Inputs()

SENSITIVITY: list[tuple[str, str, Inputs]] = [
    ("Analyst cost per minute", "₹12 → ₹20 (deck)", replace(BASE, inr_per_minute=20)),
    ("Analyst cost per minute", "₹12 → ₹10", replace(BASE, inr_per_minute=10)),
    ("Coverage of in-scope breaks", "80% → 60%", replace(BASE, coverage=0.60)),
    ("Minutes saved per assisted break", "8 → 5 (review slower)", replace(BASE, minutes_saved=5)),
    ("In-scope share of breaks", "48% → 55% (ops lead)", replace(BASE, in_scope_share=0.55)),
    (
        "Build cost (before contingency)",
        "₹10M → ₹16.7M (₹20M with contingency)",
        replace(BASE, build_inr=16_666_667),
    ),
    ("Loss avoided added", "₹0 → ₹2,000 per fail (placeholder)", replace(BASE, inr_per_fail=2_000)),
]


def main() -> None:
    r = model(BASE)
    print("## Base case\n")
    for k, v in r.items():
        print(f"{k:20s} {m(v) if k.endswith('_inr') else f'{v:,.2f}'}")
    print("\n## Build lines\n")
    for label, v in build_breakdown():
        print(f"| {label} | {m(v)} |")
    print(f"| Contingency {BASE.contingency:.0%} | {m(BASE.build_inr * BASE.contingency)} |")
    print("\n## Sensitivity (one input at a time)\n")
    print(
        f"| Base case | | {m(r['net_inr'])} | {r['payback_months']:.1f} | {r['roi_year1']:.0%} "
        f"| {r['roi_3yr']:.0%} |"
    )
    for name, change, inp in SENSITIVITY:
        s = model(inp)
        print(
            f"| {name} | {change} | {m(s['net_inr'])} | {s['payback_months']:.1f} "
            f"| {s['roi_year1']:.0%} | {s['roi_3yr']:.0%} |"
        )
    print("\n## Full desk at scale (all six types; deck's 7.8 min is already coverage-weighted)\n")
    scale = model(replace(BASE, in_scope_share=1.0, coverage=1.0, minutes_saved=7.8))
    print(
        f"net {m(scale['net_inr'])}, payback {scale['payback_months']:.1f} months, "
        f"ROI y1 {scale['roi_year1']:.0%}"
    )
    deck = model(
        replace(
            BASE,
            in_scope_share=1.0,
            coverage=1.0,
            minutes_saved=7.8,
            inr_per_minute=20,
            token_inr_per_break=3,
            platform_inr_per_break=2,
            vector_store_usd_month=0,
            support_inr_year=0,
            build_inr=12_000_000,
            contingency=0,
        )
    )
    print(
        f"\nDeck reconciliation (Day 3 worked ROI): benefit {m(deck['benefit_inr'])} (deck ₹46.8M), "
        f"net {m(deck['net_inr'])} (deck ₹45.3M), payback {deck['payback_months']:.1f} months "
        f"(deck ~3), ROI y1 {deck['roi_year1']:.0%} (deck 278%)"
    )


if __name__ == "__main__":
    main()
