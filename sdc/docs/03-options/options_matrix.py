"""Weighted options matrix (increment 1.8, Day 5 method).

Rerun:  uv run python docs/03-options/options_matrix.py
Scores (1-5, anchored) and weight sets are inputs; evidence for each score is in README.md.
Weights were locked before scoring; the stress tests are run openly afterwards (Day 5 rule).
"""

CRITERIA = ["fit", "cost", "feasibility", "adoption", "security"]

# Scores as we would build each option (Day 5: score the design, not the label).
SCORES = {
    "A. Knowledge Bases": [2, 4, 5, 3, 5],
    "B. Flows": [4, 5, 4, 4, 4],
    "C. Bedrock Agents": [4, 2, 3, 3, 2],
}

# Weight sets from the stakeholders (each sums to 100). W0 is the locked base.
WEIGHTS = {
    "W0 Agreed base (locked)": [30, 15, 20, 15, 20],
    "W1 Head of Settlement Ops": [35, 25, 20, 10, 10],
    "W2 Ops team lead": [25, 10, 15, 30, 20],
    "W3 Compliance officer": [20, 10, 15, 15, 40],
}

# Stress tests, run after scoring (Day 5 Lab 4: fit-, cost- and security-heavy).
STRESS = {
    "Deck example base": [30, 20, 20, 15, 15],
    "Fit-heavy": [50, 10, 15, 15, 10],
    "Cost-heavy": [10, 40, 20, 15, 15],
    "Security-max": [15, 10, 15, 10, 50],
}

# "What would change it" scenarios: change scores, keep the W0 weights.
SCENARIOS = {
    "Spike shows B's fixed path misses messy breaks (B fit 4->3)": {"B. Flows": {"fit": 3}},
    "Drafts rejected in pilot (Q4 < 70%): B, C fit 4->2, adoption 4/3->2": {
        "B. Flows": {"fit": 2, "adoption": 2},
        "C. Bedrock Agents": {"fit": 2, "adoption": 2},
    },
    "C rebuilt on AgentCore + LangGraph (narrow tools, cache control): C cost 3, sec 3, fit 5": {
        "C. Bedrock Agents": {"cost": 3, "security": 3, "fit": 5},
    },
}


def total(scores: list[int], weights: list[int]) -> float:
    assert sum(weights) == 100, weights
    return sum(s * w for s, w in zip(scores, weights, strict=True)) / 100


def table(weight_sets: dict[str, list[int]], scores: dict[str, list[int]] = SCORES) -> None:
    names = list(scores)
    print(
        "| Weight set (fit, cost, feas, adopt, sec) | "
        + " | ".join(n[:2] for n in names)
        + " | Leader | Margin |"
    )
    print("|---|" + "---|" * len(names) + "---|---|")
    for label, w in weight_sets.items():
        totals = {n: total(scores[n], w) for n in names}
        ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
        margin = ranked[0][1] - ranked[1][1]
        cells = " | ".join(f"{totals[n]:.2f}" for n in names)
        print(f"| {label}: {', '.join(map(str, w))} | {cells} | {ranked[0][0][:2]} | {margin:.2f} |")


def main() -> None:
    print("### Stakeholder weight sets\n")
    table(WEIGHTS)
    print("\n### Stress tests\n")
    table(STRESS)
    print("\n### Scenarios (W0 weights)\n")
    base = WEIGHTS["W0 Agreed base (locked)"]
    for label, changes in SCENARIOS.items():
        scores = {k: list(v) for k, v in SCORES.items()}
        for opt, crit in changes.items():
            for c, val in crit.items():
                scores[opt][CRITERIA.index(c)] = val
        totals = {n: total(s, base) for n, s in scores.items()}
        leader = max(totals, key=totals.get)
        print(f"| {label} | " + " | ".join(f"{t:.2f}" for t in totals.values()) + f" | {leader[:2]} |")


if __name__ == "__main__":
    main()
