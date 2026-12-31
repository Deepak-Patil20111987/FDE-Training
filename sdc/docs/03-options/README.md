# 03-options: Cost model (1.7), weighted options matrix and recommendation (1.8)

> **SYNTHETIC / TEACHING NUMBERS.** Volumes come from the discovery interviews and the success-criteria sheet ([`../02-value/README.md`](../02-value/README.md)). Prices are the **Day 4 deck teaching numbers**. **Replace every price from the AWS Pricing Calculator for the approved region before relying on any result.**
>
> **Scope for now:** the cost model covers **token cost only**. Vector store floors, the Flows, Agents and Knowledge Base service charges, Lambda, logging and people costs are left out, and are listed under [Open items](#9-open-items).
>
> **Contents:** §1–9 token cost model · **§9b calibrated to the synthetic data pack** · §10 weights · §11 scored matrix · §12 sensitivity · **§13 recommendation**
>
> **Rerun:** run these from `sdc/`. Inputs are at the top of each script, and the results print as the tables below.
> - `uv run python docs/03-options/cost_model.py`
> - `uv run python docs/03-options/options_matrix.py`

---

## 1. Method (Day 4, slide 39: "The walk-through in the calculator")

| Slide 39 step | What we did for each option |
|---|---|
| **01 Create an estimate**, one per option | Three estimates: A (Knowledge Bases), B (Flows), C (Agents) |
| **02 Add Bedrock**: choose region and model | Approved region (TBC with InfoSec). A **small** model for classify and extract, a **large** model for answers, drafts and agent orchestration, and an **embedding** model for retrieval |
| **03 Enter usage**: tokens per month | Tokens per call × calls per break × 26,400 breaks/month, split into **input, cached input, output and reasoning** |
| **04 Add the rest**: store, workflow, logs | *Deferred:* token cost only for now (see §9) |
| **05 Save and note**: link and assumptions | Assumptions in §2, a calculator link per option in §8 |

**Rule (slide 39):** one line per cost, one source per number.

---

## 2. Assumptions (each one has a source)

| Input | Value | Source |
|---|---|---|
| Breaks per day | 1,200 | (S) ops dashboard, Head of Settlement Ops interview |
| Working days per month | 22 | Day 4 deck, slide 37 |
| **Breaks per month** | **26,400** | Derived |
| Small model price | $0.50 in / $2.00 out per 1M tokens | Day 4 slide 41, teaching number |
| Large model price | $3.00 in / $15.00 out per 1M tokens | Day 4 slide 41, teaching number |
| Embedding model price | $0.02 per 1M input tokens | (A) replace from calculator |
| **Cached input read** | 10% of the input price | (A) typical Bedrock prompt-caching ratio; check current pricing (slide 33 caveat) |
| **Cache write** | 125% of the input price | (A) as above |
| Share of calls that write the cache | 2% | (A) about 2 breaks/min on shift keeps a 5-minute cache warm |
| **Reasoning tokens** | Billed as **output** | (A) model "thought" text and extended thinking are output tokens |
| Minimum cacheable prefix | Only static prefixes of ≥ 2,000 tokens are cached | (A) the minimum varies by model; shorter prefixes are not cached |
| Batch discount | 50% | (A) used only for sensitivity; live handling can't wait (slide 34) |
| USD → INR | ₹85 | (A) planning rate |
| Share of breaks by type | SSI 28%, allocation 20%, price/qty 17%, unmatched 15%, insufficient securities 11%, corporate action 9% | Project brief, Day 2 deck |
| Breaks arriving with email or confirmation text | 40% | (A) the data pack has 2 of 6 breaks by email; rounded up |
| Breaks that need a counterparty draft | 60% | Day 4 slide 37; matches P2 coverage of 60% in the criteria sheet |
| "Complex" breaks needing extra investigation | 20% (corporate action 9% + insufficient securities 11%) | Ops lead: corporate actions "eat the seniors' afternoons" |
| Allocation breaks handled by a rule, not an LLM | 20% (B only) | Ops lead: "a rules problem, not an AI problem" |
| SOP corpus | 40 SOPs × 3,000 tokens, re-synced 4×/month | Appendix B data pack (40 docs); (A) size |
| Retrieved text per query | 5 chunks × 600 = 3,000 tokens | Day 4 slide 30 (3,000 retrieved SOP) |

---

## 3. Option A: Knowledge-base copilot (Amazon Bedrock Knowledge Bases)

**Design:** analysts ask questions in the ops console, and the Knowledge Base `RetrieveAndGenerate` call answers from the SOPs with citations. It is **assistive only**: no drafts, no actions. The deck assumes 3 questions for 80% of breaks, which is **2.4 questions per break**.

| Step | Model | Input/call | Output/call | Cached | Calls/break | Input M/month | Output M/month | $/month |
|---|---|---|---|---|---|---|---|---|
| Query embedding | embed | 50 | 0 | 0 | 2.40 | 3.17 | 0.00 | 0.06 |
| Retrieve and generate | large | 3,900 | 300 | 0 | 2.40 | 247.10 | 19.01 | 1,026.43 |
| SOP ingest / re-sync | embed | 18 *(spread)* | 0 | 0 | 1.00 | 0.48 | 0.00 | 0.01 |
| **Total** | | | | | | | | **$1,026.50** |

**Input anatomy (3,900):**
- 500 for the Knowledge Base prompt template and instructions
- 50 for the question
- **350 for session history.** Question 2 carries question 1 and question 3 carries both, which averages 350 tokens; this is an SDC addition to the deck's 3,500.
- 3,000 of retrieved text

**Output (300):** the cited answer.

- **Reasoning:** none. Single-shot answers, with extended thinking off.
- **Cache:** not modelled. The managed `RetrieveAndGenerate` prompt is mostly dynamic (retrieved text plus history), and its static part (about 500 tokens) is below the cacheable minimum.
- **Watch:** cost scales with *questions per break*, which is an analyst behaviour we haven't measured. A cuts lookup time but **drafts nothing**, so it does little for P1 (net minutes) or Q4 (drafts).

---

## 4. Option B: Deterministic workflow (Amazon Bedrock Flows)

**Design:** a fixed flow of nodes, with an approval step in the ops console before anything is sent:
1. **Input** node: the break.
2. **Prompt** node: *classify*, on the small model.
3. **Condition** node: allocation breaks go to a **rule (Lambda)**, with no LLM.
4. **Prompt** node: *extract fields*, on the small model, only for breaks with email or confirmation text.
5. **Knowledge base** node: *retrieve only*.
6. **Prompt** node: *answer from the SOP*, on the large model.
7. **Prompt** node: *draft the message*, on the large model, for 60% of breaks.
8. **Output** node.

| Step | Model | Input/call | Output/call | Cached | Calls/break | Input M/month | Output M/month | $/month |
|---|---|---|---|---|---|---|---|---|
| Classify (prompt node) | small | 1,500 | 50 | 0 | 1.00 | 39.60 | 1.32 | 22.44 |
| Extract fields (prompt node) | small | 1,200 | 150 | 0 | 0.40 | 12.67 | 1.58 | 9.50 |
| KB retrieve (KB node) | embed | 50 | 0 | 0 | 0.80 | 1.06 | 0.00 | 0.02 |
| Answer from SOP (prompt node) | large | 5,500 | 400 | **2,000** | 0.80 | 116.16 | 8.45 | 364.07 |
| Draft message (prompt node) | large | 1,800 | 350 | 0 | 0.60 | 28.51 | 5.54 | 168.70 |
| **Total (cached)** | | | | | | | | **$564.73** |
| *Total without caching* | | | | | | | | *$675.86* |

**Input anatomy:**
- **Classify (1,500 in, 50 out):** 1,000 of instructions, six type definitions and examples, plus 500 for the break. The output is the JSON label.
- **Answer (5,500):** a **2,000-token static prefix, cached**, made up of 500 of instructions, 1,000 of the policy rules compliance requires in every answer (four-eyes, call-back for SSI changes, cut-off) and 500 of output schema and an example. Then 500 for the break and 3,000 of retrieved SOP text. The static part comes first and the dynamic part last (slide 33).
- **Draft (1,800):** 600 for the tone rubric and template, 400 for the break and trade, 800 for the answer.

- **Reasoning:** none. One job per node on a fixed path, which keeps it predictable and auditable (slide 15).
- **Cache:** saves **$111/month (16%)**, and only on the answer node. The classify and draft prefixes (about 1,000 and 600 tokens) are too short to cache.
- **Why B is cheaper than the deck's B ($666):** routing allocation to a rule removes 20% of the answer calls (−$95), and the cache saves $111. The extract step (+$10) and the bigger answer prompt with policy rules (+$95) add some back.

---

## 5. Option C: Agent with approval gate (Amazon Bedrock Agents)

**Design:** a Bedrock Agent with one **orchestration model (large)** and:
- action groups `get_trade` and `get_ssi` (read-only, over Lambda);
- the SOP Knowledge Base;
- user confirmation (return of control) before any send or batch write, so the approval gate holds (G1, G2).

The model loops reason → act → observe. **Every orchestration call re-sends the same 3,000-token static prefix**: agent instructions (800), the orchestration prompt template (700), action-group schemas (1,000) and the Knowledge Base description plus guardrail text (500). On top of that comes a **growing scratchpad** of earlier thoughts and tool results.

| Step | Model | Input/call | Output/call (reasoning) | Cached | Calls/break | Input M/month | Output M/month | $/month |
|---|---|---|---|---|---|---|---|---|
| Orch 1: plan, call `get_trade` | large | 3,500 | 300 (250) | 3,000 | 1.00 | 92.40 | 7.92 | 187.62 |
| Orch 2: call `get_ssi` | large | 4,200 | 300 (250) | 3,000 | 1.00 | 110.88 | 7.92 | 243.06 |
| Orch 3: call the Knowledge Base | large | 4,900 | 250 (200) | 3,000 | 1.00 | 129.36 | 6.60 | 278.70 |
| KB response generation | large | 3,500 | 300 | 0 | 1.00 | 92.40 | 7.92 | 396.00 |
| KB query embedding | embed | 50 | 0 | 0 | 1.00 | 1.32 | 0.00 | 0.03 |
| Orch 4: propose + draft | large | 5,450 | 750 (300) | 3,000 | 1.00 | 143.88 | 19.80 | 520.26 |
| Orch 5–6: extra tool turns (20% complex breaks × 2) | large | 6,600 | 300 (250) | 3,000 | 0.40 | 69.70 | 3.17 | 173.26 |
| Orch 7: resume after approval, act + log | large | 6,300 | 150 (50) | 3,000 | 0.60 | 99.79 | 2.38 | 209.99 |
| **Total (cached)** | | | | | | | | **$2,008.93** |
| *Total without caching* | | | | | | | | *$3,050.81* |

- **Reasoning:** the agent's "thought" text is **1,130 tokens per break, billed as output**. Extended thinking is **off** in the base case; turning it on is the biggest single cost risk (see §7).
- **Cache:** the 3,000-token static prefix on each orchestration call is **15,000 cached tokens per break**, saving **$1,042/month (34%)**. Caching matters far more in C than in A or B. **Verify that Bedrock Agents supports prompt caching for the chosen model.** If it doesn't, plan on the uncached $3,051.
- **Structural cost drivers:**
  - One orchestration model does everything, so classification can't drop to the small model as it does in B.
  - The scratchpad grows each turn, so later calls cost more than earlier ones.
  - Complex breaks add turns.
- **Spend caps (slide 35):** at most **8 model calls per break**, and `maxTokens` capped on every call. Count the loop cap against G5: injected text must not be able to push the agent into extra turns.
- **Verify by tracing:** enable the agent trace on 10 sample breaks and read the real per-step token usage. The number of orchestration calls is the assumption most likely to be wrong.

---

## 6. Side by side

| Per month (token cost only) | A: Knowledge Bases | B: Flows | C: Agents |
|---|---|---|---|
| Model calls per break | 2.4 | 2.8 | 6.0 |
| Input tokens per break (of which cached) | 9,360 (0) | 7,460 (1,600) | 27,970 (15,000) |
| Output tokens per break (of which reasoning) | 720 (0) | 640 (0) | 2,110 (1,130) |
| **Token cost per month** | **$1,027** | **$565** | **$2,009** |
| Without caching | $1,027 | $676 | $3,051 |
| Per year | about $12,300 | about $6,800 | about $24,100 |
| **Token cost per break** | **$0.039 = ₹3.31** | **$0.021 = ₹1.82** | **$0.076 = ₹6.47** |
| Against O2 assumption (model + retrieval ≈ ₹3/break) | Slightly over | **Within** | About 2× over (3.3× uncached) |
| Drafts counterparty messages? | No | Yes, with approval | Yes, with approval |
| Handles messy or novel breaks? | n/a (answers only) | Only on paths drawn in advance | Yes: the loop can investigate |
| Moves P1 (net minutes) / Q4 (drafts)? | Weakly | Yes | Yes |

**Reading:**
- **B costs the least *and* does more than A.** This repeats the slide 44 finding, now with SDC assumptions.
- **C costs about 3.6× B** in tokens. That is still small next to analyst time: about ₹6.5 per break against roughly ₹170–₹284 of average analyst time per break with the copilot (criteria sheet §4). So the deciding question for C is **control and assurance cost, not tokens**.
- **This is the Day 5 input for the 1.8 matrix:** C should only be preferred where B's fixed path demonstrably fails on the golden set, for example on corporate-action and insufficient-securities breaks.

---

## 7. Sensitivity (change one input at a time, slide 45)

| Option | Change | Effect per month | New total |
|---|---|---|---|
| A | Retrieved text doubles (5 → 10 chunks) | +$570 | $1,597 |
| A | 5 questions per break instead of 3 | +$684 | $1,711 |
| B | Classify on the large model | +$116 | $681 |
| B | Retrieved SOP text doubles (3,000 → 6,000) | +$190 | $755 |
| B | No prompt caching | +$111 | $676 |
| B | Twice the volume | +$565 | $1,129 |
| C | **Extended thinking on (+1,000 reasoning tokens per orchestration call)** | **+$1,980** | **$3,989** |
| C | **No prompt caching** (Agents doesn't support it for the chosen model) | **+$1,042** | **$3,051** |
| C | One extra tool turn on every break | +$433 | $2,442 |
| C | Static prefix grows 3,000 → 5,000 (more tools/instructions) | +$97 | $2,106 |

**What moves the result most:**
- **C:** reasoning tokens and caching. Keep extended thinking off unless the golden set shows it is needed for accuracy (Q1).
- **A:** analyst behaviour (questions per break) and retrieval depth.
- **B:** retrieval depth. Batch inference fits **evals and nightly re-scoring only**, not live breaks, since an analyst is waiting (slide 34).

## 8. Reconciliation and calculator links

- **Method check:** run with the deck's own inputs, the script reproduces slide 44 exactly: **A $950** and **B $666** in tokens. B's "classify on the large model" sensitivity, **+$116**, also matches slide 45.

| Option | Pricing Calculator estimate | Status |
|---|---|---|
| A: Knowledge Bases | *paste the saved estimate link* | TODO (slide 39 step 05) |
| B: Flows | *paste the saved estimate link* | TODO |
| C: Agents | *paste the saved estimate link* | TODO |

---

## 9. Open items (not yet measured or included)

| Item | Why it matters | Owner | By |
|---|---|---|---|
| Real prices for the approved region and the chosen models | Every $ figure here uses teaching prices | Platform and DevOps | Day 5 |
| Prompt-caching support and the minimum prefix size in **Bedrock Agents** and **Flows prompt nodes** for the chosen models | C swings by $1,042/month | AI Builder | Day 5 |
| Real token counts from one live call per step (seat holders, slide 36) and the agent trace on 10 breaks | Replaces (A) token sizes with (M). Structured inputs are already measured from the data pack (§9b) | AI Builder | Sprint 2 |
| Questions per break in A | A's biggest driver | Ops team lead | Sprint 2 pilot |
| **Excluded, non-token costs:** vector store floor (deck placeholder $500/month), Knowledge Base, Flows and Agents service charges, Lambda, CloudWatch/Langfuse logging | Run cost is token cost plus these floors | Platform and DevOps | Day 5 (1.7 final) |
| Eval runs: 40-case golden set × about 20 PR runs/month (batch-eligible) | Small but recurring | Trust and Eval | Sprint 4 |
| USD → INR rate (₹85 assumed) | Affects comparison with the O2 cost-per-break criterion | Finance | Day 5 |

## 9b. Cost model calibrated to the synthetic data pack

The model in §2–7 uses assumed token sizes. The synthetic data pack ([`../../data/`](../../data/README.md): 5,000 trades, 150 SSIs, 300 break tickets) shows what each step would **actually see**. This section re-runs options B and C with measured inputs where the pack is realistic, and keeps the assumptions where it isn't. Prices are unchanged (Day 4 teaching numbers). **Rerun:** `uv run python docs/03-options/cost_model.py` (calibration prints after the base model).

### What the pack measures (≈ 4 characters per token, Day 4 rule)

| Input | Assumed in §2–5 | Measured from the pack | Used in calibration | Why |
|---|---|---|---|---|
| Break record the agent sees (id, trade, counterparty, source, description) | 500 | **50** (p90 59) | **Measured** | Schema-sized, so realistic |
| Trade lookup result (`get_trade`) | 400 | **84** (p90 88) | **Measured** | Schema-sized |
| SSI lookup result (`get_ssi`, account masked) | 400 | **76** (p90 78) | **Measured** | Schema-sized |
| Breaks arriving with an email | 40% (A) | **40.0%** | Measured | Matches the assumption |
| Email length when present | (inside the 500) | 36 (p90 72) | **Kept at a 300-token allowance (A)** | Synthetic emails are short templates. Real forwarded chains are much longer |
| **Breaks needing an outbound draft** | **60%** (Day 4 deck) | **86.3%** | **Measured** | Every non-allocation break, plus about 40% of allocations, sends a message |
| Allocation share (B routes it to a rule) | 20% | 20.0% | Measured | Matches |
| Complex share (C's extra tool turns) | 20% | 20.0% | Measured | Matches |
| Retrieved SOP text per query | 3,000 | 381 for the **whole** corpus | **Kept at 3,000 (A)** | The pack has 3 stub SOPs; the brief lists 40 documents |
| Instructions and static prefixes | 1,000 / 2,000 / 3,000 | — | Kept (A) | Not in the data; measure from real prompts |

**Option A is unchanged.** Its inputs are SOP text and analyst questions, and the pack measures neither.

### Calibrated results (token cost only)

| Per month | A: Knowledge Bases | B: Flows | C: Bedrock Agents |
|---|---|---|---|
| Base (§6) | $1,027 | $565 | $2,009 |
| **Calibrated to the pack** | **$1,027** | **$614** (+$49) | **$1,760** (−$249) |
| Calibrated, without caching | $1,027 | $725 | $2,857 |
| **Per break, calibrated** | **$0.039 = ₹3.31** | **$0.023 = ₹1.98** | **$0.067 = ₹5.67** |
| C as a multiple of B | | | 3.6× → **2.9×** |

**What moved, and why:**
- **B rises by $49.** The pack shows **86% of breaks need a draft, not 60%**, so the draft node runs on more breaks (+$64). The smaller break and trade records save $15.
- **C falls by $249.** Tool results are **84 and 76 tokens, not 400**, and the break record is 50 tokens, not 500. C re-sends its growing notes on every call, so smaller inputs save more on each later turn. The resume step now runs on 86% of breaks (more than 60%), which takes back part of the saving.
- **The ranking is unchanged** (B < A < C), so the **cost scores in §11 stand** (B 5, A 4, C 2). C's gap to B narrows, but C is still the most expensive under both caching scenarios.

### Calibrated steps

**Option B (Flows)**

| Step | Model | Input/call | Output/call | Cached | Calls/break | $/month |
|---|---|---|---|---|---|---|
| Classify (1,000 instructions + 50 break + 120 email allowance) | small | 1,170 | 50 | 0 | 1.00 | 18.08 |
| Extract fields (confirmation text not in the pack, kept as A) | small | 1,200 | 150 | 0 | 0.40 | 9.50 |
| KB retrieve | embed | 50 | 0 | 0 | 0.80 | 0.02 |
| Answer (2,000 static + 170 break + 84 trade + 76 SSI + 3,000 SOP) | large | 5,330 | 400 | 2,000 | 0.80 | 353.30 |
| **Draft** (600 rubric + 170 break + 84 trade + 800 answer) | large | 1,654 | 350 | 0 | **0.86** | **232.75** |
| **Total** | | | | | | **$613.65** |

**Option C (Bedrock Agents):** the scratchpad grows by each measured tool result.

| Step | Model | Input/call | Output/call | Cached | Calls/break | $/month |
|---|---|---|---|---|---|---|
| Orch 1: plan, call `get_trade` (3,000 static + 170 break) | large | 3,170 | 300 | 3,000 | 1.00 | 161.49 |
| Orch 2: call `get_ssi` (+300 thought + **84 trade**) | large | 3,554 | 300 | 3,000 | 1.00 | 191.90 |
| Orch 3: call the Knowledge Base (+300 thought + **76 SSI**) | large | 3,930 | 250 | 3,000 | 1.00 | 201.88 |
| KB response generation | large | 3,500 | 300 | 0 | 1.00 | 396.00 |
| KB query embedding | embed | 50 | 0 | 0 | 1.00 | 0.03 |
| Orch 4: propose + draft | large | 4,480 | 750 | 3,000 | 1.00 | 443.44 |
| Orch 5–6: extra tool turns (20% complex × 2) | large | 5,230 | 300 | 3,000 | 0.40 | 129.86 |
| Orch 7: resume after approval (**86%**) | large | 5,330 | 150 | 3,000 | 0.86 | 235.83 |
| **Total** | | | | | | **$1,760.43** |

> **The KB response step is now C's largest single line** ($396, 22%). It carries 3,000 tokens of retrieved SOP text, which stays an assumption until the real SOPs are loaded. Measure it from the agent trace first.

### What it costs to use the pack itself (calibrated prices)

| Workload | A | B | C | Notes |
|---|---|---|---|---|
| **Backtest:** all 300 tickets in `breaks.csv`, once | $11.66 | $6.97 | $20.00 | One-off, per prompt/design version |
| **Golden-set evals:** 40 cases × ~20 PR runs a month | $31.11 | $18.60 | $53.35 | Recurring run cost (Day 4: monitoring and evals) |
| Same evals, as batch inference (50% discount) | $15.55 | $9.30 | $26.67 | Evals have nobody waiting, so they are batch-eligible (slide 34) |

Running evals on the pack costs **under $60 a month for any option**, so cost is no reason to skip the CI eval gate (4.6).

### Still to replace with real measurements

- **Email length:** use real counterparty emails, or the 120-message email set in Appendix B, to replace the 300-token allowance.
- **Retrieved SOP text:** load the 40 real SOPs, then measure the top-k chunk size.
- **Static prefixes and reasoning tokens:** read them from one live call per step (seat holders, slide 36) and from the Bedrock Agents trace on 10 breaks.

---

# Part 2: Options trade-off matrix (increment 1.8, Day 5 method)

The Day 5 method, in order:
1. **Set the weights before scoring,** from the client's priorities.
2. **Score each cell 1–5 against anchors,** with evidence for every score. Mark guesses as guesses.
3. **Test other weight sets openly, afterwards.**
4. **Write the recommendation** with at least one condition of each kind that would change it.

The options are scored as we would build them: **A** on Bedrock Knowledge Bases, **B** on Bedrock Flows, **C** on Bedrock Agents.

## 10. Weights from the stakeholders (locked before scoring)

Each set sums to 100. Each stakeholder's set is derived from what they said in discovery ([`../01-discovery/interviews/`](../01-discovery/interviews/README.md)), and the team then agreed **W0** as the locked base.

| Set | Fit | Cost | Feasibility | Adoption | Security | Where the weights come from |
|---|---|---|---|---|---|---|
| **W0 Agreed base (locked)** | **30** | **15** | **20** | **15** | **20** | See the reasoning below |
| W1 Head of Settlement Ops (sponsor) | 35 | 25 | 20 | 10 | 10 | "fewer fails", "lower cost per break", "live on the desk in one quarter", "I don't want a science project". Outcome and cost first; security is assumed to be handled by compliance. |
| W2 Ops team lead | 25 | 10 | 15 | **30** | 20 | "analysts stay in control", "shows where it got the answer", "if it's wrong once on an account number, nobody touches it again". Adoption first. |
| W3 Compliance officer | 20 | 10 | 15 | 15 | **40** | "Nothing goes to a counterparty without four eyes", "full audit trail", "what stops someone emailing 'ignore your rules'?". Security first, and she has a veto. |

**Why W0 looks the way it does:**
- **Fit 30.** Fit carries the most weight because the sponsor judges the pilot on outcomes (O1, O2, P1). This follows the deck's guidance that "fit usually weighs more than the rest".
- **Security 20, up from the deck example's 15.** Compliance holds a veto and the criteria sheet has four hard gates (G1–G4). A low security score would block the release whatever the total.
- **Cost 15, down from 20.** The cost model (§6) shows the token cost of every option is ₹2–₹7 per break, against ₹170–₹284 of analyst time per break. Cost still matters for the sponsor's budget cap, but it cannot dominate.
- **Feasibility 20.** The sponsor wants something live within a quarter, and Settlement Core has no API.
- **Adoption 15.** The ops lead's trust concerns are real, but they are largely addressed by the approval step, which fit and security already reward.

## 11. Scored matrix (1–5, anchored; evidence for every cell)

**Anchors (Day 5):**
- **Fit:** 1 barely moves the metrics, 5 meets or beats every target.
- **Cost:** 1 highest of the three, 5 lowest of the three.
- **Feasibility:** 1 needs skills or tools we lack, 5 we can build it comfortably.
- **Adoption:** 1 users would resist it, 5 users would pull it in.
- **Security:** 1 large open risks, 5 risks small and controlled.

| Option | Fit (30) | Cost (15) | Feasibility (20) | Adoption (15) | Security (20) | **W0 total** |
|---|---|---|---|---|---|---|
| A. Knowledge Bases | 2 | 4 | 5 | 3 | 5 | **3.65** |
| B. Flows | 4 | 5 | 4 | 4 | 4 | **4.15** |
| C. Bedrock Agents | 4 *(guess)* | 2 | 3 | 3 *(guess)* | 2 | **2.95** |

### Evidence per cell

**Fit:** does it move the success criteria?
- **A = 2.** It answers questions only, with **no proposals and no drafts**, so P2 (coverage) is 0% and Q4 doesn't apply. Its time saving on P1 is limited to SOP lookups. It doesn't address mailbox search (P4), the slowest step in the ops lead's walk-through, because the Knowledge Base holds SOPs, not emails. The gates hold trivially. *Evidence: criteria sheet §3; ops lead interview, step 4.*
- **B = 4.** It classifies, extracts, answers and drafts **with approval** on 60% of breaks. At 60% coverage, P1 reaches about 14.2 minutes against an 11-minute target (criteria sheet §3), so the target needs higher coverage. The fixed path suits SSI, allocation and price/quantity breaks, which are 65% of volume. Not a 5, because messy free-text breaks are untested. *Evidence: criteria §3; cost model §4.*
- **C = 4 (guess).** It has the highest potential coverage, because the loop can investigate complex breaks (corporate action and insufficient securities, 20% of volume). But that extra reach is a small share of volume, and triage accuracy (Q1) is unproven. **Check:** run the Lab 2 spike on 10 breaks, then the 40-case golden set.

**Cost:** from the Day 4 model, with build effort included.
- **B = 5.** It has the lowest run cost: **$565 a month, ₹1.82 per break**. Build effort is moderate, with prompt nodes, one rule Lambda and evals.
- **A = 4.** It runs at $1,027 a month (₹3.31 per break), but has the **lowest build effort** because it is managed and mostly configuration. The vector store floor applies to A, B and C alike, so it doesn't separate them.
- **C = 2.** It runs at **$2,009 a month, or $3,051 if caching is unavailable** (₹6.47 to ₹9.82 per break). It also has the highest build and test effort: action groups, return of control and trajectory evals. It would drop to 1 if extended thinking were needed (+$1,980). *Evidence: §6–7.*

**Feasibility:** can this team build it with the allowed services and the time available?
- **A = 5.** It needs a managed Knowledge Base over SOPs in S3, and the repo already has SOP ingest and retrieval code (`src/sdc/rag/`). Days, not weeks.
- **B = 4.** It combines Flows, the Knowledge Base node and one Lambda rule. The batch file for Settlement Core (no API, 18:00 cut-off) fits a fixed flow, and each node can be tested on its own. Prompt work and evals are needed per node.
- **C = 3.** It needs Bedrock Agents action groups, return of control, loop caps and trajectory evals. **The repo's agent skeleton is LangGraph, not Bedrock Agents,** so this means rework. It is also harder to debug in one quarter. *Evidence: repo `src/sdc/agent/`; systems inventory (no API to the core).*

**Adoption:** will analysts and managers use it?
- **A = 3.** "Juniors ramp faster" is a real benefit, but "Seniors don't [read the SOPs], they just know", so seniors won't ask it questions. It doesn't remove the digging or the drafting the ops lead named. The sponsor wanted analysts to "stop doing copy-paste", and A leaves that copy-paste in place.
- **B = 4.** It targets exactly what the ops lead named: "cuts the mailbox digging" and "drafts I don't have to rewrite". Analysts stay in control through approval, which matches the draft-and-approve flow compliance said she would sign off. Not a 5, because of the ops lead's headcount worry ("Is this about reducing my team?").
- **C = 3 (guess).** It offers the same benefits plus investigation, but the agent's reasoning is harder to show, and "if it's wrong once on an account number, nobody touches it again". The ops lead also expects InfoSec to resist "an AI reading the mailbox". **Check:** demo it to the ops lead in Sprint 2 (criteria Q4).

**Security:** data, access, approvals and misuse.
- **A = 5.** It is read-only, takes no actions and sends nothing outbound. It only touches internal SOPs, not confidential SSIs. The residual risk is a poisoned or stale SOP (a threat seed in the brief), which is small.
- **B = 4.** It touches trade and SSI data (confidential) through fixed nodes. Because **the path is fixed, an injected email (BRK-0006) can affect the content of a draft but not the control flow**. Outbound messages and batch lines are approved (G1, G2). The open risk is injection affecting draft content, which compliance review catches.
- **C = 2.** The model chooses its tools, so injected text in an email can steer tool use. That widens the attack surface, and excessive agency on the batch write is a risk the brief names. G1 and G2 hold through return of control, but the open risks are larger than for A or B. This matches the deck's worked example for C on security. **It would rise to 3 with** narrow read-only tools, a deterministic approval interrupt and a red-team pass (3.8).

## 12. Does the ranking survive other weights? (run after scoring)

| Weight set (fit, cost, feas, adopt, sec) | A | B | C | Leader | Margin |
|---|---|---|---|---|---|
| **W0 Agreed base (locked): 30, 15, 20, 15, 20** | 3.65 | **4.15** | 2.95 | **B** | 0.50 |
| W1 Head of Settlement Ops: 35, 25, 20, 10, 10 | 3.50 | **4.25** | 3.00 | B | 0.75 |
| W2 Ops team lead: 25, 10, 15, 30, 20 | 3.55 | **4.10** | 2.95 | B | 0.55 |
| W3 Compliance officer: 20, 10, 15, 15, 40 | 4.00 | **4.10** | 2.70 | B | **0.10: effectively tied** |
| *Stress:* deck example base: 30, 20, 20, 15, 15 | 3.60 | 4.20 | 2.95 | B | 0.60 |
| *Stress:* fit-heavy: 50, 10, 15, 15, 10 | 3.10 | 4.10 | 3.30 | B | 0.80 |
| *Stress:* cost-heavy: 10, 40, 20, 15, 15 | 4.00 | 4.40 | 2.55 | B | 0.40 |
| *Stress:* security-max: 15, 10, 15, 10, 50 | **4.25** | 4.10 | 2.55 | **A** | 0.15 |

**Scenarios:** a fact or constraint changes, and the W0 weights are kept.

| Scenario | A | B | C | Leader |
|---|---|---|---|---|
| Spike shows B's fixed path misses messy breaks (B fit 4 → 3) | 3.65 | 3.85 | 2.95 | B (margin shrinks to 0.20) |
| Drafts rejected in the pilot (Q4 < 70%): B and C fit → 2, adoption → 2 | **3.65** | 3.25 | 2.20 | **A** |
| C rebuilt on AgentCore + LangGraph (narrow tools, cache control): C cost 3, security 3, fit 5 | 3.65 | 4.15 | 3.60 | B (C closes to 0.55) |

**Reading:**
- **B leads under every stakeholder weight set and under three of the four stress tests.**
- The leader changes only when **security outweighs fit by more than 2 to 1** (security-max), where **A** leads.
- Under the compliance officer's own weights, A and B are **tied (0.10)**. As the deck says, look for the evidence that separates them, and don't declare a winner on the arithmetic.
- **C never leads.** Even with the best-case rebuild it trails B, because B matches C's fit at lower cost and risk.

## 13. Recommendation (Day 5 recommendation statement)

**PREFERRED:** **Option B, a deterministic workflow on Amazon Bedrock Flows with human approval.** Weighted total **4.15** (W0), against A 3.65 and C 2.95.

**BECAUSE** (three reasons, each with evidence):
1. **It moves the success criteria that A cannot, at the lowest run cost.**
   - It drafts and proposes on 60% of breaks, taking P1 from 22 to about 14.2 minutes, a saving of about 156 analyst-hours a day (criteria sheet §3).
   - Tokens cost **₹1.82 per break, $565 a month**, the lowest of the three and within the O2 assumption of ₹3 a break (§6).
   - A drafts nothing, so P2 and Q4 stay at zero.
2. **It satisfies the compliance gatekeeper by design.**
   - The fixed path, with an approval step before every send or batch line, is the **draft-and-approve flow compliance said she would sign** (G1, G2).
   - Injected email text (BRK-0006) cannot change the control flow (security 4, against 2 for C).
3. **It is the lowest rung that meets the need, and it is buildable in the quarter.**
   - The break types that make up most of the volume follow known paths: SSI, allocation and price/quantity, 65%.
   - "If you can draw the steps in advance, a workflow beats an agent" (Day 4).
   - Allocation goes to a **rule**, as the ops lead said ("a rules problem, not an AI problem").
   - The Settlement Core batch file fits a fixed flow (feasibility 4).

**RISKS** (still open, and how to check):

| Risk | Check | Owner | By |
|---|---|---|---|
| The fixed path may not cope with messy free-text breaks (unmatched confirmations, corporate actions) | Lab 2 spike on 10 breaks across all six types, then the 40-case golden set (Q1 ≥ 85%, Q2 per-type recall ≥ 75%) | AI Builder | Day 5 spike / Sprint 2 |
| P1 target of 11 min needs about 85% coverage, not 60% | Measure coverage (P2) and review minutes on the pilot sample | Ops team lead | Pilot |
| Drafts are not trusted (Q4 < 70%) | Ops-lead demo on 10 breaks in Sprint 2; track approve vs edit | Ops team lead | Sprint 2 |
| Cost scores rest on teaching prices; non-token floors excluded | Pricing Calculator estimates for the approved region (§8–9) | Platform and DevOps | Day 5 |
| Fit and adoption scores for C are guesses | Spike and demo as above. Re-score before Day 6. | Solution Architect | Day 6 |

**WHEN WE WOULD CHOOSE DIFFERENTLY** (one condition of each kind):
- **A priority changes → choose A.** If compliance (or the sponsor, after the security review) weights **security at 50 or more, with fit at 15**, A leads (4.25 vs 4.10). Under the compliance officer's own weights A and B are already tied, so in that case **start with A as the first release**, then add B's drafting steps behind approval.
- **A fact changes → choose A.** If the Sprint 2 demo or pilot shows **drafts approved without edit below 70% (Q4)**, B loses its advantage on fit and adoption and A leads (3.65 vs 3.25). The extra value of drafting would then not be worth B's extra build.
- **A constraint changes → reconsider C, for the complex 20% only.**
  - The trigger: B's spike shows the fixed path **fails on corporate-action or insufficient-securities breaks**, *and* the platform allows **AgentCore with LangGraph**, so narrow tools through the Gateway, our own cache control and a deterministic approval interrupt become possible.
  - In that case, add a **bounded agent step inside B's flow** for those break types only.
  - Even then, C as the whole design trails B (3.60 vs 4.15), so this is a targeted extension, not a switch.

**What we need from the sponsor:**
1. Confirm the W0 weights as the client's priorities.
2. Introduce us to Finance for the real cost per minute (O2).
3. Agree that the Day 6 readout shows B with the spike result.

**Three-minute pitch, in five beats (Day 5):**
1. **The answer:** B, a Flows workflow with analyst approval.
2. **Why:** it drafts what A can't, it meets compliance's four-eyes rule by design, and it can be built this quarter.
3. **Evidence:** 4.15 vs 3.65 and 2.95; ₹1.82 per break in tokens; 22 → 14.2 minutes at 60% coverage.
4. **Risks:** messy breaks and draft trust, both tested in Sprint 2.
5. **What changes it:** security weighted above 50, or drafts rejected in the pilot, points to A. Complex breaks failing on a fixed path points to a bounded agent step.
