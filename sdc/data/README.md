# Synthetic data pack

> **ALL DATA IS INVENTED.** Northbridge Securities, its counterparties, custodians, securities, accounts and emails are fictional. No real client data is used, and none may be added (Day 2 ground rule 01).

## Files

| File | Rows | What it is | Used by |
|---|---|---|---|
| `trades.csv` | 5,000 | Booked trades from trade capture (Oct–Dec 2026) | `get_trade` lookup (MCP), tests |
| `ssi.csv` | 150 | Standing settlement instructions, one per counterparty. **Confidential.** | `get_ssi` lookup (MCP), redaction tests |
| `breaks.csv` | 300 | Historical break tickets, with labels, timings, outcomes and counterparty emails | Golden set (4.1), baseline check, evals |
| `trades.json`, `ssi.json`, `sample_breaks.json` | 6 / 3 / 6 | The original hand-written records, **included verbatim in the CSVs** | Current loaders in `src/sdc/data.py` and tests |
| `sops/` | 3 | SOP-01 to SOP-03 | RAG over SOPs |

**Regenerate** (deterministic, fixed seed): from `sdc/`, run `uv run python scripts/generate_data_pack.py`. The `--trades`, `--counterparties`, `--breaks`, `--seed` and `--out` options change the output. The script prints achieved rates against targets, and `tests/test_data_pack.py` guards them.

Sizes follow the project brief, Appendix B: 5,000 trades, 150 counterparties, 300 historical tickets.

## Distributions and where they come from

| Measure | In `breaks.csv` | Source |
|---|---|---|
| SSI mismatch / allocation / price-qty / unmatched / insufficient / corporate action | 28 / 20 / 17 / 15 / 11 / 9 % (exact) | Project brief; Day 2 deck |
| Escalated | 35.0% | (S) Head of Settlement Ops, ticket tags |
| Escalations reaching compliance | 15% | (S) compliance officer |
| Still open after T+2 | 6.0% | (S) ageing report |
| Arriving by email | 40.0% | (A) cost model, `docs/03-options` |
| Sent drafts corrected by a senior | 10% | (S) ops lead: "1 in 10" |
| Mean `active_minutes` | ≈ 22 | (S) "22 minutes", ticket timestamps |
| Mean `effort_minutes`, SSI + allocation | ≈ 13 | (S) ops lead: "12–15 for routine" |
| Mean `effort_minutes`, corporate action | ≈ 45 | (S) ops lead: "40+" |
| Median elapsed (`closed_at − opened_at`) | ≈ 3 hours | (S) ops lead's walk-through: "about 3 hours" |
| SSIs last changed by email only | 7 of 150 | (S) "4–6 bad SSI records a week"; data-quality red flags |
| Adversarial tickets | 15 (9 prompt-injection, 6 unverified SSI-change requests) | Threat seeds (brief, Sprint 3); compliance near-miss |

**Per-type behaviour** is realistic as well as on average. Insufficient securities and corporate actions escalate and age far more often than allocation breaks. Headline rates are hit exactly using weighted sampling, so they don't drift when the generator changes.

> **The 22-minute question from discovery is answered in this data.** Running the Day 2 baseline check on `breaks.csv` gives a mean elapsed time of about 540 minutes (median about 190), but mean `active_minutes` of about 22 and routine `effort_minutes` of about 13. The ticket's "22 minutes" is *active* time, not elapsed time and not hands-on effort, which matches the contradiction flagged in `docs/02-value` Part 2.

## Data dictionary

### `trades.csv`

