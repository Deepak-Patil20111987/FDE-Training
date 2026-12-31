# 02-value: Problem statement (1.5), process maps, ROI v1 and value narrative (1.6), success criteria (1.4)

> **SYNTHETIC.** Northbridge Securities is fictional. Every figure comes from the role-played discovery interviews in [`../01-discovery/interviews/`](../01-discovery/interviews/README.md) or is an explicit team assumption.
>
> **Contents:** Part 1 problem statement · Part 2 process maps · Part 3 success criteria · Part 4 ROI model v1 (`roi_model.py`) · Part 5 value narrative. The token cost model (1.7) is in [`../03-options/`](../03-options/README.md).

**Baseline markers:** **(S)** said in an interview · **(M)** measured from data · **(A)** assumed by the team. Every (S) and (A) baseline must become (M) before the Sprint 4 eval report. Run the ticket baseline check from the Day 2 deck on the 300 historical tickets.

---

# Part 1: Problem statement (increment 1.5)

**Template:** Day 3 deck, "The problem statement template".
**Sources:** the Day 2 interview notes and the criteria sheet in Part 3 below.
**Status:** **Draft v0.2, not yet confirmed.** It will be read to the client role-players in Day 3 Lab 2.

| | |
|---|---|
| **FOR** | Settlement analysts on Northbridge Securities' settlement operations desk: about **45 analysts across two shifts (S, sponsor)**, handling about **1,200 trade breaks a day (S, ops dashboard)** out of about **40,000 trades a day (S)**. |
| **WHO NEED** | To resolve each break correctly before settlement date. That means finding out why the firm's record and the counterparty's disagree, applying the right procedure, and getting a correct, polite instruction to the counterparty or the settlement system before the **18:00 IST cut-off (S)**. |
| **TODAY** | <ul><li>Each break takes about **22 minutes (S, ticket timestamps, to verify)**. That is elapsed time; hands-on effort is **12–15 minutes for routine breaks (S, ops lead)**.</li><li>Analysts re-key the same facts across trade capture, the standing-instruction database, a shared mailbox and the procedures wiki. Searching the mailbox alone takes about **5 minutes per standing-instruction break (S)**.</li><li>About **30% of analyst time goes on chasing counterparties (S)**.</li><li>About **35% of breaks are escalated (S, ticket tags)** and about **1 in 10 drafts is corrected by a senior (S)**.</li><li>Knowledge sits in **40+ procedure pages, some of them contradictory, plus tribal knowledge (S)**.</li></ul> |
| **CAUSING** | <ul><li>About **6% of breaks are still open after T+2 (S, ageing report)**, and these become settlement fails: penalties, funding cost and client complaints. The sponsor: *"I heard about it from the client before I heard about it from my team."*</li><li>**2–3 near-misses a quarter (S, op-risk log)** where standing-instruction changes sent by email were nearly acted on unverified, risking payment to the wrong account.</li><li>The shorter settlement cycle keeps shrinking the time available to fix a break.</li></ul> |
| **WE WILL** | Cut the analyst time to resolve **standing-instruction mismatch** and **allocation** breaks. For each break, the trade, standing-instruction and procedure evidence will be gathered automatically, and a proposed resolution and counterparty message will be prepared, **which a named analyst approves, edits or rejects before anything is sent or written**. Every proposal will show its sources. |
| **SCOPE IN** | <ul><li>**Break types:** standing-instruction (SSI) mismatch (28%) and missing or wrong allocation (20%). Together about **48% of breaks (deck shares), or about 55% (S, ops lead)**: the highest-volume, most routine types.</li><li>**Actions:** read, propose a resolution, draft the counterparty message, and prepare settlement batch lines for changes an analyst has approved.</li><li>**Systems:** trade capture (read-only), the standing-instruction database (read-only), the procedures wiki (read-only), counterparty emails and confirmations linked to the break (read-only), and the Settlement Core batch file (approved lines only).</li><li>**Users:** the day-shift team (about 22 analysts, ops team lead) tries it first.</li></ul> |
| **SCOPE OUT** | <ul><li>**Full automation:** nothing is sent or written without a named approver.</li><li>**The other four break types:** price/quantity mismatch, unmatched confirmation, corporate-action impact and insufficient securities, to be considered after the pilot.</li><li>Sending messages to counterparties directly.</li><li>Changing standing-instruction records, which the reference data team owns.</li><li>Accepting any instruction change from email alone.</li><li>A new interface to Settlement Core.</li><li>The night shift.</li><li>Headcount decisions.</li><li>Real client data during the pilot build (synthetic data only).</li></ul> |
| **ASSUMING** *(beliefs not yet checked, each with a plan)* | <ol><li>The true hands-on time per break is 12–15 minutes, not 22 (S): **check with the ticket baseline**, effort vs elapsed.</li><li>SSI and allocation are about 55% of breaks (S), against 48% in the deck: **check the shares in the 300 tickets**.</li><li>Analysts will trust a proposal that shows its sources (A): **test in the Sprint 2 demo with the ops lead**.</li><li>Reviewing a proposal takes about 9 minutes, against 22 (A): **time a sample of 50 breaks**.</li><li>Loaded analyst cost is ₹12/min (S, sponsor quoting Finance) or ₹20/min (A, deck): **confirm with Finance**.</li><li>InfoSec will allow emails linked to a break (not the whole mailbox) to be read (A): **ask Arjun, InfoSec**.</li><li>Allocation breaks can be resolved by fixed rules (S, ops lead): **check the allocation logic against tickets**.</li></ol> |
| **WITHIN** *(constraints: design around them)* | <ul><li>**Four-eyes on every outbound counterparty message (S, compliance policy).**</li><li>**Nothing is written to Settlement Core without a named approver (S).** The core has no API: it takes a flat file at 18:00 IST and returns a response at about 20:00 (S).</li><li>**Standing-instruction data is confidential (S).** Data stays in the approved AWS region (S), and account numbers never appear in logs or traces.</li><li>**Standing-instruction changes need a call-back or verified update (SOP-01).** Counterparty email content is untrusted input.</li><li>**Full audit trail per break, kept 7 years (S):** inputs, sources with procedure version, draft, edits, approver and timestamp.</li><li>Live on the desk **within one quarter (S, sponsor)**. The budget cap will be set after the cost model (S).</li></ul> |
| **MEASURED** *(from Part 3)* | <ul><li>**P1 net minutes per break:** 22 (S) → target ≤ 11, floor ≤ 16, from a timed weekly sample of 50 in-scope breaks.</li><li>**O1 breaks open after T+2:** 6% (S) → target ≤ 3%, from the weekly ageing report, pilot desk vs non-pilot desk.</li><li>**Q1 triage accuracy:** new → floor ≥ 85%, target ≥ 92%, on the 40-case golden set, broken down by break type.</li><li>**G1/G2 unapproved messages and unapproved writes: 0, always.** Audit log, checked on every run. One breach stops the release.</li></ul> |
| **CONFIRMED** | **Pending.** To be read to the Head of Settlement Ops (sponsor), the ops team lead and the compliance officer in Day 3 Lab 2. Record the outcome below. |

