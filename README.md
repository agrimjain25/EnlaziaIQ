# EnlaziaIQ

**Know what you qualify for. Prove why. Apply with confidence.**

EnlaziaIQ is an AI-assisted public-benefits discovery and application-readiness platform. It helps people identify potentially relevant government schemes, understand eligibility requirements, check supporting document information and prepare applications with evidence-backed guidance.

The platform combines a deterministic eligibility engine with bounded AI agents, source-linked rules, document-readiness checks and a human-reviewed rule-maintenance workflow.

Built for the **Zyrelyx Global AI Hackathon 2026**.

---

## Project Links

- **Live Demo** — [Open EnlaziaIQ](YOUR_LIVE_DEMO_URL)
- **Source Code** — [GitHub Repository](YOUR_GITHUB_REPOSITORY_URL)
- **Technical Walkthrough** — [Watch Demo Video](YOUR_DEMO_VIDEO_URL)

---

## The Problem

Public-benefit information is often distributed across government portals, official guidelines and scheme-specific documents.

Applicants and support staff face several challenges.

- Discovering schemes relevant to a person's circumstances.
- Understanding eligibility conditions and exclusions.
- Identifying missing or inconsistent document information.
- Understanding why an application may have been rejected.
- Keeping eligibility guidance aligned with changing official rules.

EnlaziaIQ brings these steps into a structured workflow with transparent decision traces and human oversight.

## The Solution

EnlaziaIQ connects benefit discovery, eligibility evaluation and application preparation through a shared rules engine.

The system uses AI to assist with interpreting user input and selecting permitted workflow actions. Eligibility outcomes are calculated by deterministic rules.

Each evaluation can expose the conditions checked, the facts used and the information still required.

### Current Coverage

The prototype contains 26 India-focused scheme packs across categories including education, agriculture, pensions, healthcare and enterprise support.

The architecture supports adding jurisdiction-specific rule packs. Other countries appear in the interface as planned coverage.

Scheme packs have documented limitations. Results represent evaluations against the encoded conditions and do not constitute official government decisions.

---

## Key Features

### 1. Benefit Discovery

Users describe their circumstances or provide structured information.

The platform identifies relevant schemes from the configured catalogue and evaluates them against available facts.

### 2. Explainable Eligibility

The rules engine supports three primary outcomes.

| Outcome | Meaning |
|---|---|
| Eligible | The available facts satisfy the encoded conditions. |
| Not eligible | At least one applicable encoded condition is not satisfied. |
| Unknown | Information required for a decision is missing or unresolved. |

Evaluation traces show the conditions checked and the evidence used.

An eligible result does not guarantee government approval or selection.

### 3. Application Readiness

The platform checks supplied document information against scheme-specific requirements.

Checks can include

- Document issue dates.
- Issuing authorities.
- Required signatures and stamps.
- Name consistency.
- Agreement between document values and profile information.

Document checks rely on extracted or user-confirmed fields. They do not authenticate government documents.

### 4. Guided Application Preparation

The application workflow collects information through targeted questions and prepares a structured application pack.

It can provide

- Relevant scheme results.
- Eligibility explanations.
- Documents to carry.
- Draft application letters.
- Information requiring clarification.
- Hypothetical rule-change simulations.

### 5. AI-Assisted Agent Workflow

When Gemini is configured, the bounded agent can select from permitted tools.

The workflow includes fact extraction, evaluation, question planning, explanation and verification.

A deterministic policy is available when model assistance is unavailable or a model call fails.

### 6. Rule Maintenance

The rule-maintenance workflow includes Watcher, Scout, Drafter, Critic, Tester and Triage components.

These components support source monitoring, proposed rule updates and validation.

Changes require human approval through the rule desk before becoming active.

### 7. Regression Protection

The project includes regression tests, generated boundary cases, mutation testing and Python/JavaScript parity checks.

Reviewed reports can be added to the live regression suite through the reviewer workflow.

---

## User Workflows

### Find My Benefits

Available at `/#/find-my-benefits`.

Users can discover relevant schemes, inspect eligibility traces, review document readiness and interpret rejection remarks.

### Prepare My Application

Available at `/apply`.

