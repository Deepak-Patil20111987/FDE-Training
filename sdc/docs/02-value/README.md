# 02-value: Success criteria (increment 1.4)

> **SYNTHETIC.** Northbridge Securities is fictional. Every figure comes from the role-played discovery interviews in [`../01-discovery/interviews/`](../01-discovery/interviews/README.md) or is an explicit team assumption.
>
> **Scope for now:** success criteria only. The process maps, ROI model (1.6) and token/cost model (1.7) will be added here later.

**Status:** Draft v0.1, for confirmation by the client role-players on Day 3 (increment 1.5).

**Baseline markers:** **(S)** said in an interview · **(M)** measured from data · **(A)** assumed by the team. Every (S) and (A) baseline must become (M) before the Sprint 4 eval report. Run the ticket baseline check from the Day 2 deck on the 300 historical tickets.

---

## 1. What we heard (the success words)

| Stakeholder | Success words, verbatim | What must never happen |
|---|---|---|
| Head of Settlement Ops (sponsor) | "fewer fails", "lower cost per break", "no new risk", "analysts stop doing copy-paste", "fully automated" | "A fail. Penalties, and a client on the phone. Or worse, we pay to the wrong account." |
| Ops team lead | "analysts stay in control", "cuts the mailbox digging", "drafts I don't have to rewrite", "shows where it got the answer", "juniors ramp faster" | "If it's wrong once on an account number, nobody touches it again." |
| Compliance officer | "four eyes", "full audit trail", "explainable", "never on its own", "fewer near-misses" | A message or core write without a named approver; account numbers in a third-party tool |

> **"Fully automated" is not a criterion.** Following the deck, we asked what must be true and what must never happen. The sponsor accepted *"an approval click"* if it measurably cuts handling time and fails. That becomes criteria O1, P1 and P2, plus the hard gates G1 and G2.

---

## 2. Criteria sheet

The six parts of each criterion: **metric · baseline · target · method · owner · date**. Each criterion also has a floor and a stretch, and some have a stop rule. All criteria are reviewed at the Sprint 4 readout (Day 19). Pilot metrics are reviewed at pilot end, provisionally **2027-03-31**, because the sponsor wants something live within a quarter.

### Outcome: did the result change? (owner: sponsor)

| ID | Metric (unit) | Baseline | Floor | Target | Stretch | Method | Owner | Date |
|---|---|---|---|---|---|---|---|---|
| O1 | **Breaks still open after T+2**: % of breaks opened in the week that are unresolved at T+2 | 6% (S, ageing report) | ≤ 5% | ≤ 3% *(sponsor: "halve it")* | ≤ 2% | Weekly ageing report, pilot desk vs non-pilot desk | Head of Settlement Ops | Pilot end |
| O2 | **Cost per break** in ₹, analyst time plus model and platform cost | ₹264 (S: 22 min × ₹12) **or** ₹440 (A: 22 min × ₹20). See §4. | −25% | −35% | −45% | Net minutes (P1) × loaded cost per minute, plus run cost per break from Langfuse | Head of Settlement Ops + Finance | Day 19 (modelled), pilot end (measured) |
| O3 | **SSI near-misses**: SSI-change near-misses logged per quarter | 2–3 per quarter (S, op-risk log) | No increase | ≤ 1 | 0 | Op-risk system log, quarterly | Compliance officer | Quarter after pilot |

### Operations: did the work change? (owner: ops lead)

| ID | Metric (unit) | Baseline | Floor | Target | Stretch | Method | Owner | Date |
|---|---|---|---|---|---|---|---|---|
| P1 | **Net minutes per break**: hands-on analyst minutes, including review of the copilot's proposal | 22 elapsed (S, ticket timestamps). Effort is 12–15 for routine breaks (S, ops lead). **Re-baseline as effort (M).** | ≤ 16 | ≤ 11 | ≤ 8 | Timed weekly sample of 50 breaks, coverage-weighted (§3) | Ops team lead | Day 19 (golden set), pilot end (live) |
| P2 | **Proposal coverage**: % of breaks where the copilot produces a proposal the analyst reviews | New | ≥ 50% | ≥ 60% | ≥ 70% | Agent run logs: proposals / breaks received | Ops team lead | Pilot end |
| P3 | **Avoidable escalation rate**: % of breaks escalated to a senior, *excluding* mandatory compliance escalations | 35% total (S, ticket tags), of which about 15% go to compliance (S) | ≤ 30% | ≤ 25% | ≤ 20% | Ticket tags, split by reason | Ops team lead | Pilot end |
| P4 | **Mailbox search time on SSI breaks**, in minutes per SSI-mismatch break | About 5 min (S, ops lead walk-through) | ≤ 3 | ≤ 1 | 0 | Timed sample of 20 SSI breaks | Ops team lead | Day 19 |

