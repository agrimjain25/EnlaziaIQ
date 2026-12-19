# Judge's guide: where each rubric criterion is evidenced

| Criterion | Evidence in this repo | How to check |
|---|---|---|
| Technical Architecture & Engineering Depth (35%) | Three-valued engine with proof traces (`backend/engine.py`), bounded tool-calling agent loop (`agent_loop.py`), maintenance agents with retry/trace (`autopilot.py`), gate + mutation + Python/JS parity tests | `python -m backend.gate_full`, `python -m backend.mutation_full`, `python -m backend.parity`, `python -m pytest -q` |
| Innovation & Originality (25%) | Proof-carrying eligibility, separate readiness audit, claim verifier that blocks unsupported text, verified failures turned into regression cases that gate release | `docs/ARCHITECTURE.md`, `/api/regression?mutate=lte` |
| Real-World Utility & Scalability (25%) | 26 India packs across agriculture, education, health, pensions, enterprise; adding a pack needs no engine change (`backend/ingest.py`); engine-only timing (no HTTP, no LLM) is in `benchmarks/scale-report.json`; guardrails: rate limiting, upload consent, evidence retention and delete-by-id (`backend/app.py`), admin-token rule desk, verifier blocks approval promises | `docs/BUSINESS.md` for the commercial wedge and `docs/ARCHITECTURE.md` for the scaling path |
| Execution & Demo Clarity (15%) | Live deployment, walkthrough video, README run steps, one-command checks | https://enlaziaiq.onrender.com/, https://youtu.be/HYfMQzzOWco, README "Run" section |

## Reading the numbers honestly
- Contract benchmarks (100%) are generated from the rules, so they prove the engine implements the encoded rules, not that the rules match law. The hand-written core suite alone kills 70.6% of injected defects (see `benchmarks/mutation-report.json`); the generated cases close the rest.
- Verifier (hand-written claims): 0 unsupported claims were wrongly passed in the tested sets. Legitimate claims allowed: 14/15 on the development set. On the 32-claim held-out set, the pattern gate allows 8/13 legitimate claims and the model-assisted deep check 12/13.
- were checked by one external reviewer (see docs/RULE_REVIEW_WORKSHEETS.md); no independent accuracy benchmark exists yet.

## Error handling and edge cases
- No model key: every flow falls back to deterministic templates and a fixed tool policy.
- Model errors, 429/500/503: retried with backoff, then the deterministic path is used.
- Missing facts: outcome is `unknown`, never assumed. Unreadable document fields stay `unknown`.
- Unsupported or approval-promising text is blocked by the verifier and replaced by a template.
- Rate limiting, upload consent, evidence retention and delete-by-id are enforced in `backend/app.py`.
- Every agent step is returned as a trace (`POST /api/agent/loop`, field `trace`), showing the tool, who chose it (model or fixed policy) and the result.

## Coverage
India is the only live jurisdiction. The header shows every other country greyed out as planned. A new country is added as a pack with its own sources, not by changing the engine. Hindi, English, Dutch and Spanish cover the core UI; long rule text stays in the official source language.