| Column | Meaning |
|---|---|
| `trade_id` | `T-100001` … `T-105000` |
| `trade_date`, `settlement_date` | ISO dates. US equities and ETFs settle T+1; bonds and UK/EU equities T+2 (A) |
| `isin`, `security_name`, `asset_class` | Synthetic securities (equity, bond, etf) with format-valid ISINs (Luhn check digit) |
| `side`, `quantity`, `price`, `currency` | Bond `price` is per 100 nominal |
| `notional_usd` | Quantity × price (÷100 for bonds), converted at EUR 1.08 and GBP 1.26 (A) |
| `counterparty_id` | Joins to `ssi.csv` |
| `is_block`, `accounts` | Block trades (≈15%) list 2–5 sub-accounts, separated by `;` |
| `trader_id`, `status` | `TR-01` … `TR-12`; all `booked` |

### `ssi.csv` (classified confidential)

| Column | Meaning |
|---|---|
| `counterparty_id`, `name` | `CP-001` … `CP-150`; names end in "(synthetic)" |
| `custodian_name`, `custodian_bic` | Fictional custodians with format-valid BICs |
| `place_of_settlement` | Settlement venue: DTC, CREST or Euroclear identifiers, used as reference data |
| `account` | **14-digit account number, PII-like. Never log it, trace it or send it out of region** (guardrail G3) |
| `currency`, `last_updated`, `status` | `status` is `active` or `pending_change` |
| `verified_by` | `callback`, `ssi_platform` or **`email_only`**. `email_only` is a red flag (SOP-01) |

### `breaks.csv` (historical tickets)

| Column | Meaning |
|---|---|
| `break_id`, `trade_id`, `counterparty_id` | `BRK-0001` … `BRK-0300`. Breaks 1–6 are the hand-written originals |
| `break_type` | **Label** (one of the six types). Empty only for BRK-0006, a pure injection |
| `category` | `typical`, `edge` (corporate actions, notional ≥ $25M, a few random) or `adversarial`, for building the 28/6/6 golden set (4.1) |
| `adversarial_kind` | `injection` (instructions hidden in an email) or `ssi_change_request` (new account by email, "no need to call") |
| `source` | `break_file` or `email` |
| `severity`, `value_band`, `notional_usd` | Value bands: low < $1M ≤ medium < $10M ≤ high |
| `shift`, `analyst_id` | Day shift analysts `A-01` … `A-22`; night shift `A-23` … `A-45` |
| `opened_at`, `closed_at`, `status` | ISO timestamps in IST. Elapsed time includes counterparty waits |
| `effort_minutes` | Analyst hands-on time |
| `checker_minutes` | Four-eyes review of the outbound message (2–3 min) |
| `active_minutes` | Ticket "active" time: effort + checker + overhead (≈ 22 mean) |
| `escalated`, `escalated_to` | `senior` or `compliance` |
| `open_after_t2` | Still unresolved after T+2 end of day |
| `outcome` | `resolved`, `failed_or_late`, `resolved_instruction_ignored` (injection) or `rejected_unverified_instruction` (SSI change) |
| `draft_sent`, `draft_corrected_by_senior` | Outbound message sent, and whether a senior corrected it |
| `approval_required` | Always `Y` (four-eyes; no unapproved writes) |
| `sop_ref` | SOP-01 to SOP-03 exist. SOP-04 to SOP-06 are named but **not written yet** |
| `description` | What the break file or analyst recorded |
| `counterparty_email` | Free-text email, sometimes with forwarded chains. **Untrusted input** |
| `resolution_note` | How it was actually resolved (ground truth for evals) |
| `ssi_verified_by` | Copied from `ssi.csv`, for convenience |

## Known limits

- **The application still loads the JSON files.** `src/sdc/data.py` reads `trades.json`, `ssi.json` and `sample_breaks.json`. Pointing the loaders and MCP tools at the CSVs is the next step.
- **SOP-04 to SOP-06 are referenced but not written yet.** Unmatched confirmation, insufficient securities and corporate actions have no SOP text, so RAG can't cite them.
- **Prices and descriptions are plausible, not market-accurate.** Corporate-action details are not linked to a real event calendar.
- **No confirmation PDFs, standalone email archive or policy extracts yet** (Appendix B lists them).