Users can provide a description of their situation, answer follow-up questions, check certificate information and prepare an application checklist.

The `/case` route redirects to `/apply`.

Both workflows use the same eligibility engine.

---

## System Architecture

```mermaid
flowchart LR
    U[Browser Interface] --> API[Starlette API]

    API --> A[Bounded Agent Workflow]
    A --> L[Optional Gemini Integration]
    A --> E[Deterministic Rules Engine]

    E --> R[Jurisdiction Rule Packs]

    API --> D[Document Readiness Checks]
    API --> V[Evidence Records]
    API --> C[Application Preparation]

    API --> F[Reviewed Failure Queue]
    F --> G[Regression Suite]

    M[Rule Maintenance Agents] --> H[Human Review]
    H --> R

    T[CI and Build Checks] --> G
```

### Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Starlette |
| API validation | Pydantic |
| AI integration | Google Gemini API, optional |
| Eligibility | Deterministic rules engine |
| Storage | SQLite |
| Deployment | Docker, Uvicorn |
| Testing | pytest, Node.js test runner |
| Continuous integration | GitHub Actions |

### Decision Authority

The rules engine determines eligibility outcomes.

Gemini can assist with extraction, explanation and permitted action selection. It cannot directly override the eligibility result.

Model-generated explanations are checked by the verifier. Unsupported explanations can fall back to deterministic templates.

---

## Local Setup

### Prerequisites

- Python 3.13
- Node.js 22 or a compatible newer version for JavaScript tests
- A Gemini API key for optional model-assisted features

### Windows PowerShell

Create and activate a virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies.

```powershell
python -m pip install -r requirements-dev.txt
```

Configure the local database.

```powershell
$env:DB_PATH="reports.db"
```

For reviewer access, set a private random token.

```powershell
$env:ADMIN_TOKEN="YOUR_PRIVATE_ADMIN_TOKEN"
```

For optional Gemini integration, set your API key.

```powershell
$env:GEMINI_API_KEY="YOUR_PRIVATE_GEMINI_API_KEY"
```

Start the server.

```powershell
uvicorn backend.app:app --reload
```

Open the application at

http://localhost:8000

The deterministic workflow can run without a Gemini API key.

The reviewer interface is available at `/admin` when an admin token is configured.

### Environment Variables

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Enables optional Gemini integration. |
| `GEMINI_MODEL` | Overrides the configured Gemini model ID. |
| `ADMIN_TOKEN` | Protects reviewer actions. |
| `DB_PATH` | Specifies the SQLite database path. |
| `EVIDENCE_RETENTION_DAYS` | Sets evidence retention from 1 to 365 days. |
| `AUTOPILOT_HOURS` | Sets the automatic maintenance interval. A value of `0` disables scheduling. |
| `SCOUT_SOURCES` | Specifies official listing URLs for the Scout component. |
| `TRUST_PROXY` | Enables the configured proxy-header handling when set to `1`. |

The application reads environment variables from the process environment.

Keep API keys, admin tokens and private database files outside version control.

---

## API Overview

### Discovery and Evaluation

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check service availability. |
| GET | `/api/catalog` | Retrieve the scheme catalogue. |
| GET | `/api/freshness` | Inspect recorded rule freshness. |
| POST | `/api/agent` | Run the guided discovery workflow. |
| POST | `/api/agent/loop` | Run the bounded tool-calling workflow. |
| POST | `/api/evaluate` | Evaluate supplied facts. |
| POST | `/api/pathway` | Explore unmet requirements. |
| POST | `/api/verify` | Check a claim against an evaluation. |
| POST | `/api/explain` | Generate an explanation. |
| POST | `/api/decode` | Interpret a rejection remark. |

### Application Preparation

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/case` | Prepare an application case. |
| POST | `/api/impact` | Simulate a numerical rule change. |
| POST | `/api/documents/extract` | Extract visible document fields with consent. |
| POST | `/api/documents/audit` | Check supplied document information. |
| POST | `/api/documents/deep-audit` | Run additional document-readiness checks. |

### Evidence and Review

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/evidence` | Store an evidence record with consent. |
| GET | `/api/evidence/{id}` | Retrieve an evidence record. |
| DELETE | `/api/evidence/{id}` | Delete an evidence record. |
| POST | `/api/reports` | Submit a report for review. |
| GET | `/api/reports` | Retrieve review information. |
| POST | `/api/reports/{id}/confirm` | Confirm a report through the reviewer workflow. |