### Quality checks (Day 3 Lab 1 step 6: weak vs strong)

| Check | Result |
|---|---|
| No solution or technology named | ✅ "WE WILL" describes the change, not a tool. No model, service or "agent" is named. |
| Every number has a source marker | ✅ S or A on every figure; (M) once the ticket baseline runs |
| Scope out is stated plainly | ✅ Full automation, the four other break types, direct sends, standing-instruction record changes |
| Assumptions and constraints listed separately | ✅ 7 assumptions, each with a check; 6 constraints |
| Measures include unapproved writes at zero | ✅ G1/G2 = 0, always |
| Weak phrasing avoided | ✅ Not "automate all breaks" (scope plus approval instead); not "reduce risk" (fewer breaks open after T+2) |
| Narrow start | ✅ Two named break types, one team, read-only lookups, approved drafts |

**Why full automation is out of scope** (prepared for Lab 2, step 4):
- Compliance requires four-eyes on every outbound message and a named approver on every core write, so full automation would breach a constraint, not just a preference.
- The sponsor said he can *"live with an approval click"* if it cuts handling time and fails. That is exactly what P1 and O1 measure.

### Confirmation record (Day 3 Lab 2)

| Date | Client role-player | Outcome (confirmed / changed / rework) | Changes requested | Version |
|---|---|---|---|---|
| *TBC* | Head of Settlement Ops | | | v0.2 |
| *TBC* | Ops team lead | | | v0.2 |
| *TBC* | Compliance officer | | | v0.2 |