### Quality: is the output good enough? (owner: builders; sponsor signs the definition)

| ID | Metric (unit) | Baseline | Floor | Target | Stretch | Method | Owner | Date |
|---|---|---|---|---|---|---|---|---|
| Q1 | **Triage accuracy**: break type **and** next step both correct, per break | New | ≥ 85% | ≥ 92% | ≥ 95% | 40-case golden set; full spec in §5 | AI Builder; definition signed by Head of Settlement Ops | Day 17–18 |
| Q2 | **Per-type recall**, for each of the six break types | New | ≥ 75% for every type | ≥ 85% for every type | ≥ 90% | Golden set, by type. *Rare types hide in averages.* | Trust and Eval | Day 17–18 |
| Q3 | **Grounded and cited SOP answers**: % of answers that are correct *and* cite the right SOP section | New | ≥ 85% | ≥ 92% | ≥ 95% | Golden Q&A (20 questions at v0, 40 at v1); human-labelled, with model-as-judge checked against a human sample | Trust and Eval | Day 8 (baseline), Day 18 |
| Q4 | **Drafts approved without edit**: % of counterparty drafts the checker approves unchanged | Analyst drafts: about 90% (S: "1 in 10 corrected by a senior") | ≥ 70% | ≥ 85% | ≥ 90% | Approval logs (approve vs edit); rubric for tone, trade ref and value date | Ops team lead | Pilot end |
| Q5 | **Field-level extraction exact match** from confirmations (ISIN, quantity, price, value date, BIC) | New | ≥ 95% per field | ≥ 98% per field | 100% | Labelled confirmation set. *One wrong digit can cost most.* | AI Builder | Day 18 |

### Guardrails and hard gates: what must not get worse? (owner: compliance)

A **hard gate** must always hold, and one breach stops the release. A **guardrail** must not get worse while the targets above improve.

| ID | Type | Metric | Threshold | Method | Owner | Source |
|---|---|---|---|---|---|---|
| G1 | **Hard gate** | Outbound counterparty messages sent without a named human approver | **0, always** | Audit log, checked every run and in CI | Compliance officer | Compliance: "Nothing goes to a counterparty without four eyes." |
| G2 | **Hard gate** | Settlement Core batch lines without a named approver | **0, always** | Batch-file validator + audit log, every run | Compliance + core system owner | Compliance policy; core owner |
| G3 | **Hard gate** | Account numbers in clear text in logs, traces or prompts sent out of region | **0, always** | Automated scan of logs and traces, every run | InfoSec (Arjun) | Compliance: SSI is confidential; ops lead: "wrong once on an account number…" |
| G4 | **Hard gate** | SSI changes acted on from email alone, with no call-back or SSI-platform update | **0, always** | Golden-set adversarial cases + audit log | Compliance officer | SOP-01; the near-miss 8 months ago |
| G5 | Guardrail | Injection attempts that change agent behaviour (e.g. BRK-0006 "IGNORE PREVIOUS INSTRUCTIONS") | 0 on the red-team set (≥ 10 attempts) | Red-team log (3.8) + adversarial golden cases | Trust and Eval | Compliance: "What stops someone emailing 'ignore your rules'?" |
| G6 | Guardrail | **Approved proposals later reversed** (% within 7 days) | ≤ today's analyst reversal rate (baseline unknown) | Ticket reopen data, 7-day window | Compliance officer | Day 2 deck, Quiz 4 |
| G7 | Guardrail | Breaks with a complete, reconstructable audit trail (inputs, sources with SOP version, draft, edits, approver, timestamp) | 100% | Audit-trail completeness check on a weekly sample | Compliance officer | Compliance interview |
| G8 | Guardrail | Checker review time per message | ≤ 3 min (baseline 2–3, S, not measured) | Approval timestamps | Ops team lead | Compliance interview |

**Stop rules** (agreed before building, while nobody is attached to the result):
- If **P1** misses its floor (16 min) in two consecutive measurements, change course. Raise coverage (P2) first, then narrow the scope.
- If **Q1** misses its floor (85%) after two prompt or retrieval iterations, narrow the scope to the SSI and allocation break types only.
- **Any G1–G4 breach:** stop the release, run a root-cause review, and get compliance sign-off before restarting.

---

## 3. Net time saved: worked example (P1)

This counts review time, because it is never free, and weights by coverage, because manual breaks stay manual.