### Rule Maintenance

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/autopilot` | Inspect maintenance status. |
| POST | `/api/autopilot` | Perform authorized maintenance actions. |
| GET | `/api/regression` | Run the regression suite. |
| GET | `/api/quality` | Inspect quality information. |

Reviewer operations require the configured `x-admin-token` header.

Profile endpoints accept jurisdiction information such as

```json
{
  "country": "IN",
  "region": "Maharashtra"
}
```

---

## Scheme Data

`build_data.py` contains the built-in fact definitions and scheme packs.

Scheme packs include

- Scheme names and descriptions.
- Jurisdiction information.
- Eligibility conditions.
- Source URLs and clause references.
- Version and review metadata.
- Required document information.
- Known limitations.

After editing the built-in definitions, regenerate the corresponding data.

```powershell
python build_data.py
```

This regenerates the built-in backend data and browser data.

Preserve separately ingested packs before regeneration.

### Review Status

The repository contains team-review metadata for its scheme packs.

Some conditions and document requirements remain partial or pending independent verification.

See the following files for details.

- [Scheme scope](docs/SCOPE.md)
- [Source checks](docs/SOURCE_CHECK.md)
- [Rule review worksheets](docs/RULE_REVIEW_WORKSHEETS.md)

---

## Testing and Verification

### Core Checks

```powershell
python -m backend.gate
python -m backend.mutation
python -m backend.benchmark
python -m pytest -q
node --test tests/*.test.js
```

### Extended Checks

```powershell
python -m backend.packcheck
python -m backend.gate_full
python -m backend.mutation_full
python -m backend.parity
```

### Additional Benchmarks

```powershell
python -m backend.verifier_benchmark
python -m backend.verifier_deep_benchmark
python -m backend.document_benchmark
python -m backend.ux_benchmark
python -m backend.scale_benchmark
```

### Benchmark Interpretation

The included benchmarks primarily use synthetic profiles and rule-contract expectations.

They measure consistency with encoded rules, document-check behavior, verifier behavior and engine performance.

They do not establish real-world government eligibility accuracy or application approval rates.

The scale benchmark measures single-process engine performance and excludes HTTP and model latency.

The UX benchmark uses simulated personas.

### Independently Labelled Evaluation

The project includes a harness for independently reviewed cases.

Follow [the labelled evaluation guide](benchmarks/labelled/README.md) to prepare `benchmarks/labelled/cases.json`.

Run

```powershell
python -m backend.labelled_eval
```

The evaluation requires genuine reviewed labels and source references.

### Optional Model Comparison

With `GEMINI_API_KEY` configured, run a small synthetic comparison.

```powershell
python -m backend.model_benchmark --limit 10
```

For the full synthetic fixture set

```powershell
python -m backend.model_benchmark
```

The comparison evaluates plain Gemini, Gemini with rule context and the deterministic engine.

Model calls may consume API quota and incur charges.

---

## Rule Maintenance

The maintenance workflow monitors configured sources and proposes rule changes for review.

The components perform the following tasks.

| Component | Responsibility |
|---|---|
| Watcher | Checks configured source content for changes. |
| Scout | Identifies potential scheme pages from configured official listings. |
| Drafter | Proposes structured rule updates. |
| Critic | Reviews proposed rules for problems. |
| Tester | Checks proposed rules against generated cases. |
| Triage | Organizes reported issues for review. |

Run one maintenance cycle.

```powershell
python -m backend.autopilot
```

A configured Gemini key is needed for model-assisted drafting and criticism.

The rule desk is available at `/admin`.

Proposals require human approval before changing active rules.

See [docs/AUTOPILOT.md](docs/AUTOPILOT.md) for configuration and limitations.

---

## Deployment

Build the Docker image after the verification checks pass.

```powershell
docker build -t enlaziai .
```

Run locally with persistent storage.

```powershell
docker run --rm -p 8000:8000 -v enlaziai-data:/data enlaziai
```

For a hosted deployment, configure the required environment variables through the hosting provider.

Mount persistent storage at `/data` when using the container's default SQLite configuration.

Set a private `ADMIN_TOKEN` for reviewer operations.

Configure `GEMINI_API_KEY` if model-assisted features are required.

---

## Privacy and Data Handling

- Evidence records require explicit API consent.
- Evidence retention cleanup occurs during database access.
- Evidence records can be deleted by record ID.
- Uploaded images are processed in memory.
- Model-assisted document extraction sends the supplied image to the configured Gemini API after consent.
- Reviewer actions require an admin token.

Use synthetic profiles and documents for demonstrations.

Avoid publishing real identity documents, financial records or personal information.

---

## Business Use Case

EnlaziaIQ is designed to support applicants and organizations that assist with public-benefit applications.

Potential institutional users include scholarship offices, NGOs and public-service assistance desks.

The proposed institutional workflow helps staff review eligibility conditions, identify missing information and prepare application checklists.

Pricing and pilot outcomes remain hypotheses until validated with participating organizations.

See [docs/BUSINESS.md](docs/BUSINESS.md).

---

## Current Limitations

- The current scheme catalogue focuses on India.
- Some scheme packs encode partial eligibility conditions.
- Scheme review metadata does not establish independent government verification.
- Document-readiness checks do not authenticate certificates.
- Document requirements include demonstration values pending review.
- Source monitoring depends on accessible guideline documents and configured sources.
- Live model performance requires testing with a configured API account.
- The included synthetic benchmarks do not establish real-world accuracy.
- Core interface translations cover English, Hindi, Dutch and Spanish. Some specialist terminology remains in its source language.
- SQLite storage and in-memory rate limiting are intended for the current single-instance prototype.

---

## Project Documentation

| Document | Contents |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | System components and technical design. |
| [Scheme Scope](docs/SCOPE.md) | Encoded conditions and limitations. |
| [Source Checks](docs/SOURCE_CHECK.md) | Source review findings. |
| [Review Worksheets](docs/RULE_REVIEW_WORKSHEETS.md) | Scheme review records and pending checks. |
| [Autopilot](docs/AUTOPILOT.md) | Rule-maintenance workflow. |
| [Business](docs/BUSINESS.md) | Target customers and commercial hypotheses. |
| [Judging Guide](docs/JUDGES.md) | Mapping between the project and hackathon criteria. |
| [Local Test Guide](docs/LOCAL_TEST_GUIDE.md) | Setup and test scenarios. |
| [Third-Party Notices](THIRD_PARTY_NOTICES.md) | Component attribution and source information. |

---

## Repository Structure

```text
EnlaziaIQ/
├── backend/
│   ├── data/
│   ├── app.py
│   ├── engine.py
│   ├── agent_loop.py
│   ├── casework.py
│   └── autopilot.py
├── frontend/
│   ├── assets/
│   ├── js/
│   ├── index.html
│   └── apply.html
├── docs/
├── benchmarks/
├── tests/
├── packs/
├── scripts/
├── tools/
├── .github/
├── build_data.py
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── THIRD_PARTY_NOTICES.md
└── README.md
```

---

## Hackathon

**Event** — Zyrelyx Global AI Hackathon

**Submission Deadline** — December 31, 2026, 8:45 PM IST

**Focus** — Autonomous AI workflows, tool orchestration, reliable engineering and real-world utility.

The project combines source-linked eligibility evaluation, application preparation and human-reviewed rule maintenance.

For the official event requirements, visit the [Zyrelyx Global AI Hackathon](https://zyrelyx-global-ai-hackathon.devpost.com/).

---

## Attribution

EnlaziaIQ uses third-party libraries, services and assets.

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for attribution and component details.

EnlaziaIQ is an independent prototype and is not affiliated with or endorsed by the Government of India.

---

## Workflow Handoff

Find My Benefits passes the current case to Prepare My Application through browser session storage within the same tab.

When model assistance is available, the agent can choose from permitted actions. Otherwise, a deterministic policy guides the workflow.

Eligibility remains under the rules engine's control.