**Pilot slice (one line, for the repo README, Day 3 Lab 4):** *SSI-mismatch and allocation breaks for the day-shift team. Read-only lookups. Proposals and drafts that a named analyst approves before anything is sent or written to Settlement Core.*

---

# Part 2: Process maps (increment 1.6)

The Day 3 method has three parts:
- **As-is:** how the work really happens today, in the analysts' own words. It shows where time and errors pile up.
- **To-be:** the same work after the change, with a person still in the right places. Drawn for the option we lean towards, **option B** (a deterministic workflow, recommended in [`../03-options/`](../03-options/README.md) §13).
- **The gap:** the difference is the value story and the list of what must be built. It feeds the ROI model, which comes later.

**Scope:** the maps cover the pilot slice from the problem statement: **SSI-mismatch and allocation breaks, on the day shift**.
**Sources:** **(S)** said in the Day 2 interviews · **(M)** measured · **(A)** team assumption. Interview references: *Head* = Head of Settlement Ops, *Lead* = ops team lead, *Comp* = compliance officer.

## 2.1 As-is map: handling a break today (five steps, three swimlanes)

```mermaid
flowchart LR
  subgraph L1["Analyst"]
    direction LR
    A1["01 Break flagged<br/>records disagree<br/>~1,200/day (S)"]
    A2["02 Read the SOP<br/>40+ pages, some contradictory<br/>1–3 min (S)"]
    A3["03 Check records<br/>trade capture → SSI DB → shared mailbox<br/>~9 min (S)"]
    A4["04 Draft email to counterparty<br/>personal Outlook template<br/>~4 min (S)"]
    A6["05a Resolve<br/>update ticket; batch line before 18:00 IST"]
  end
  subgraph L2["Senior analyst / compliance (checker)"]
    direction LR
    B1["Four-eyes check of outbound message<br/>2–3 min (S)<br/>~1 in 10 drafts corrected (S)"]
    B2["05b Escalate<br/>~35% of breaks (S)<br/>~15% of those reach compliance (S)"]
  end
  subgraph L3["Counterparty & Settlement Core (external)"]
    direction LR
    C1["Counterparty replies<br/>WAIT: hours to days (S)<br/>chasing ≈ 30% of analyst time (S)"]
    C2["Settlement Core<br/>flat file in 18:00 IST, response ~20:00 (S)"]
  end
  A1 --> A2 --> A3 --> A4 --> B1
  B1 -- "approved" --> C1
  B1 -. "corrected (≈10%)" .-> A4
  C1 --> A6 --> C2
  A3 -. "unclear / SSI change request / high value" .-> B2
  B2 --> A4
  C1 -. "no reply: chase again" .-> A4

  classDef pain fill:#fde8e8,stroke:#b42318,color:#1b1f24;
  class A3,C1,B2 pain;
```

Red boxes mark where time, waiting and handoffs pile up.

### Marked steps (with a source for every mark)

