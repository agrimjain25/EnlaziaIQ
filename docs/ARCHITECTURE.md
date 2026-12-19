# EnlaziaIQ architecture

## Decision authority
Eligibility is decided only by `backend/engine.py` (three-valued rules, proof trace). Gemini may extract facts, order safe
tools (agent loop) and draft explanations. Every model-written sentence passes `engine.verify_claim` or is replaced by a template.

```mermaid
flowchart TB
  UI[Browser UI] --> API[Starlette API: backend/app.py + backend/extras.py]
  API --> LOOP[Agent loop: allowed-tool preconditions + controller]
  LOOP -->|orders tools only| TOOLS[extract / evaluate / pick / next_question / pathway / explain / verify]
  TOOLS --> ENG[Deterministic engine + proof traces]
  ENG --> PACKS[Rule packs: data/schemes.json + facts.json]
  TOOLS --> VER[Verifier gates every explanation]
  API --> RDY[readiness.py + readiness_ext.py deep audit]
  RDY --> DOCR[data/document_rules.json]
  PACKS --> PC[packcheck: schema + coverage]
  PACKS --> ING[ingest: guideline text -> draft pack -> human review -> merge]
  PC --> GATE[gate + gate_full + mutation_full + parity in CI and Docker build]
  GATE --> REL[Release]
  API --> Q["/api/quality: live validation + measured reports"]
```

## Module map (backend/)
| Module | Role |
|---|---|
| `engine.py` | Rules engine, planner, pathway, verifier, regression runner |
| `packcheck.py` | Pack schema validator and rule-by-rule regression coverage |
| `boundary.py` | Generates `data/regression_extended.json` (pass, fail, boundary, missing case for every rule) |
| `gate_full.py` | Release gate: core + extended + reviewed cases + pack validity + coverage |
| `mutation_full.py` | Injects 255 single defects (one at a time) across every rule; reports mutation score |
| `parity.py` | Randomised Python-vs-JS engine agreement test |
| `agent_loop.py` | Tool-calling loop; controller orders tools, preconditions and verifier are fixed |
| `autopilot.py` | Watcher, Scout, Drafter, Critic, Tester and Triage agents for rule maintenance (see `AUTOPILOT.md`) |
| `readiness_ext.py` | Validity, authority, signature, stamp, name and value checks per document |
| `ingest.py` | Propose / validate / merge workflow for new packs |
| `*_benchmark.py` | Measured reports written to `benchmarks/` (synthetic, see Known limits) |
| `casework.py` | Prepare My Application: `/apply` page, `POST /api/case` (story to question to application pack and draft letter, stateless), `POST /api/impact` (rule-change simulation only) |
| `extras.py` | `POST /api/agent/loop`, `POST /api/documents/deep-audit`, `GET /api/quality` |

## Adding a new scheme
1. `python -m backend.ingest propose guideline.txt --id my_scheme --source https://official...` (Gemini drafts rules with clause citations), or write the pack JSON by hand.
2. `python -m backend.ingest validate packs/proposed/my_scheme.json`, then review every rule against the official text.
3. `python -m backend.ingest merge packs/proposed/my_scheme.json` (stays `review: pending`).
4. `python -m backend.boundary --write` creates its regression cases; `python -m backend.gate_full` must pass; `python build_data.py` refreshes the browser data.

No engine code changes. `packs/examples/zz_synthetic_pack.json` shows a second country added the same way.

## Scaling path
- Measured: `benchmarks/scale-report.json` times the engine with up to 2,000 synthetic packs in one process (engine only, no HTTP or LLM).
- Single instance today: SQLite and an in-memory rate limiter. To scale out, move storage behind a repository interface (SQLite to Postgres) and use a shared limiter (for example Redis). The engine and agent loop are stateless.
- Rule freshness: the autopilot Watcher detects source-page changes; the Drafter, Critic and Tester agents propose rule updates and a human approves them (see `AUTOPILOT.md`).

## Known limits
- All packs are `review: reviewed` (transcribed by the team, checked by one external reviewer); PMEGP and Lek Ladki are partial demonstration packs.
- The generated benchmarks are rule-contract checks, not real-world accuracy.
- The verifier is rule-and-pattern based: it handles tested claims conservatively but does not understand every paraphrase. Reports: `benchmarks/verifier-report.json` and `benchmarks/verifier-deep-report.json`.
- When a conditional rule waits on an evidence fact, the planner asks for the missing evidence fact instead of repeating an answered threshold fact. The five-persona UX report is a simulation, not a user study.
- See `SCOPE.md` and `SOURCE_CHECK.md` for pack scope and source checks, and `AUTOPILOT.md` for the agent workflow and limits.