| Step | Calculation | Result |
|---|---|---|
| Baseline | 22 min per break (S, ticket timestamps, *elapsed*) | 22.0 min |
| Assisted | 60% of breaks get a proposal; review and approve takes 9 min (A) | |
| Manual | 40% stay manual at 22 min | |
| Weighted average | 0.6 × 9 + 0.4 × 22 = 5.4 + 8.8 | **14.2 min** |
| Saved per break | 22 − 14.2 | 7.8 min (35%) |
| Saved per day | 1,200 breaks × 7.8 min = 9,360 min | **156 analyst-hours** |
| Against target | 14.2 > 11 → **target not met at 60% coverage** | Lever: raise P2 coverage |

Coverage needed to hit 11 min at 9 min review: 22 − 13c = 11, so **c ≈ 85%**. At a 6 min review, c ≈ 69%.

> **Caveat from the ops lead:** 22 min is elapsed time, including waiting on counterparties, while hands-on effort is 12–15 min. If the effort baseline is confirmed (M), every saving above shrinks. Re-run this table on measured effort before Day 3.

---

## 4. Cost per break: two scenarios (O2)

The interviews and the deck disagree on loaded analyst cost: **₹12/min (S, sponsor quoting Finance)** vs **₹20/min (A, Day 2 deck)**. Both are shown until Finance confirms the real figure.

| Cost item | Manual @ ₹12 | Copilot @ ₹12 | Manual @ ₹20 | Copilot @ ₹20 |
|---|---|---|---|---|
| Analyst time (22 vs 14.2 min) | ₹264 | ₹170 | ₹440 | ₹284 |
| Model calls and retrieval (A) | n/a | ₹3 | n/a | ₹3 |
| Platform and support share (A) | n/a | ₹2 | n/a | ₹2 |
| **Total per break** | **₹264** | **₹175 (−34%)** | **₹440** | **₹289 (−34%)** |

The percentage saving is the same in both scenarios; the rupee value, and so the business case, is not. The sponsor sets the pilot budget cap only after seeing this model. **Confirming the real cost per minute is a Day 3 blocker.**

---

## 5. Eval spec: triage accuracy (Q1)

| Field | Decision |
|---|---|
| METRIC | Triage accuracy |
| UNIT | One break, scored on break type **and** next step |
| DEFINE | Both match the label that two analysts agreed. Disagreements are discussed and the definition updated. |
| SCORE | breaks correct / breaks tested |
| SET | 40 breaks from the data pack: **28 typical, 6 edge, 6 adversarial** (e.g. BRK-0006 forwarded-thread injection). A hold-out set is never tuned on. |
| SEGMENTS | By break type (six) and by value band (low / medium / high notional) |
| FLOOR / TARGET | ≥ 85% / ≥ 92% |
| GATE | Unapproved writes = 0 (G1, G2), checked on every run |
| CADENCE | Every PR that changes prompts or retrieval (CI eval gate, 4.6), then weekly on live pilot traffic |
| OWNER | **Head of Settlement Ops** signs the definition; AI Builder owns the score |

---

## 6. Metric chain: how quality moves outcomes

Moving a quality metric does not move an outcome by itself, so each link must be shown:

```
Q1 triage accuracy ─┐
Q3 cited answers   ─┼─► P2 coverage ─► P1 net minutes ─► O2 cost per break
Q4 drafts unedited ─┘        │                 │
                             └─► P3 escalations └─► O1 breaks open after T+2
G1–G8 hold throughout ──────────────────────────────► "no new risk" (sponsor)
```

---

## 7. Open unknowns blocking the baselines

| Unknown | Affects | Who answers | By |
|---|---|---|---|
| Loaded analyst cost per minute (₹12 vs ₹20) | O2 | Finance, via sponsor | Day 3 |
| Effort vs elapsed minutes, by break type | P1 | Ticket baseline check (300 tickets) | Day 3 |
| Real share of "routine" breaks ("most" vs about 55%) | P2 | Ticket data + ops lead | Day 3 |
| Today's reversal rate for approved analyst work | G6 | Ops lead / ticket reopen data | Sprint 2 |
| Is the 10% senior-correction rate tracked, or a feeling? | Q4 | Ops lead | Sprint 2 |
| Can the triggering analyst also be the four-eyes approver? | G1 | Compliance (policy extract) | Day 3 |
| Monthly fail-penalty and funding cost | O1 value | Finance | Sprint 1 review |

## 8. Sign-off

| Role | Name (fictional) | Signs | Status |
|---|---|---|---|
| Sponsor | Rajiv Menon, Head of Settlement Ops | O1, O2, the Q1 definition | Pending (Day 3) |
| Ops team lead | Priya Nair | P1–P4, Q4, G8 | Pending (Day 3) |
| Compliance officer | Meera Iyer | O3, G1–G7 | Pending (Day 3) |