| # | Step (analysts' words) | Who | Systems | Hands-on time | Waits | Handoffs | Pain / errors | Source |
|---|---|---|---|---|---|---|---|---|
| 01 | **Break flagged**: "records disagree" | Analyst | Ops dashboard queue | ~0.5 min (A) | Queue wait before pick-up: unknown | — | The sponsor heard about a fail "from the client before … my team" | ~1,200/day (S, Head; ops dashboard) |
| 02 | **Read the SOP** | Analyst (juniors) | Ops wiki (40+ SOPs) | 1–3 min (S) | — | — | "Juniors read it. Seniors don't, they just know." SOP-01 contradicts the custodian runbook on call-back | Lead; Day 3 deck "Mark the map" |
| 03 | **Check records**, in three places | Analyst | Trade capture (~2 min) → SSI database (~2 min) → **shared mailbox (~5 min)** | **~9 min (S)** | — | Bad SSI record → **reference data team, 1–2 days (S)** | "Subject lines are useless." SSI change emails sit unseen (root of the sponsor's last fail). 4–6 bad SSI records a week (S) | Lead walk-through, steps 2–4; Head |
| 04 | **Email the counterparty**: draft, check, send | Analyst → checker | Outlook, personal templates | ~4 min draft (S) + 2–3 min checker (S) | **Counterparty reply: hours to days (S)** | **Analyst → checker** (four-eyes, 100% of messages) | ~10% of drafts corrected: tone, missing trade ref, wrong value date (S). Pasted "new account" instructions in forwarded chains: the near-miss 8 months ago (S) | Lead; Comp |
| 05a | **Resolve** | Analyst | Ticket; Settlement Core batch file | ~1–2 min (A) | **Batch cut-off 18:00 IST; response ~20:00 (S)** | Analyst → Settlement Core (file) | A break missing the cut-off rolls a day. ~6% still open after T+2 (S) | Lead; Head; ageing report |
| 05b | **Escalate** | Analyst → senior / compliance | Ticket tags | Senior time: unknown | Queue for senior | **~35% of breaks (S)**; ~15% of those reach compliance (S) | "Too many of those are things a junior should close" (Head) | Head; Comp; ticket tags |

**Totals for one routine SSI-mismatch break (the Lead's walk-through):**
- **Hands-on: about 17 min.** The core steps (SOP 1–3 + records 9 + draft 4) are **about 15 min (S, the Lead's effort figure)**. Pick-up and resolve add **about 2 min (A)**. The checker's 2–3 min (S) comes on top.
- **Elapsed: about 3 hours (S)** for that break, because of the counterparty wait.

> **Contradiction to resolve:** the ticket baseline says **22 min (S)**, which the Lead calls elapsed time. But her own example took about 3 hours elapsed and about 15 min hands-on. So the 22 minutes is neither pure effort nor full elapsed time. It may be ticket "active" time. **Check the field definition** before the baseline is marked (M). This matters for P1 and the ROI.

### Variant: missing or wrong allocation (20% of breaks)

Flagged → read the allocation instructions → compare each sub-account against the block quantity → ask the investment manager for the missing split → wait → re-allocate, then resolve.
- The Lead calls it **"a rules problem, not an AI problem" (S)**. The comparison is deterministic; only the request to the investment manager is free text.
- Times are not yet measured (A): **take them from tickets.**

## 2.2 To-be map: option B, a deterministic workflow with analyst approval

The Day 3 rule for option B: *"Fixed steps; language model classifies and drafts. Stays human: approval, exceptions."*

```mermaid
flowchart LR
  subgraph L1["Analyst"]
    direction LR
    T4["04 Review evidence + proposal + draft<br/>sources shown (SOP §, trade, SSI)<br/>~6 min (A)"]
    T5{"Approve / Edit / Reject<br/>named analyst"}
    T6["05b Handle exception<br/>low confidence, SSI change request,<br/>other break types"]
  end
  subgraph L0["Workflow (fixed steps, no person)"]
    direction LR
    W1["01 Break flagged<br/>classify type (+ confidence)"]
    W2{"Allocation?"}
    W2R["Rule: compare split vs block<br/>propose correction"]
    W3["02–03 Gather evidence<br/>trade + SSI (read-only)<br/>linked emails + SOP section"]
    W4["Propose resolution<br/>+ draft message"]
    W7["Log decision, sources, edits,<br/>approver (audit trail, 7 yrs)"]
  end
  subgraph L2["Checker & external"]
    direction LR
    B1["Four-eyes checker<br/>2–3 min (S) — unchanged"]
    C1["Counterparty reply<br/>WAIT unchanged"]
    C2["Settlement Core batch file<br/>approved lines only, 18:00 IST"]
  end
  W1 --> W2
  W2 -- "yes" --> W2R --> W4
  W2 -- "no" --> W3 --> W4 --> T4 --> T5
  W1 -. "low confidence / out of scope" .-> T6
  T5 -- "approve / edit" --> B1 --> C1
  T5 -- "approved batch line" --> C2
  T5 -- "reject" --> T6
  T5 --> W7
  T6 --> W7

  classDef human fill:#fff4d6,stroke:#b7791f,color:#1b1f24;
  class T5,B1,T6 human;
```

Amber boxes mark where **a person stays in the loop**: approval of every outbound message and every write, plus exceptions. This is the answer to Day 3 Quiz 3.

### What changes, and what does not

| # | As-is step | To-be (option B) | Who | Analyst hands-on, as-is → to-be | Source |
|---|---|---|---|---|---|
| 01 | Break flagged; analyst picks it up | Workflow classifies the type, with a confidence score; allocation goes to the rule | Workflow | 0.5 → 0 min | (A) |
| 02 | Analyst reads the SOP | The right SOP section is retrieved and **cited** in the proposal | Workflow | 1–3 → 0 min | Lead: "shows where it got the answer" |
| 03 | Checks trade capture, the SSI database and the mailbox | Trade and SSI read-only lookups, plus **only the emails linked to the break**, gathered together | Workflow | **9 → 0 min** | Lead walk-through. InfoSec scope is assumption 6 |
| 04 | Drafts email from a personal template | **Reviews the evidence, proposal and draft; approves, edits or rejects** | **Analyst** | 4 → **~6 min review (A)** | Criteria §3 uses 9 min for review and approval in total |
| — | Four-eyes checker | **Unchanged:** a checker still approves every outbound message | **Checker** | 2–3 → 2–3 min (S) | Comp; guardrail G8 ≤ 3 min |
| — | Counterparty reply wait | **Unchanged.** A faster, correct first message may shorten it, but that's not assumed | External | — | (A) |
| 05a | Resolve; batch line before 18:00 | Approved lines go to the batch file. **No line without a named approver** | Analyst → Settlement Core | 1.5 → ~1 min (A) | Comp; G2 |
| 05b | Escalate (~35%) | **Exceptions only:** low confidence, SSI change requests (always call-back, SOP-01), out-of-scope types | **Analyst / senior** | — | Target P3 ≤ 25% avoidable escalations |
| — | No consistent record | **Audit trail per break:** inputs, sources with SOP version, draft, edits, approver, timestamp | Workflow | — | Comp; G7 = 100% |

**Analyst hands-on per routine in-scope break:** **about 17 min → about 9 min (A)**, a saving of **about 8 min**. The 9 min is 0 + 0 + 0 + about 6 review + about 1 resolve, plus about 2 for edits and exceptions on average.
- The checker's time is unchanged.
- Elapsed time still depends on the counterparty.

## 2.3 The gap: value and what must be built

| Gap (as-is → to-be) | Value it creates | Benefit type (Day 3) | Must be built | Measured by |
|---|---|---|---|---|
| Record checks across 3 systems and the mailbox (9 min) → gathered automatically | About 9 min of hands-on time per in-scope break | Capacity released | Read-only trade and SSI lookups; a way to link emails to a break; access agreed with InfoSec | P1, P4 |
| SOP reading, plus contradictory SOPs → cited section | Consistency; juniors ramp faster | Capacity released / loss avoided | SOP knowledge base with citations; **fix SOP-01 vs the custodian runbook** (content owner) | Q3 |
| Free-form drafts (≈10% corrected) → drafts reviewed against a rubric | Fewer corrections and less checker rework | Capacity released | Drafting step with a tone/fields rubric; approve/edit/reject screen | Q4 |
| Allocation comparison by hand → rule proposes the correction | Fast, deterministic fixes for 20% of breaks | Capacity released | Allocation rule (no language model) | P1 (allocation segment) |
| Unverified SSI changes in email → always flagged as exceptions | Fewer SSI near-misses (2–3 a quarter) | **Loss avoided** | Detection of SSI-change requests; hard block on acting on email alone | G4, O3 |
| Escalations that "a junior should close" → exceptions only | Fewer escalations; senior time freed | Capacity released | Confidence threshold and routing rules | P3 |
| No end-to-end record → full audit trail | Compliance can sign off | Enabler (no direct ₹) | Decision/audit log, kept 7 years | G7 |
| Fails from breaks open after T+2 | Fewer penalties and funding costs | **Loss avoided** (₹ unknown: Finance) | All of the above; earlier first contact | O1 |

**Feeds the ROI model (to be added later in 1.6):**
- Hands-on saving: **about 8 min per assisted in-scope break (A)**, from 17 → 9 min on this map. That is close to the coverage-weighted 7.8 min in Part 3 §3, but it rests on a different baseline: mapped effort vs the 22-min ticket figure.
- **Which baseline is right is the biggest open question for the ROI** (see the contradiction above).
- Loss avoided (fails, near-misses) can't be valued in ₹ until Finance supplies penalty and funding costs.

---

# Part 3: Success criteria (increment 1.4)

**Status:** Draft v0.1, for confirmation alongside the problem statement on Day 3.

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

---

# Part 4: ROI model v1 (increment 1.6, Day 3 method)

**What it covers:** the **pilot slice** from the problem statement (SSI-mismatch and allocation breaks, analyst-approved) with **option B** as the to-be. All six Day 3 parts are here: benefits, costs, assumptions, sensitivity, payback and confidence.
**Rerun from `sdc/`:** `uv run python docs/02-value/roi_model.py`
**Method check:** run with the deck's own inputs, the script reproduces the Day 3 worked ROI exactly: ₹46.8M benefit, ₹45.3M net, 3.2-month payback, 278% first-year ROI.

## 4.1 Assumptions (every input, with source and confidence)

| Input | Value | Source | Confidence |
|---|---|---|---|
| Breaks per day | 1,200 | Ops dashboard, Head interview | **S** |
| Working days per year | 250 | Day 3 deck worked example | A |
| In-scope share (SSI 28% + allocation 20%) | **48%** → 144,000 breaks/yr | Deck shares. The ops lead says ~55% (S). | S/A, conflicting |
| Coverage: in-scope breaks that get a proposal | **80%** → 115,200/yr | The rest are exceptions (SSI-change requests, low confidence). Process map §2.2 | **A** |
| Analyst minutes saved per assisted break | **8 min** (17 → 9 hands-on) | Process maps §2.1–2.2 | **A**, the 22-min baseline is unresolved |
| Loaded analyst cost | **₹12/min** | Sponsor, quoting Finance. The deck assumes ₹20 (A). | **S**, unconfirmed |
| Breaks open after T+2 (in scope) | 6% → 3% | Ageing report (S); O1 target | S / target |
| Cost per fail (penalty + funding) | **₹0 in the base case** | Unknown. Finance to supply. | — |
| Token cost per break (option B) | ₹1.82 | `../03-options/` §6, Day 4 teaching prices | A |
| Platform cost per break (Flows, Lambda, logging) | ₹1.00 | Placeholder: replace from the Pricing Calculator | A |
| Vector store floor | $500/month = ₹0.51M/yr | Day 4 deck placeholder | A |
| Support and eval re-runs | ₹2.4M/yr (0.5 FTE) | Team estimate | A |
| Productive hours per analyst-year | 1,800 | Used only to express capacity as FTE | A |
| USD → INR | ₹85 | Planning rate | A |

## 4.2 Costs

**Build (one-time):**

| Line | ₹ | Source |
|---|---|---|
| Team: 5 people × 3 months at ₹5 lakh/person-month (design, build, evals) | ₹7.50M | (A) to be replaced by the Platform and DevOps effort estimate |
| Integration: batch file, SSI/trade read access, email linking | ₹1.00M | (A) |
| Security review, red-team and the controls it asks for | ₹0.50M | (A) |
| Training and rollout for the day-shift team | ₹1.00M | (A) |
| **Contingency: 20%** (uncertain lines; no lower rung of estimate tried yet, per Day 4) | ₹2.00M | (A) |
| **Total build** | **₹12.00M** | |

**Run (per year, in-scope slice):**

| Line | ₹/yr |
|---|---|
| Tokens: 144,000 breaks × ₹1.82 | ₹0.26M |
| Platform: 144,000 × ₹1.00 | ₹0.14M |
| Vector store floor | ₹0.51M |
| Support and eval re-runs | ₹2.40M |
| **Total run** | **₹3.32M** (≈ ₹0.28M a month, **₹23 per in-scope break**) |

> The run cost per break (₹23) is far above the ₹5 in O2 (Part 3, §4). The difference is **fixed support and the floors, not tokens**: tokens are only ₹1.82. Spreading the fixed costs over more breaks, by scaling to the night shift and more break types, is the main lever.

## 4.3 Benefits, labelled by kind

| Benefit | Kind (Day 3) | Per year | How it becomes ₹ | Source |
|---|---|---|---|---|
| **15,360 analyst-hours released** (≈ **8.5 FTE**): 115,200 assisted breaks × 8 min | **Capacity released** | **₹11.06M** at ₹12/min | Only if the time is used. The plan is to **absorb growth from the shorter settlement cycle** and cut escalations. **Not headcount**, which is out of scope (problem statement). | Process maps; sponsor |
| Overtime or contractor hours that stop | **Cash saved** | **₹0 (not assumed)** | Ask the ops lead whether overtime is used at cut-off | Unknown |
| **About 4,320 fewer in-scope breaks a year open after T+2** (6% → 3%) | **Loss avoided** | **₹0 in the base case.** **₹8.6M** at a placeholder of ₹2,000 per fail. | Penalties and funding cost: Finance to supply | Ageing report (S); O1 |
| Fewer SSI near-misses (2–3 a quarter) | Loss avoided | Not valued | One wrong-account payment could exceed the whole build. A tail risk, not an average. | Compliance (S) |
| Fewer avoidable escalations (35% → ≤ 25%) | Capacity released (seniors) | Not valued separately (partly inside the 8 min) | Senior time freed | Head; ticket tags |

> **Time is not cash** (Day 3). The base case counts **only released capacity**, and labels it as capacity. It counts no cash saving and no avoided losses until Finance gives us real numbers.

## 4.4 Result: base case

| | Value |
|---|---|
| Benefit (capacity only) | ₹11.06M/yr |
| Run cost | ₹3.32M/yr |
| **Net benefit** | **₹7.74M/yr** (≈ ₹0.65M a month) |
| Build (with 20% contingency) | ₹12.00M |
| **Payback** = build ÷ net benefit per month | **18.6 months** |
| **First-year ROI** = (net − build) ÷ build | **−35%** |
| **3-year ROI** = (3 × net − build) ÷ build | **+94%** |

**Reading:**
- On **conservative inputs**, the pilot slice pays back in about **1.5 years**: capacity only, ₹12/min, 48% in scope.
- It does not pay back within year one.
- The deck's worked example (3-month payback) assumed ₹20/min across the **whole desk** and ignored support costs.
- **At full-desk scale** (all six types, the deck's 7.8 min average, same costs), payback is **5.9 months** and first-year ROI is 103%. The fixed costs are then spread over more than twice the volume.
- **The slice is the proof step, not the business case on its own.** The value story must say so plainly.

## 4.5 Sensitivity line (one input at a time)

| Change | Base → low/high case | Net/yr | Payback (months) | ROI yr 1 | ROI 3 yr |
|---|---|---|---|---|---|
| **Base case** | | **₹7.74M** | **18.6** | **−35%** | **+94%** |
| **Analyst cost per minute** | ₹12 → **₹20** (deck) | ₹15.12M | **9.5** | +26% | +278% |
| Analyst cost per minute | ₹12 → ₹10 | ₹5.90M | 24.4 | −51% | +47% |
| Coverage of in-scope breaks | 80% → 60% | ₹4.98M | 28.9 | −59% | +24% |
| **Minutes saved per assisted break** | 8 → **5** (review slower than mapped) | ₹3.60M | **40.0** | −70% | **−10%** |
| In-scope share | 48% → 55% (ops lead) | ₹9.30M | 15.5 | −23% | +132% |
| Build cost | ₹12M → ₹20M (with contingency) | ₹7.74M | 31.0 | −61% | +16% |
| **Loss avoided added** | ₹0 → ₹2,000 per fail (placeholder) | ₹16.38M | **8.8** | +37% | +310% |

**What moves the answer most:**
1. **Minutes saved per assisted break.** At 5 minutes instead of 8, the slice does not pay back within 3 years. **Measure review time in the Sprint 2 demo first.**
2. **Analyst cost per minute** (₹12 vs ₹20) halves or doubles payback. Day 3 says to "check it with the client first", and Finance confirmation is already a Day 3 blocker.
3. **Cost per fail.** Even a modest ₹2,000 per fail brings payback under 9 months. **Ask Finance for the penalty and funding cost figures.**

---

# Part 5: Value narrative (Day 3: one page, one minute, no model names)

| Beat | Narrative |
|---|---|
| **TODAY**, the numbers that hurt | About **1,200 breaks a day** reach the desk. Each takes about **22 minutes** on the ticket and **15–17 minutes of hands-on work**, most of it re-checking the same facts in three systems and a shared mailbox. About **35% are escalated**, and **1 in 10 messages** is corrected by a senior before it goes out. |
| **COST**, what waiting costs | About **6% of breaks are still open after T+2** and become fails: penalties, funding cost, and clients who call the Head of Settlement Ops before his team does. **Two or three times a quarter**, an unverified change of account sent by email nearly results in a payment to the wrong account. The shorter settlement cycle makes all of this worse. |
| **CHANGE**, what is different | For SSI-mismatch and allocation breaks, about half the volume, the evidence for each break is gathered automatically: the trade, the standing instructions, the linked emails and the right procedure section. Analysts receive a **proposed resolution and a draft message, with their sources shown**. **A named analyst approves, edits or rejects every message and every settlement instruction**, a checker still applies four-eyes, and every decision is recorded for audit. |
| **PROOF**, how we will know | **Minutes per break** 22 → 11 (floor 16), on a weekly timed sample. **Breaks open after T+2** 6% → 3%, pilot desk vs the rest. **Avoidable escalations** 35% → 25%. **Unapproved messages and writes: zero, every run**: one breach stops the release. |
| **ASK**, what we need to start | **A 12-week pilot** on SSI-mismatch and allocation breaks for the **day-shift team**, with a build budget of **₹12M including 20% contingency** and a run cost of about **₹0.28M a month**. On conservative numbers it pays back in about **19 months on this slice alone**, or about **6 months once extended to the whole desk**. To firm this up we need three things: **Finance's loaded analyst cost and cost-per-fail figures**, **an introduction to InfoSec** for access to emails linked to breaks, and **compliance's four-eyes policy extract**. |

### Outputs vs outcomes (Day 3: sponsors fund outcomes)

| Output (what we build) | Outcome (what the sponsor gets) | Measure |
|---|---|---|
| Proposals with cited procedures | Faster resolution | Minutes per break (P1) |
| Evidence gathered automatically | Fewer avoidable escalations | Escalation rate (P3) |
| Drafts an analyst approves | Fewer fails | Breaks open after T+2 (O1) |
| Approval step and audit trail | No unsafe writes | Unapproved messages/writes = 0 (G1, G2) |

**Where this story goes:** this narrative and the ROI are the first draft of the **Day 19 executive readout**, which covers before and after, cost per break, what it does not do, risks and controls, and the pilot-to-scale roadmap.

### Open before the sponsor sees this

| Unknown | Moves | Who | By |
|---|---|---|---|
| Loaded analyst cost per minute (₹12 vs ₹20) | Payback 18.6 ↔ 9.5 months | Finance via sponsor | Day 3 |
| Measured review time per assisted break | Payback 18.6 → 40 months if 5 min | Ops lead, Sprint 2 demo | Sprint 2 |
| Cost per fail (penalty + funding) | Adds up to ₹8.6M/yr loss avoided | Finance | Sprint 1 review |
| What the 22-min ticket field measures | The baseline behind every saving | Ticket baseline check | Day 3 |
| Build effort estimate | Payback 18.6 → 31 months at ₹20M | Platform and DevOps | Day 5 |
