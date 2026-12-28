# Settlement Desk Copilot (SDC)

A copilot for post-trade exception handling at Northbridge Securities (a fictional firm). It triages a
trade break, grounds its answer in the SOPs, looks up trade and SSI data through MCP tools, drafts a
counterparty message, and **waits for an analyst to approve it** before anything happens.

All data in `data/` is synthetic. Do not commit real client data, secrets or model keys.

## Team roles (update every sprint)

| Member | Sprint 1 | Sprint 2 | Sprint 3 | Sprint 4 |
|---|---|---|---|---|
| M1 | Client Lead | Trust and Eval | Platform | Builder |
| M2 | Architect | Client Lead | Trust and Eval | Platform |
| M3 | Builder | Architect | Client Lead | Trust and Eval |
| M4 | Platform | Builder | Architect | Client Lead |
| M5 | Trust and Eval | Platform | Builder | Architect |

## Layout

```
sdc/
  docs/               01-discovery ... 07-runbook (Sprint deliverables)
  data/               synthetic data pack: breaks, trades, SSIs, SOPs
  src/sdc/
    api/              FastAPI app for the ops console
    agent/            LangGraph agent: graph.py, state.py, nodes/
    llm/              Bedrock Converse client + structured triage (2.1)
    rag/              ingest.py (S3 + Knowledge Base), retriever.py (cited SOP retrieval)
    mcp_servers/      trade_lookup/, ssi_lookup/ (read-only MCP servers)
    integrations/     settlement_batch.py (legacy batch file, four-eyes enforced)
    guardrails/       account-number redaction (Bedrock Guardrails in Sprint 3)
    observability/    tracing hook (Langfuse in Sprint 4)
  evals/              golden_set.jsonl, run_evals.py
  tests/              pytest
  infra/              CDK or Terraform (Sprint 4)
  frontend/           React + Vite ops console (Vitest + Testing Library)
```

The agent graph is `intake → classify → extract → retrieve_sop → lookup → propose → approve (interrupt) → act → log`.
Low-confidence breaks go to `escalate → log` instead. The nodes are offline placeholders, so everything
runs without AWS. Replace them one increment at a time (look for `TODO(...)` in the code).

## Backend (Python, uv)

```bash
uv sync                                   # create .venv and install
uv run uvicorn sdc.api.app:app --reload   # API on http://localhost:8000 (docs at /docs)
uv run pytest                             # tests
uv run ruff check . && uv run ruff format .
uv run python evals/run_evals.py          # offline eval over the golden set
uv run python -m sdc.mcp_servers.trade_lookup.server   # run an MCP server over stdio
uv add <package>                          # add a dependency
```

Settings come from `SDC_*` environment variables or `.env` (see `.env.example`). In SageMaker Studio,
AWS credentials come from the execution role. Never put keys in `.env`.

## Frontend (React, TypeScript, Vite)

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173, proxies /api to the backend on :8000
npm test           # Vitest + React Testing Library
npm run lint && npm run build
```

**In SageMaker Studio**, open the dev server through the Jupyter proxy:

```bash
VITE_BASE=/jupyterlab/default/proxy/absolute/5173/ npm run dev
# then browse to https://<your-studio-domain>/jupyterlab/default/proxy/absolute/5173/
```

## Conventions

- One small PR per increment, reviewed by someone in a different role.
- Disclose AI-assisted commits in the PR description; the author must be able to explain every line.
- CI (`.github/workflows/ci.yml`) runs ruff, pytest, the offline eval gate, and frontend lint, tests and build.
